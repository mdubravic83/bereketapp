from fastapi import FastAPI, APIRouter, HTTPException, Cookie, Response
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
import httpx
import bcrypt

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

app = FastAPI()
api_router = APIRouter(prefix="/api")

EMERGENT_SESSION_DATA_URL = "https://demobackend.emergentagent.com/auth/v1/env/oauth/session-data"

class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    user_id: str
    email: str
    name: str
    picture: Optional[str] = None
    language_preference: str = "en"
    created_at: datetime

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class SessionRequest(BaseModel):
    session_id: str

class Prayer(BaseModel):
    model_config = ConfigDict(extra="ignore")
    prayer_id: str
    user_id: str
    date: str
    fajr: bool = False
    dhuhr: bool = False
    asr: bool = False
    maghrib: bool = False
    isha: bool = False
    created_at: datetime

class PrayerUpdate(BaseModel):
    prayer_name: str
    completed: bool

class Sadaqah(BaseModel):
    model_config = ConfigDict(extra="ignore")
    sadaqah_id: str
    user_id: str
    amount: float
    description: str
    date: str
    created_at: datetime

class SadaqahCreate(BaseModel):
    amount: float
    description: str
    date: str

class GoodDeed(BaseModel):
    model_config = ConfigDict(extra="ignore")
    deed_id: str
    user_id: str
    title: str
    description: str
    date: str
    created_at: datetime

class GoodDeedCreate(BaseModel):
    title: str
    description: str
    date: str

class DhikrCount(BaseModel):
    model_config = ConfigDict(extra="ignore")
    dhikr_id: str
    user_id: str
    count: int
    date: str
    created_at: datetime

class DhikrIncrement(BaseModel):
    increment: int = 1

class BereketActivity(BaseModel):
    model_config = ConfigDict(extra="ignore")
    activity_id: str
    name_en: str
    name_hr: str
    description_en: str
    description_hr: str
    category: str
    base_points: int
    max_daily_points: Optional[int] = None

class BereketLog(BaseModel):
    model_config = ConfigDict(extra="ignore")
    log_id: str
    user_id: str
    activity_id: str
    date: str
    points_earned: int
    is_secret: bool = False
    created_at: datetime

class BereketLogCreate(BaseModel):
    activity_id: str
    points_earned: int
    is_secret: bool = False

class BereketReflection(BaseModel):
    model_config = ConfigDict(extra="ignore")
    reflection_id: str
    user_id: str
    date: str
    question1: str
    question2: str
    question3: str
    created_at: datetime

class BereketReflectionCreate(BaseModel):
    question1: str
    question2: str
    question3: str

class BereketStats(BaseModel):
    today_points: int
    today_level: str
    today_level_emoji: str
    week_points: int
    month_points: int
    current_streak: int
    total_activities: int
    activities_by_category: dict

async def get_current_user(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    token = None
    if session_token:
        token = session_token
    elif authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ")[1]
    
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    session_doc = await db.user_sessions.find_one({"session_token": token}, {"_id": 0})
    if not session_doc:
        raise HTTPException(status_code=401, detail="Invalid session")
    
    expires_at = session_doc["expires_at"]
    if isinstance(expires_at, str):
        expires_at = datetime.fromisoformat(expires_at)
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Session expired")
    
    user_doc = await db.users.find_one({"user_id": session_doc["user_id"]}, {"_id": 0})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")
    
    if isinstance(user_doc['created_at'], str):
        user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
    
    return User(**user_doc)

@api_router.post("/auth/register")
async def register(request: RegisterRequest):
    existing_user = await db.users.find_one({"email": request.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = bcrypt.hashpw(request.password.encode('utf-8'), bcrypt.gensalt())
    
    user_id = f"user_{uuid.uuid4().hex[:12]}"
    user_doc = {
        "user_id": user_id,
        "email": request.email,
        "name": request.name,
        "password_hash": hashed_password.decode('utf-8'),
        "picture": None,
        "language_preference": "en",
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.users.insert_one(user_doc)
    
    session_token = f"session_{uuid.uuid4().hex}"
    session_doc = {
        "user_id": user_id,
        "session_token": session_token,
        "expires_at": datetime.now(timezone.utc) + timedelta(days=7),
        "created_at": datetime.now(timezone.utc)
    }
    await db.user_sessions.insert_one(session_doc)
    
    user_response = await db.users.find_one({"user_id": user_id}, {"_id": 0, "password_hash": 0})
    
    response = JSONResponse(content={"user": user_response, "session_token": session_token})
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=True,
        samesite="none",
        path="/",
        max_age=7 * 24 * 60 * 60
    )
    return response

@api_router.post("/auth/login")
async def login(request: LoginRequest):
    user_doc = await db.users.find_one({"email": request.email})
    if not user_doc or "password_hash" not in user_doc:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not bcrypt.checkpw(request.password.encode('utf-8'), user_doc["password_hash"].encode('utf-8')):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    session_token = f"session_{uuid.uuid4().hex}"
    session_doc = {
        "user_id": user_doc["user_id"],
        "session_token": session_token,
        "expires_at": datetime.now(timezone.utc) + timedelta(days=7),
        "created_at": datetime.now(timezone.utc)
    }
    await db.user_sessions.insert_one(session_doc)
    
    user_response = await db.users.find_one({"user_id": user_doc["user_id"]}, {"_id": 0, "password_hash": 0})
    
    response = JSONResponse(content={"user": user_response, "session_token": session_token})
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=True,
        samesite="none",
        path="/",
        max_age=7 * 24 * 60 * 60
    )
    return response

@api_router.post("/auth/session")
async def create_session_from_google(request: SessionRequest):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            EMERGENT_SESSION_DATA_URL,
            headers={"X-Session-ID": request.session_id},
            timeout=10.0
        )
        if response.status_code != 200:
            raise HTTPException(status_code=401, detail="Invalid session_id")
        
        google_data = response.json()
    
    user_doc = await db.users.find_one({"email": google_data["email"]})
    
    if user_doc:
        user_id = user_doc["user_id"]
        await db.users.update_one(
            {"user_id": user_id},
            {"$set": {
                "name": google_data["name"],
                "picture": google_data["picture"]
            }}
        )
    else:
        user_id = f"user_{uuid.uuid4().hex[:12]}"
        new_user = {
            "user_id": user_id,
            "email": google_data["email"],
            "name": google_data["name"],
            "picture": google_data["picture"],
            "language_preference": "en",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.users.insert_one(new_user)
    
    session_token = google_data["session_token"]
    session_doc = {
        "user_id": user_id,
        "session_token": session_token,
        "expires_at": datetime.now(timezone.utc) + timedelta(days=7),
        "created_at": datetime.now(timezone.utc)
    }
    await db.user_sessions.insert_one(session_doc)
    
    user_response = await db.users.find_one({"user_id": user_id}, {"_id": 0, "password_hash": 0})
    
    response = JSONResponse(content={"user": user_response, "session_token": session_token})
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=True,
        samesite="none",
        path="/",
        max_age=7 * 24 * 60 * 60
    )
    return response

@api_router.get("/auth/me")
async def get_me(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    return user

@api_router.post("/auth/logout")
async def logout(response: Response, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    token = session_token if session_token else (authorization.split(" ")[1] if authorization and authorization.startswith("Bearer ") else None)
    
    if token:
        await db.user_sessions.delete_one({"session_token": token})
    
    response.delete_cookie(key="session_token", path="/", samesite="none", secure=True)
    return {"message": "Logged out successfully"}

@api_router.get("/prayers/today")
async def get_today_prayers(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    prayer_doc = await db.prayers.find_one({"user_id": user.user_id, "date": today}, {"_id": 0})
    
    if not prayer_doc:
        prayer_id = f"prayer_{uuid.uuid4().hex[:12]}"
        prayer_doc = {
            "prayer_id": prayer_id,
            "user_id": user.user_id,
            "date": today,
            "fajr": False,
            "dhuhr": False,
            "asr": False,
            "maghrib": False,
            "isha": False,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.prayers.insert_one(prayer_doc)
    
    if isinstance(prayer_doc['created_at'], str):
        prayer_doc['created_at'] = datetime.fromisoformat(prayer_doc['created_at'])
    
    return Prayer(**prayer_doc)

@api_router.post("/prayers/update")
async def update_prayer(update: PrayerUpdate, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    prayer_doc = await db.prayers.find_one({"user_id": user.user_id, "date": today})
    
    if not prayer_doc:
        prayer_id = f"prayer_{uuid.uuid4().hex[:12]}"
        prayer_doc = {
            "prayer_id": prayer_id,
            "user_id": user.user_id,
            "date": today,
            "fajr": False,
            "dhuhr": False,
            "asr": False,
            "maghrib": False,
            "isha": False,
            "created_at": datetime.now(timezone.utc)
        }
        await db.prayers.insert_one(prayer_doc)
    
    await db.prayers.update_one(
        {"user_id": user.user_id, "date": today},
        {"$set": {update.prayer_name: update.completed}}
    )
    
    updated_prayer = await db.prayers.find_one({"user_id": user.user_id, "date": today}, {"_id": 0})
    if isinstance(updated_prayer['created_at'], str):
        updated_prayer['created_at'] = datetime.fromisoformat(updated_prayer['created_at'])
    
    return Prayer(**updated_prayer)

@api_router.get("/sadaqah")
async def get_sadaqah(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    sadaqah_docs = await db.sadaqah.find({"user_id": user.user_id}, {"_id": 0}).sort("date", -1).to_list(100)
    
    for doc in sadaqah_docs:
        if isinstance(doc['created_at'], str):
            doc['created_at'] = datetime.fromisoformat(doc['created_at'])
    
    return [Sadaqah(**doc) for doc in sadaqah_docs]

@api_router.post("/sadaqah")
async def create_sadaqah(sadaqah: SadaqahCreate, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    
    sadaqah_id = f"sadaqah_{uuid.uuid4().hex[:12]}"
    sadaqah_doc = {
        "sadaqah_id": sadaqah_id,
        "user_id": user.user_id,
        "amount": sadaqah.amount,
        "description": sadaqah.description,
        "date": sadaqah.date,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.sadaqah.insert_one(sadaqah_doc)
    
    sadaqah_doc['created_at'] = datetime.fromisoformat(sadaqah_doc['created_at'])
    return Sadaqah(**sadaqah_doc)

@api_router.get("/good-deeds")
async def get_good_deeds(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    deeds_docs = await db.good_deeds.find({"user_id": user.user_id}, {"_id": 0}).sort("date", -1).to_list(100)
    
    for doc in deeds_docs:
        if isinstance(doc['created_at'], str):
            doc['created_at'] = datetime.fromisoformat(doc['created_at'])
    
    return [GoodDeed(**doc) for doc in deeds_docs]

@api_router.post("/good-deeds")
async def create_good_deed(deed: GoodDeedCreate, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    
    deed_id = f"deed_{uuid.uuid4().hex[:12]}"
    deed_doc = {
        "deed_id": deed_id,
        "user_id": user.user_id,
        "title": deed.title,
        "description": deed.description,
        "date": deed.date,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.good_deeds.insert_one(deed_doc)
    
    deed_doc['created_at'] = datetime.fromisoformat(deed_doc['created_at'])
    return GoodDeed(**deed_doc)

@api_router.get("/dhikr/today")
async def get_today_dhikr(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    dhikr_doc = await db.dhikr_counts.find_one({"user_id": user.user_id, "date": today}, {"_id": 0})
    
    if not dhikr_doc:
        dhikr_id = f"dhikr_{uuid.uuid4().hex[:12]}"
        dhikr_doc = {
            "dhikr_id": dhikr_id,
            "user_id": user.user_id,
            "count": 0,
            "date": today,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.dhikr_counts.insert_one(dhikr_doc)
    
    if isinstance(dhikr_doc['created_at'], str):
        dhikr_doc['created_at'] = datetime.fromisoformat(dhikr_doc['created_at'])
    
    return DhikrCount(**dhikr_doc)

@api_router.post("/dhikr/increment")
async def increment_dhikr(increment: DhikrIncrement, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    dhikr_doc = await db.dhikr_counts.find_one({"user_id": user.user_id, "date": today})
    
    if not dhikr_doc:
        dhikr_id = f"dhikr_{uuid.uuid4().hex[:12]}"
        dhikr_doc = {
            "dhikr_id": dhikr_id,
            "user_id": user.user_id,
            "count": 0,
            "date": today,
            "created_at": datetime.now(timezone.utc)
        }
        await db.dhikr_counts.insert_one(dhikr_doc)
    
    await db.dhikr_counts.update_one(
        {"user_id": user.user_id, "date": today},
        {"$inc": {"count": increment.increment}}
    )
    
    updated_dhikr = await db.dhikr_counts.find_one({"user_id": user.user_id, "date": today}, {"_id": 0})
    if isinstance(updated_dhikr['created_at'], str):
        updated_dhikr['created_at'] = datetime.fromisoformat(updated_dhikr['created_at'])
    
    return DhikrCount(**updated_dhikr)

@api_router.get("/daily-content")
async def get_daily_content():
    verses = [
        {"text": "And He found you lost and guided [you]", "reference": "Quran 93:7"},
        {"text": "Indeed, with hardship comes ease", "reference": "Quran 94:6"},
        {"text": "So remember Me; I will remember you", "reference": "Quran 2:152"},
    ]
    hadiths = [
        {"text": "The best of you are those who are best to their families", "reference": "Tirmidhi"},
        {"text": "Speak good or remain silent", "reference": "Bukhari & Muslim"},
        {"text": "The strong person is not the one who can wrestle, but the one who controls themselves in anger", "reference": "Bukhari & Muslim"},
    ]
    
    import random
    return {
        "verse": random.choice(verses),
        "hadith": random.choice(hadiths)
    }

@api_router.get("/duas")
async def get_duas():
    duas = [
        {
            "title": "Morning Dua",
            "arabic": "أَصْبَحْنَا وَأَصْبَحَ الْمُلْكُ لِلَّهِ",
            "transliteration": "Asbahna wa asbahal-mulku lillah",
            "translation": "We have entered morning and the dominion belongs to Allah"
        },
        {
            "title": "Before Eating",
            "arabic": "بِسْمِ اللَّهِ",
            "transliteration": "Bismillah",
            "translation": "In the name of Allah"
        },
        {
            "title": "After Eating",
            "arabic": "الْحَمْدُ لِلَّهِ الَّذِي أَطْعَمَنَا",
            "transliteration": "Alhamdu lillahil-ladhi at'amana",
            "translation": "Praise be to Allah who has fed us"
        },
    ]
    return duas

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()