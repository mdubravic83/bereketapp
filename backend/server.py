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
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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

# Custom Activity Models
class CustomActivityCreate(BaseModel):
    name_en: str
    name_hr: str
    description_en: str = ""
    description_hr: str = ""
    category: str = "custom"
    base_points: int = 1
    max_daily_points: Optional[int] = None
    icon: str = "star"

class CustomActivity(BaseModel):
    model_config = ConfigDict(extra="ignore")
    activity_id: str
    user_id: str
    name_en: str
    name_hr: str
    description_en: str
    description_hr: str
    category: str
    base_points: int
    max_daily_points: Optional[int] = None
    icon: str
    created_at: datetime

# Journal Models
class JournalEntryCreate(BaseModel):
    title: str
    content: str
    mood: Optional[str] = None  # grateful, peaceful, struggling, motivated, reflective
    tags: List[str] = []
    niyyah: Optional[str] = None  # daily intention
    shukr: Optional[str] = None  # gratitude

class JournalEntry(BaseModel):
    model_config = ConfigDict(extra="ignore")
    entry_id: str
    user_id: str
    date: str
    title: str
    content: str
    mood: Optional[str] = None
    tags: List[str] = []
    niyyah: Optional[str] = None
    shukr: Optional[str] = None
    created_at: datetime

# Planner Models  
class PlannerEventCreate(BaseModel):
    title: str
    description: Optional[str] = None
    start_time: str  # ISO format
    end_time: Optional[str] = None
    event_type: str = "general"  # prayer, quran, dhikr, sadaqah, custom, general
    is_recurring: bool = False
    recurrence_rule: Optional[str] = None  # RRULE format for iCal
    reminder_minutes: Optional[int] = None
    bereket_activity_id: Optional[str] = None  # link to bereket activity

class PlannerEvent(BaseModel):
    model_config = ConfigDict(extra="ignore")
    event_id: str
    user_id: str
    title: str
    description: Optional[str] = None
    start_time: str
    end_time: Optional[str] = None
    event_type: str
    is_recurring: bool
    recurrence_rule: Optional[str] = None
    reminder_minutes: Optional[int] = None
    bereket_activity_id: Optional[str] = None
    completed: bool = False
    created_at: datetime

class BereketStats(BaseModel):
    today_points: int
    today_level: str
    today_level_emoji: str
    week_points: int
    month_points: int
    current_streak: int
    total_activities: int
    activities_by_category: dict

class QuranJuzProgress(BaseModel):
    model_config = ConfigDict(extra="ignore")
    progress_id: str
    user_id: str
    juz_number: int
    completed: bool
    completion_date: Optional[str] = None
    created_at: datetime

class QuranJuzUpdate(BaseModel):
    juz_number: int
    completed: bool

class QuranSurahProgress(BaseModel):
    model_config = ConfigDict(extra="ignore")
    progress_id: str
    user_id: str
    surah_number: int
    surah_name: str
    reading_completed: bool
    memorization_status: str
    notes: Optional[str] = None
    last_reviewed: Optional[str] = None
    created_at: datetime

class QuranSurahUpdate(BaseModel):
    surah_number: int
    reading_completed: Optional[bool] = None
    memorization_status: Optional[str] = None
    notes: Optional[str] = None

class QuranDailyLog(BaseModel):
    model_config = ConfigDict(extra="ignore")
    log_id: str
    user_id: str
    date: str
    pages_read: int
    time_spent: int
    created_at: datetime

class QuranDailyLogCreate(BaseModel):
    pages_read: int
    time_spent: int

class QuranAyahTranslation(BaseModel):
    model_config = ConfigDict(extra="ignore")
    sura: int
    aya: int
    arabic_text: Optional[str] = None
    translation: str
    translator_name: Optional[str] = None
    footnotes: Optional[str] = None

class QuranSurahInfo(BaseModel):
    number: int
    name: str
    name_arabic: str
    total_ayahs: int
    revelation_place: str

class UserPrayerSettings(BaseModel):
    model_config = ConfigDict(extra="ignore")
    user_id: str
    fajr_adjustment: int = 0
    dhuhr_adjustment: int = 0
    asr_adjustment: int = 0
    maghrib_adjustment: int = 0
    isha_adjustment: int = 0
    default_city: str = "Sarajevo"
    default_country: str = "Bosnia and Herzegovina"
    created_at: datetime

class PrayerSettingsUpdate(BaseModel):
    fajr_adjustment: Optional[int] = None
    dhuhr_adjustment: Optional[int] = None
    asr_adjustment: Optional[int] = None
    maghrib_adjustment: Optional[int] = None
    isha_adjustment: Optional[int] = None
    default_city: Optional[str] = None
    default_country: Optional[str] = None

class QuranReadingProgress(BaseModel):
    model_config = ConfigDict(extra="ignore")
    progress_id: str
    user_id: str
    surah_number: int
    ayah_start: int
    ayah_end: int
    page_number: Optional[int] = None
    is_read: bool = True
    is_memorized: bool = False
    date: str
    created_at: datetime

class QuranReadingLog(BaseModel):
    surah_number: int
    ayah_start: int
    ayah_end: int
    page_number: Optional[int] = None
    is_memorized: bool = False

class QuranUserPreferences(BaseModel):
    model_config = ConfigDict(extra="ignore")
    user_id: str
    preferred_reciter: str = "ar.alafasy"
    show_translation: bool = True
    show_arabic: bool = True
    reading_mode: str = "ayah"  # ayah, page, custom
    ayahs_per_view: int = 1
    last_surah: int = 1
    last_ayah: int = 1
    created_at: datetime

class QuranPreferencesUpdate(BaseModel):
    preferred_reciter: Optional[str] = None
    show_translation: Optional[bool] = None
    show_arabic: Optional[bool] = None
    reading_mode: Optional[str] = None
    ayahs_per_view: Optional[int] = None
    last_surah: Optional[int] = None
    last_ayah: Optional[int] = None
    arabic_font_style: Optional[str] = None

QURAN_RECITERS = [
    {"id": "ar.alafasy", "name": "Mishary Rashid Alafasy", "name_ar": "مشاري راشد العفاسي"},
    {"id": "ar.abdulbasitmurattal", "name": "Abdul Basit (Murattal)", "name_ar": "عبد الباسط عبد الصمد"},
    {"id": "ar.abdurrahmaansudais", "name": "Abdur-Rahman As-Sudais", "name_ar": "عبد الرحمن السديس"},
    {"id": "ar.husary", "name": "Mahmoud Khalil Al-Husary", "name_ar": "محمود خليل الحصري"},
    {"id": "ar.minshawi", "name": "Mohamed Siddiq Al-Minshawi", "name_ar": "محمد صديق المنشاوي"},
    {"id": "ar.mahermuaiqly", "name": "Maher Al-Muaiqly", "name_ar": "ماهر المعيقلي"},
    {"id": "ar.shaatree", "name": "Abu Bakr Ash-Shatri", "name_ar": "أبو بكر الشاطري"},
    {"id": "ar.ahmedajamy", "name": "Ahmed Al-Ajamy", "name_ar": "أحمد العجمي"},
    {"id": "ar.hudhaify", "name": "Ali Al-Hudhaify", "name_ar": "علي الحذيفي"},
    {"id": "ar.saaboromeed", "name": "Saad Al-Ghamdi", "name_ar": "سعد الغامدي"},
    {"id": "aziz_alili", "name": "Aziz Alili", "name_ar": "عزيز عليلي", "is_bosnian": True},
]

QURAN_FONT_STYLES = [
    {"id": "uthmani", "name": "Uthmani (Medina Mushaf)", "name_ar": "الخط العثماني"},
    {"id": "indopak", "name": "IndoPak (Nastaliq)", "name_ar": "الخط الهندي"},
    {"id": "simple", "name": "Simple Arabic", "name_ar": "الخط العربي البسيط"},
    {"id": "tajweed", "name": "Tajweed (Color Coded)", "name_ar": "خط التجويد الملون"},
]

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

@api_router.get("/bereket/activities")
async def get_bereket_activities():
    activities = [
        {"activity_id": "bismillah", "name_en": "Say Bismillah Consciously", "name_hr": "Svjesno izgovori Bismillah", "description_en": "Say Bismillah with meaning and understanding", "description_hr": "Reci Bismillah sa značenjem i razumijevanjem", "category": "basic", "base_points": 1, "max_daily_points": 3},
        {"activity_id": "dhikr_frustration", "name_en": "Dhikr When Frustrated", "name_hr": "Zikr kod frustracije", "description_en": "Remember Allah when feeling frustrated", "description_hr": "Sjeti se Allaha kada si frustriran", "category": "basic", "base_points": 1, "max_daily_points": 3},
        {"activity_id": "intention", "name_en": "Set Intention for Tasks", "name_hr": "Nijjet za obaveze", "description_en": "Set clear intention for your obligations", "description_hr": "Postavi jasan nijjet za svoje obveze", "category": "basic", "base_points": 1, "max_daily_points": 3},
        {"activity_id": "no_waste", "name_en": "Don't Waste", "name_hr": "Ne rasipaj", "description_en": "Avoid wasting resources", "description_hr": "Izbjegni rasipanje resursa", "category": "basic", "base_points": 1, "max_daily_points": 3},
        {"activity_id": "no_argue", "name_en": "Don't Argue", "name_hr": "Ne raspravljaj", "description_en": "Give up arguing even if you're right", "description_hr": "Odustani od rasprave čak i ako si u pravu", "category": "basic", "base_points": 1, "max_daily_points": 3},
        {"activity_id": "sacred_moments", "name_en": "Be Aware of Sacred Moments", "name_hr": "Svijest o svetim vremenima", "description_en": "Be spiritually sensitive to special times", "description_hr": "Budi duhovno osjetljiv na posebna vremena", "category": "basic", "base_points": 1, "max_daily_points": 3},
        {"activity_id": "sadaqah_known", "name_en": "Give Sadaqah to Someone You Know", "name_hr": "Sadaka nekome koga poznaješ", "description_en": "Help someone you know with their financial burden", "description_hr": "Pomogni nekome koga poznaješ s financijskim teretom", "category": "medium", "base_points": 3, "max_daily_points": None},
        {"activity_id": "gratitude_note", "name_en": "Write a Thank You Note", "name_hr": "Napiši zahvalnicu", "description_en": "Write a detailed message of gratitude", "description_hr": "Napiši detaljnu poruku zahvale", "category": "medium", "base_points": 3, "max_daily_points": None},
        {"activity_id": "duha_prayer", "name_en": "Pray Duha", "name_hr": "Duha-namaz", "description_en": "Perform the forenoon prayer", "description_hr": "Obavi prijepodnevni namaz", "category": "medium", "base_points": 3, "max_daily_points": None},
        {"activity_id": "wake_early", "name_en": "Wake Up Early", "name_hr": "Ustani rano", "description_en": "Experience barakah from dawn to sunrise", "description_hr": "Doživi bereket od zore do izlaska sunca", "category": "medium", "base_points": 3, "max_daily_points": None},
        {"activity_id": "time_parents", "name_en": "Quality Time with Parents", "name_hr": "Vrijeme s roditeljima", "description_en": "Spend meaningful time with parents", "description_hr": "Provedi kvalitetno vrijeme s roditeljima", "category": "medium", "base_points": 3, "max_daily_points": None},
        {"activity_id": "salawat", "name_en": "Send Salawat (10-30 min)", "name_hr": "Salavati (10-30 min)", "description_en": "Recite blessings upon the Prophet", "description_hr": "Donosi salavate na Poslanika", "category": "medium", "base_points": 3, "max_daily_points": None},
        {"activity_id": "plant_care", "name_en": "Care for Plant/Tree", "name_hr": "Briga o biljci", "description_en": "Nurture a living being", "description_hr": "Njeguj živu biljku", "category": "medium", "base_points": 3, "max_daily_points": None},
        {"activity_id": "qailulah", "name_en": "Take Qailulah (Short Nap)", "name_hr": "Kratka kajlula", "description_en": "Follow the Prophet's sunnah of midday rest", "description_hr": "Slijedi poslanikov sunnet popodnevnog odmora", "category": "medium", "base_points": 3, "max_daily_points": None},
        {"activity_id": "prayer_ontime", "name_en": "Arrive at Prayer Early", "name_hr": "Namaz na vrijeme", "description_en": "Be among the first for prayer", "description_hr": "Budi među prvima na namazu", "category": "medium", "base_points": 3, "max_daily_points": None},
        {"activity_id": "istikhara", "name_en": "Seek Allah's Guidance (Istikhara)", "name_hr": "Istihara", "description_en": "Perform prayer of guidance for a decision", "description_hr": "Obavi namaz traženja Allahova savjeta", "category": "advanced", "base_points": 5, "max_daily_points": None},
        {"activity_id": "double_quran", "name_en": "Double Your Quran Time", "name_hr": "Udvostručen Kur'an", "description_en": "Read double your usual Quran portion", "description_hr": "Pročitaj dvostruko više Kur'ana nego obično", "category": "advanced", "base_points": 5, "max_daily_points": None},
        {"activity_id": "will_prep", "name_en": "Prepare Your Will", "name_hr": "Priprema oporuke", "description_en": "Prepare or review your will (wasiyyah)", "description_hr": "Pripremi ili pregledi svoju oporuku", "category": "advanced", "base_points": 5, "max_daily_points": None},
        {"activity_id": "sacrifice", "name_en": "Make a Sacrifice for Allah", "name_hr": "Žrtvuj nešto radi Allaha", "description_en": "Give up something sincerely for His sake", "description_hr": "Odrekni se nečega iskreno radi Njega", "category": "advanced", "base_points": 5, "max_daily_points": None},
        {"activity_id": "intense_dua", "name_en": "Intense Heartfelt Dua", "name_hr": "Intenzivna dova iz srca", "description_en": "Make deep, sincere supplication", "description_hr": "Uputi duboku, iskrenu molitvu", "category": "advanced", "base_points": 5, "max_daily_points": None},
    ]
    return activities

@api_router.post("/bereket/log")
async def log_bereket_activity(log: BereketLogCreate, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    existing_logs = await db.bereket_logs.find(
        {"user_id": user.user_id, "activity_id": log.activity_id, "date": today},
        {"_id": 0}
    ).to_list(100)
    
    activities_response = await get_bereket_activities()
    activity = next((a for a in activities_response if a["activity_id"] == log.activity_id), None)
    
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    
    total_points_today = sum(l.get("points_earned", 0) for l in existing_logs)
    
    if activity.get("max_daily_points") and total_points_today >= activity["max_daily_points"]:
        raise HTTPException(status_code=400, detail="Maximum daily points reached for this activity")
    
    points_to_add = min(log.points_earned, activity["base_points"])
    if activity.get("max_daily_points"):
        points_to_add = min(points_to_add, activity["max_daily_points"] - total_points_today)
    
    bonus_points = 2 if log.is_secret else 0
    final_points = points_to_add + bonus_points
    
    log_id = f"bereket_log_{uuid.uuid4().hex[:12]}"
    bereket_log_doc = {
        "log_id": log_id,
        "user_id": user.user_id,
        "activity_id": log.activity_id,
        "date": today,
        "points_earned": final_points,
        "is_secret": log.is_secret,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.bereket_logs.insert_one(bereket_log_doc)
    
    bereket_log_doc['created_at'] = datetime.fromisoformat(bereket_log_doc['created_at'])
    return BereketLog(**bereket_log_doc)

@api_router.get("/bereket/today")
async def get_today_bereket(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    logs = await db.bereket_logs.find({"user_id": user.user_id, "date": today}, {"_id": 0}).to_list(1000)
    
    today_points = sum(log.get("points_earned", 0) for log in logs)
    
    if today_points >= 36:
        level = "Day of Spiritual Breakthrough"
        level_emoji = "✨"
    elif today_points >= 21:
        level = "Day of Barakah"
        level_emoji = "🌳"
    elif today_points >= 11:
        level = "Day of Growth"
        level_emoji = "🌿"
    elif today_points >= 5:
        level = "Day of Awareness"
        level_emoji = "🌱"
    else:
        level = "Starting the Journey"
        level_emoji = "🌾"
    
    activities_logged = {}
    for log in logs:
        act_id = log.get("activity_id")
        if act_id not in activities_logged:
            activities_logged[act_id] = 0
        activities_logged[act_id] += log.get("points_earned", 0)
    
    return {
        "today_points": today_points,
        "today_level": level,
        "today_level_emoji": level_emoji,
        "activities_logged": activities_logged,
        "logs": logs
    }

@api_router.get("/bereket/stats")
async def get_bereket_stats(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    today = datetime.now(timezone.utc)
    today_str = today.strftime("%Y-%m-%d")
    week_start = (today - timedelta(days=today.weekday())).strftime("%Y-%m-%d")
    month_start = today.strftime("%Y-%m-01")
    
    all_logs = await db.bereket_logs.find({"user_id": user.user_id}, {"_id": 0}).to_list(10000)
    
    today_logs = [l for l in all_logs if l.get("date") == today_str]
    week_logs = [l for l in all_logs if l.get("date") >= week_start]
    month_logs = [l for l in all_logs if l.get("date") >= month_start]
    
    today_points = sum(log.get("points_earned", 0) for log in today_logs)
    week_points = sum(log.get("points_earned", 0) for log in week_logs)
    month_points = sum(log.get("points_earned", 0) for log in month_logs)
    
    dates_with_activity = sorted(set(l.get("date") for l in all_logs), reverse=True)
    current_streak = 0
    for i in range(len(dates_with_activity)):
        expected_date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
        if i < len(dates_with_activity) and dates_with_activity[i] == expected_date:
            current_streak += 1
        else:
            break
    
    activities_by_category = {"basic": 0, "medium": 0, "advanced": 0}
    activities_response = await get_bereket_activities()
    for log in all_logs:
        activity = next((a for a in activities_response if a["activity_id"] == log.get("activity_id")), None)
        if activity:
            cat = activity.get("category", "basic")
            activities_by_category[cat] = activities_by_category.get(cat, 0) + 1
    
    if today_points >= 36:
        level = "Day of Spiritual Breakthrough"
        level_emoji = "✨"
    elif today_points >= 21:
        level = "Day of Barakah"
        level_emoji = "🌳"
    elif today_points >= 11:
        level = "Day of Growth"
        level_emoji = "🌿"
    elif today_points >= 5:
        level = "Day of Awareness"
        level_emoji = "🌱"
    else:
        level = "Starting the Journey"
        level_emoji = "🌾"
    
    return BereketStats(
        today_points=today_points,
        today_level=level,
        today_level_emoji=level_emoji,
        week_points=week_points,
        month_points=month_points,
        current_streak=current_streak,
        total_activities=len(all_logs),
        activities_by_category=activities_by_category
    )

@api_router.post("/bereket/reflection")
async def create_bereket_reflection(reflection: BereketReflectionCreate, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    existing = await db.bereket_reflections.find_one({"user_id": user.user_id, "date": today})
    if existing:
        await db.bereket_reflections.update_one(
            {"user_id": user.user_id, "date": today},
            {"$set": {
                "question1": reflection.question1,
                "question2": reflection.question2,
                "question3": reflection.question3
            }}
        )
        reflection_doc = await db.bereket_reflections.find_one({"user_id": user.user_id, "date": today}, {"_id": 0})
    else:
        reflection_id = f"reflection_{uuid.uuid4().hex[:12]}"
        reflection_doc = {
            "reflection_id": reflection_id,
            "user_id": user.user_id,
            "date": today,
            "question1": reflection.question1,
            "question2": reflection.question2,
            "question3": reflection.question3,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.bereket_reflections.insert_one(reflection_doc)
    
    if isinstance(reflection_doc.get('created_at'), str):
        reflection_doc['created_at'] = datetime.fromisoformat(reflection_doc['created_at'])
    
    return BereketReflection(**reflection_doc)

@api_router.get("/bereket/reflection/today")
async def get_today_reflection(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    reflection_doc = await db.bereket_reflections.find_one({"user_id": user.user_id, "date": today}, {"_id": 0})
    
    if not reflection_doc:
        return None
    
    if isinstance(reflection_doc.get('created_at'), str):
        reflection_doc['created_at'] = datetime.fromisoformat(reflection_doc['created_at'])
    
    return BereketReflection(**reflection_doc)

# ==================== CUSTOM ACTIVITIES ====================

@api_router.get("/bereket/custom-activities")
async def get_custom_activities(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    activities = await db.custom_activities.find({"user_id": user.user_id}, {"_id": 0}).to_list(100)
    for a in activities:
        if isinstance(a.get('created_at'), str):
            a['created_at'] = datetime.fromisoformat(a['created_at'])
    return activities

@api_router.post("/bereket/custom-activities")
async def create_custom_activity(activity: CustomActivityCreate, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    
    activity_id = f"custom_{uuid.uuid4().hex[:12]}"
    activity_doc = {
        "activity_id": activity_id,
        "user_id": user.user_id,
        "name_en": activity.name_en,
        "name_hr": activity.name_hr,
        "description_en": activity.description_en,
        "description_hr": activity.description_hr,
        "category": "custom",
        "base_points": activity.base_points,
        "max_daily_points": activity.max_daily_points,
        "icon": activity.icon,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.custom_activities.insert_one(activity_doc)
    activity_doc['created_at'] = datetime.fromisoformat(activity_doc['created_at'])
    return CustomActivity(**activity_doc)

@api_router.delete("/bereket/custom-activities/{activity_id}")
async def delete_custom_activity(activity_id: str, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    result = await db.custom_activities.delete_one({"activity_id": activity_id, "user_id": user.user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Activity not found")
    return {"message": "Activity deleted"}

# ==================== JOURNAL ====================

@api_router.get("/journal/entries")
async def get_journal_entries(limit: int = 30, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    entries = await db.journal_entries.find(
        {"user_id": user.user_id}, 
        {"_id": 0}
    ).sort("date", -1).limit(limit).to_list(limit)
    
    for entry in entries:
        if isinstance(entry.get('created_at'), str):
            entry['created_at'] = datetime.fromisoformat(entry['created_at'])
    return entries

@api_router.get("/journal/entries/{date}")
async def get_journal_entry_by_date(date: str, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    entry = await db.journal_entries.find_one({"user_id": user.user_id, "date": date}, {"_id": 0})
    
    if not entry:
        return None
    
    if isinstance(entry.get('created_at'), str):
        entry['created_at'] = datetime.fromisoformat(entry['created_at'])
    return JournalEntry(**entry)

@api_router.post("/journal/entries")
async def create_journal_entry(entry: JournalEntryCreate, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    # Check if entry exists for today - update it
    existing = await db.journal_entries.find_one({"user_id": user.user_id, "date": today})
    
    if existing:
        await db.journal_entries.update_one(
            {"user_id": user.user_id, "date": today},
            {"$set": {
                "title": entry.title,
                "content": entry.content,
                "mood": entry.mood,
                "tags": entry.tags,
                "niyyah": entry.niyyah,
                "shukr": entry.shukr
            }}
        )
        updated = await db.journal_entries.find_one({"user_id": user.user_id, "date": today}, {"_id": 0})
        if isinstance(updated.get('created_at'), str):
            updated['created_at'] = datetime.fromisoformat(updated['created_at'])
        return JournalEntry(**updated)
    
    entry_id = f"journal_{uuid.uuid4().hex[:12]}"
    entry_doc = {
        "entry_id": entry_id,
        "user_id": user.user_id,
        "date": today,
        "title": entry.title,
        "content": entry.content,
        "mood": entry.mood,
        "tags": entry.tags,
        "niyyah": entry.niyyah,
        "shukr": entry.shukr,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.journal_entries.insert_one(entry_doc)
    entry_doc['created_at'] = datetime.fromisoformat(entry_doc['created_at'])
    return JournalEntry(**entry_doc)

@api_router.delete("/journal/entries/{entry_id}")
async def delete_journal_entry(entry_id: str, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    result = await db.journal_entries.delete_one({"entry_id": entry_id, "user_id": user.user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Entry not found")
    return {"message": "Entry deleted"}

# ==================== PLANNER ====================

@api_router.get("/planner/events")
async def get_planner_events(start_date: Optional[str] = None, end_date: Optional[str] = None, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    
    query = {"user_id": user.user_id}
    if start_date:
        query["start_time"] = {"$gte": start_date}
    if end_date:
        if "start_time" in query:
            query["start_time"]["$lte"] = end_date + "T23:59:59"
        else:
            query["start_time"] = {"$lte": end_date + "T23:59:59"}
    
    events = await db.planner_events.find(query, {"_id": 0}).sort("start_time", 1).to_list(500)
    
    for event in events:
        if isinstance(event.get('created_at'), str):
            event['created_at'] = datetime.fromisoformat(event['created_at'])
    return events

@api_router.post("/planner/events")
async def create_planner_event(event: PlannerEventCreate, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    
    event_id = f"event_{uuid.uuid4().hex[:12]}"
    event_doc = {
        "event_id": event_id,
        "user_id": user.user_id,
        "title": event.title,
        "description": event.description,
        "start_time": event.start_time,
        "end_time": event.end_time,
        "event_type": event.event_type,
        "is_recurring": event.is_recurring,
        "recurrence_rule": event.recurrence_rule,
        "reminder_minutes": event.reminder_minutes,
        "bereket_activity_id": event.bereket_activity_id,
        "completed": False,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.planner_events.insert_one(event_doc)
    event_doc['created_at'] = datetime.fromisoformat(event_doc['created_at'])
    return PlannerEvent(**event_doc)

@api_router.put("/planner/events/{event_id}")
async def update_planner_event(event_id: str, event: PlannerEventCreate, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    
    result = await db.planner_events.update_one(
        {"event_id": event_id, "user_id": user.user_id},
        {"$set": {
            "title": event.title,
            "description": event.description,
            "start_time": event.start_time,
            "end_time": event.end_time,
            "event_type": event.event_type,
            "is_recurring": event.is_recurring,
            "recurrence_rule": event.recurrence_rule,
            "reminder_minutes": event.reminder_minutes,
            "bereket_activity_id": event.bereket_activity_id
        }}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Event not found")
    
    updated = await db.planner_events.find_one({"event_id": event_id}, {"_id": 0})
    if isinstance(updated.get('created_at'), str):
        updated['created_at'] = datetime.fromisoformat(updated['created_at'])
    return PlannerEvent(**updated)

@api_router.put("/planner/events/{event_id}/complete")
async def complete_planner_event(event_id: str, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    
    event = await db.planner_events.find_one({"event_id": event_id, "user_id": user.user_id})
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    new_completed = not event.get("completed", False)
    await db.planner_events.update_one(
        {"event_id": event_id},
        {"$set": {"completed": new_completed}}
    )
    
    # If linked to bereket activity and completed, log it
    if new_completed and event.get("bereket_activity_id"):
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        # Check if custom activity
        custom_activity = await db.custom_activities.find_one({"activity_id": event["bereket_activity_id"], "user_id": user.user_id})
        if custom_activity:
            log_id = f"bereket_log_{uuid.uuid4().hex[:12]}"
            bereket_log = {
                "log_id": log_id,
                "user_id": user.user_id,
                "activity_id": event["bereket_activity_id"],
                "date": today,
                "points_earned": custom_activity.get("base_points", 1),
                "is_secret": False,
                "created_at": datetime.now(timezone.utc).isoformat()
            }
            await db.bereket_logs.insert_one(bereket_log)
    
    return {"message": "Event updated", "completed": new_completed}

@api_router.delete("/planner/events/{event_id}")
async def delete_planner_event(event_id: str, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    result = await db.planner_events.delete_one({"event_id": event_id, "user_id": user.user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Event not found")
    return {"message": "Event deleted"}

# ==================== iCAL EXPORT ====================

@api_router.get("/planner/export/ical")
async def export_ical(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    from fastapi.responses import Response
    
    user = await get_current_user(authorization, session_token)
    events = await db.planner_events.find({"user_id": user.user_id}, {"_id": 0}).to_list(1000)
    
    # Generate iCal content
    ical_lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Bereket App//Barakah Planner//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:Bereket Planner"
    ]
    
    for event in events:
        event_start = event.get("start_time", "").replace("-", "").replace(":", "").replace(" ", "T")
        if "T" not in event_start:
            event_start += "T000000"
        event_start = event_start[:15] + "Z" if len(event_start) > 8 else event_start
        
        event_end = event.get("end_time", "")
        if event_end:
            event_end = event_end.replace("-", "").replace(":", "").replace(" ", "T")
            if "T" not in event_end:
                event_end += "T235959"
            event_end = event_end[:15] + "Z"
        else:
            event_end = event_start
        
        ical_lines.extend([
            "BEGIN:VEVENT",
            f"UID:{event.get('event_id')}@bereketapp.com",
            f"DTSTAMP:{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}",
            f"DTSTART:{event_start}",
            f"DTEND:{event_end}",
            f"SUMMARY:{event.get('title', '')}",
            f"DESCRIPTION:{event.get('description', '')}",
            f"CATEGORIES:{event.get('event_type', 'general').upper()}",
            f"STATUS:{'COMPLETED' if event.get('completed') else 'CONFIRMED'}"
        ])
        
        if event.get("recurrence_rule"):
            ical_lines.append(f"RRULE:{event['recurrence_rule']}")
        
        if event.get("reminder_minutes"):
            ical_lines.extend([
                "BEGIN:VALARM",
                "ACTION:DISPLAY",
                f"TRIGGER:-PT{event['reminder_minutes']}M",
                f"DESCRIPTION:Reminder: {event.get('title', '')}",
                "END:VALARM"
            ])
        
        ical_lines.append("END:VEVENT")
    
    ical_lines.append("END:VCALENDAR")
    
    ical_content = "\r\n".join(ical_lines)
    
    return Response(
        content=ical_content,
        media_type="text/calendar",
        headers={
            "Content-Disposition": "attachment; filename=bereket-planner.ics"
        }
    )

# ==================== DAILY SUMMARY (for Dashboard sync) ====================

@api_router.get("/bereket/daily-summary")
async def get_daily_summary(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    """Get comprehensive daily summary including all bereket points from all sources"""
    user = await get_current_user(authorization, session_token)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    # Get all bereket logs for today (includes manual logs and auto logs from quran/prayer)
    all_logs = await db.bereket_logs.find({"user_id": user.user_id, "date": today}, {"_id": 0}).to_list(1000)
    
    # Calculate totals
    total_points = sum(log.get("points_earned", 0) for log in all_logs)
    
    # Categorize activities
    activities_by_source = {}
    for log in all_logs:
        activity_id = log.get("activity_id", "unknown")
        if activity_id not in activities_by_source:
            activities_by_source[activity_id] = {"count": 0, "points": 0}
        activities_by_source[activity_id]["count"] += 1
        activities_by_source[activity_id]["points"] += log.get("points_earned", 0)
    
    # Get quran stats
    quran_listened = await db.quran_listened.find({"user_id": user.user_id, "date": today}, {"_id": 0}).to_list(1000)
    quran_read_progress = await db.quran_reading_progress.find_one({"user_id": user.user_id}, {"_id": 0})
    
    # Get prayer stats from vaktija
    prayer_log = await db.prayer_logs.find_one({"user_id": user.user_id, "date": today}, {"_id": 0})
    prayers_completed = len(prayer_log.get("completed_prayers", [])) if prayer_log else 0
    
    # Get dhikr count
    dhikr = await db.dhikr_logs.find_one({"user_id": user.user_id, "date": today}, {"_id": 0})
    dhikr_count = dhikr.get("count", 0) if dhikr else 0
    
    # Calculate level
    level_info = get_bereket_level(total_points)
    
    return {
        "date": today,
        "total_points": total_points,
        "level": level_info["level"],
        "level_emoji": level_info["emoji"],
        "activities_summary": activities_by_source,
        "quran": {
            "listened_today": len(quran_listened),
            "total_read": len(quran_read_progress.get("read_ayahs", [])) if quran_read_progress else 0,
            "total_memorized": len(quran_read_progress.get("memorized_ayahs", [])) if quran_read_progress else 0
        },
        "prayers_completed": prayers_completed,
        "dhikr_count": dhikr_count,
        "activities_logged": len(all_logs)
    }

def get_bereket_level(points: int) -> dict:
    if points >= 36:
        return {"level": "Day of Spiritual Breakthrough", "emoji": "✨"}
    elif points >= 21:
        return {"level": "Day of Barakah", "emoji": "🌟"}
    elif points >= 11:
        return {"level": "Day of Growth", "emoji": "🌱"}
    elif points >= 5:
        return {"level": "Day of Awareness", "emoji": "👁️"}
    else:
        return {"level": "Starting the Journey", "emoji": "🌾"}

QURAN_SURAHS = [
    {"number": 1, "name": "Al-Fatihah", "name_ar": "الفاتحة", "juz": 1},
    {"number": 2, "name": "Al-Baqarah", "name_ar": "البقرة", "juz": 1},
    {"number": 3, "name": "Ali 'Imran", "name_ar": "آل عمران", "juz": 3},
    {"number": 4, "name": "An-Nisa", "name_ar": "النساء", "juz": 4},
    {"number": 5, "name": "Al-Ma'idah", "name_ar": "المائدة", "juz": 6},
    {"number": 6, "name": "Al-An'am", "name_ar": "الأنعام", "juz": 7},
    {"number": 7, "name": "Al-A'raf", "name_ar": "الأعراف", "juz": 8},
    {"number": 8, "name": "Al-Anfal", "name_ar": "الأنفال", "juz": 9},
    {"number": 9, "name": "At-Tawbah", "name_ar": "التوبة", "juz": 10},
    {"number": 10, "name": "Yunus", "name_ar": "يونس", "juz": 11},
]

@api_router.get("/quran/juz/progress")
async def get_juz_progress(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    
    juz_progress = []
    for juz_num in range(1, 31):
        progress_doc = await db.quran_juz_progress.find_one(
            {"user_id": user.user_id, "juz_number": juz_num},
            {"_id": 0}
        )
        
        if progress_doc:
            if isinstance(progress_doc.get('created_at'), str):
                progress_doc['created_at'] = datetime.fromisoformat(progress_doc['created_at'])
            juz_progress.append(progress_doc)
        else:
            juz_progress.append({
                "juz_number": juz_num,
                "completed": False,
                "completion_date": None
            })
    
    return juz_progress

@api_router.post("/quran/juz/update")
async def update_juz_progress(update: QuranJuzUpdate, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    existing = await db.quran_juz_progress.find_one({
        "user_id": user.user_id,
        "juz_number": update.juz_number
    })
    
    if existing:
        await db.quran_juz_progress.update_one(
            {"user_id": user.user_id, "juz_number": update.juz_number},
            {"$set": {
                "completed": update.completed,
                "completion_date": today if update.completed else None
            }}
        )
    else:
        progress_id = f"juz_progress_{uuid.uuid4().hex[:12]}"
        progress_doc = {
            "progress_id": progress_id,
            "user_id": user.user_id,
            "juz_number": update.juz_number,
            "completed": update.completed,
            "completion_date": today if update.completed else None,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.quran_juz_progress.insert_one(progress_doc)
    
    updated = await db.quran_juz_progress.find_one({
        "user_id": user.user_id,
        "juz_number": update.juz_number
    }, {"_id": 0})
    
    if isinstance(updated.get('created_at'), str):
        updated['created_at'] = datetime.fromisoformat(updated['created_at'])
    
    return QuranJuzProgress(**updated)

@api_router.get("/quran/surahs")
async def get_quran_surahs():
    return QURAN_SURAHS

@api_router.get("/quran/surah/progress")
async def get_surah_progress(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    
    surah_progress_docs = await db.quran_surah_progress.find(
        {"user_id": user.user_id},
        {"_id": 0}
    ).to_list(200)
    
    for doc in surah_progress_docs:
        if isinstance(doc.get('created_at'), str):
            doc['created_at'] = datetime.fromisoformat(doc['created_at'])
    
    return surah_progress_docs

@api_router.post("/quran/surah/update")
async def update_surah_progress(update: QuranSurahUpdate, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    surah = next((s for s in QURAN_SURAHS if s["number"] == update.surah_number), None)
    if not surah:
        raise HTTPException(status_code=404, detail="Surah not found")
    
    existing = await db.quran_surah_progress.find_one({
        "user_id": user.user_id,
        "surah_number": update.surah_number
    })
    
    update_data = {}
    if update.reading_completed is not None:
        update_data["reading_completed"] = update.reading_completed
    if update.memorization_status is not None:
        update_data["memorization_status"] = update.memorization_status
        update_data["last_reviewed"] = today
    if update.notes is not None:
        update_data["notes"] = update.notes
    
    if existing:
        await db.quran_surah_progress.update_one(
            {"user_id": user.user_id, "surah_number": update.surah_number},
            {"$set": update_data}
        )
    else:
        progress_id = f"surah_progress_{uuid.uuid4().hex[:12]}"
        progress_doc = {
            "progress_id": progress_id,
            "user_id": user.user_id,
            "surah_number": update.surah_number,
            "surah_name": surah["name"],
            "reading_completed": update.reading_completed if update.reading_completed is not None else False,
            "memorization_status": update.memorization_status if update.memorization_status is not None else "not_started",
            "notes": update.notes,
            "last_reviewed": today if update.memorization_status else None,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.quran_surah_progress.insert_one(progress_doc)
    
    updated = await db.quran_surah_progress.find_one({
        "user_id": user.user_id,
        "surah_number": update.surah_number
    }, {"_id": 0})
    
    if isinstance(updated.get('created_at'), str):
        updated['created_at'] = datetime.fromisoformat(updated['created_at'])
    
    return QuranSurahProgress(**updated)

@api_router.get("/quran/stats")
async def get_quran_stats(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    
    juz_completed = await db.quran_juz_progress.count_documents({
        "user_id": user.user_id,
        "completed": True
    })
    
    surahs_read = await db.quran_surah_progress.count_documents({
        "user_id": user.user_id,
        "reading_completed": True
    })
    
    surahs_memorized = await db.quran_surah_progress.count_documents({
        "user_id": user.user_id,
        "memorization_status": "memorized"
    })
    
    surahs_memorizing = await db.quran_surah_progress.count_documents({
        "user_id": user.user_id,
        "memorization_status": "memorizing"
    })
    
    daily_logs = await db.quran_daily_log.find(
        {"user_id": user.user_id},
        {"_id": 0}
    ).sort("date", -1).limit(30).to_list(30)
    
    total_pages = sum(log.get("pages_read", 0) for log in daily_logs)
    total_time = sum(log.get("time_spent", 0) for log in daily_logs)
    
    dates_with_reading = sorted(set(l.get("date") for l in daily_logs if l.get("pages_read", 0) > 0), reverse=True)
    reading_streak = 0
    today = datetime.now(timezone.utc)
    for i in range(len(dates_with_reading)):
        expected_date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
        if i < len(dates_with_reading) and dates_with_reading[i] == expected_date:
            reading_streak += 1
        else:
            break
    
    return {
        "juz_completed": juz_completed,
        "juz_total": 30,
        "surahs_read": surahs_read,
        "surahs_total": 114,
        "surahs_memorized": surahs_memorized,
        "surahs_memorizing": surahs_memorizing,
        "total_pages_read": total_pages,
        "total_time_spent": total_time,
        "reading_streak": reading_streak,
        "completion_percentage": round((juz_completed / 30) * 100, 1)
    }

@api_router.post("/quran/daily-log")
async def create_daily_log(log: QuranDailyLogCreate, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    existing = await db.quran_daily_log.find_one({
        "user_id": user.user_id,
        "date": today
    })
    
    if existing:
        await db.quran_daily_log.update_one(
            {"user_id": user.user_id, "date": today},
            {"$inc": {
                "pages_read": log.pages_read,
                "time_spent": log.time_spent
            }}
        )
    else:
        log_id = f"quran_log_{uuid.uuid4().hex[:12]}"
        log_doc = {
            "log_id": log_id,
            "user_id": user.user_id,
            "date": today,
            "pages_read": log.pages_read,
            "time_spent": log.time_spent,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.quran_daily_log.insert_one(log_doc)
    
    updated = await db.quran_daily_log.find_one({
        "user_id": user.user_id,
        "date": today
    }, {"_id": 0})
    
    if isinstance(updated.get('created_at'), str):
        updated['created_at'] = datetime.fromisoformat(updated['created_at'])
    
    return QuranDailyLog(**updated)

QURAN_SURAHS_INFO = [
    {"number": 1, "name": "Al-Fatihah", "name_arabic": "الفاتحة", "total_ayahs": 7, "revelation_place": "Makkah"},
    {"number": 2, "name": "Al-Baqarah", "name_arabic": "البقرة", "total_ayahs": 286, "revelation_place": "Madinah"},
    {"number": 3, "name": "Ali 'Imran", "name_arabic": "آل عمران", "total_ayahs": 200, "revelation_place": "Madinah"},
    {"number": 4, "name": "An-Nisa", "name_arabic": "النساء", "total_ayahs": 176, "revelation_place": "Madinah"},
    {"number": 5, "name": "Al-Ma'idah", "name_arabic": "المائدة", "total_ayahs": 120, "revelation_place": "Madinah"},
    {"number": 6, "name": "Al-An'am", "name_arabic": "الأنعام", "total_ayahs": 165, "revelation_place": "Makkah"},
    {"number": 7, "name": "Al-A'raf", "name_arabic": "الأعراف", "total_ayahs": 206, "revelation_place": "Makkah"},
    {"number": 8, "name": "Al-Anfal", "name_arabic": "الأنفال", "total_ayahs": 75, "revelation_place": "Madinah"},
    {"number": 9, "name": "At-Tawbah", "name_arabic": "التوبة", "total_ayahs": 129, "revelation_place": "Madinah"},
    {"number": 10, "name": "Yunus", "name_arabic": "يونس", "total_ayahs": 109, "revelation_place": "Makkah"},
]

@api_router.get("/quran/surahs-info")
async def get_surahs_info():
    return QURAN_SURAHS_INFO

@api_router.get("/quran/ayah-translation/{sura_number}/{aya_number}")
async def get_ayah_translation(
    sura_number: int,
    aya_number: int,
    language: str = "bosnian"
):
    if language == "en":
        translation_key = "english_saheeh"
    elif language == "hr":
        translation_key = "bosnian_korkut"  # Fallback for Croatian
    else:
        translation_key = "bosnian_korkut"
    
    try:
        async with httpx.AsyncClient() as http_client:
            url = f"https://quranenc.com/api/v1/translation/aya/{translation_key}/{sura_number}/{aya_number}"
            response = await http_client.get(url, timeout=10.0)
            response.raise_for_status()
            
            data = response.json()
            ayah_data = data.get("result", {})
            
            result = QuranAyahTranslation(
                sura=sura_number,
                aya=aya_number,
                arabic_text=ayah_data.get("arabic_text"),
                translation=ayah_data.get("translation", ""),
                translator_name="Besim Korkut",
                footnotes=ayah_data.get("footnotes")
            )
            
            return result
    except Exception as e:
        logger.error(f"Error fetching ayah translation: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch ayah translation")

@api_router.get("/quran/surah-translation/{sura_number}")
async def get_surah_translation(
    sura_number: int,
    language: str = "bosnian"
):
    if language == "en":
        translation_key = "english_saheeh"
    elif language == "hr":
        translation_key = "bosnian_korkut"  # Fallback for Croatian
    else:
        translation_key = "bosnian_korkut"
    
    try:
        async with httpx.AsyncClient() as http_client:
            url = f"https://quranenc.com/api/v1/translation/sura/{translation_key}/{sura_number}"
            response = await http_client.get(url, timeout=15.0)
            response.raise_for_status()
            
            data = response.json()
            
            result = {
                "sura_number": sura_number,
                "sura_info": next((s for s in QURAN_SURAHS_INFO if s["number"] == sura_number), None),
                "ayahs": data.get("result", [])
            }
            
            return result
    except Exception as e:
        logger.error(f"Error fetching surah translation: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch surah translation")

@api_router.get("/prayer-times/city")
async def get_prayer_times_by_city(
    city: str,
    country: str,
    method: int = 2,
    day: Optional[int] = None,
    month: Optional[int] = None,
    year: Optional[int] = None
):
    # Use provided date or today's date
    if day and month and year:
        date_str = f"{day:02d}-{month:02d}-{year}"
    else:
        date_str = datetime.now(timezone.utc).strftime("%d-%m-%Y")
    
    try:
        async with httpx.AsyncClient() as http_client:
            url = f"https://api.aladhan.com/v1/timingsByCity/{date_str}"
            params = {
                "city": city,
                "country": country,
                "method": method
            }
            response = await http_client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get("code") != 200:
                raise HTTPException(status_code=404, detail="Prayer times not found")
            
            prayer_data = data.get("data", {})
            timings = prayer_data.get("timings", {})
            date_info = prayer_data.get("date", {})
            
            result = {
                "city": city,
                "country": country,
                "date": date_info.get("readable"),
                "hijri_date": date_info.get("hijri", {}).get("date"),
                "timings": {
                    "fajr": timings.get("Fajr", "").split(" ")[0],
                    "sunrise": timings.get("Sunrise", "").split(" ")[0],
                    "dhuhr": timings.get("Dhuhr", "").split(" ")[0],
                    "asr": timings.get("Asr", "").split(" ")[0],
                    "maghrib": timings.get("Maghrib", "").split(" ")[0],
                    "isha": timings.get("Isha", "").split(" ")[0],
                }
            }
            
            return result
    except Exception as e:
        logger.error(f"Error fetching prayer times: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch prayer times")

@api_router.get("/prayer-times/coordinates")
async def get_prayer_times_by_coordinates(
    latitude: float,
    longitude: float,
    method: int = 2
):
    today = datetime.now(timezone.utc).strftime("%d-%m-%Y")
    
    try:
        async with httpx.AsyncClient() as http_client:
            url = f"https://api.aladhan.com/v1/timings/{today}"
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "method": method
            }
            response = await http_client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get("code") != 200:
                raise HTTPException(status_code=404, detail="Prayer times not found")
            
            prayer_data = data.get("data", {})
            timings = prayer_data.get("timings", {})
            date_info = prayer_data.get("date", {})
            
            result = {
                "latitude": latitude,
                "longitude": longitude,
                "date": date_info.get("readable"),
                "hijri_date": date_info.get("hijri", {}).get("date"),
                "timings": {
                    "fajr": timings.get("Fajr", "").split(" ")[0],
                    "sunrise": timings.get("Sunrise", "").split(" ")[0],
                    "dhuhr": timings.get("Dhuhr", "").split(" ")[0],
                    "asr": timings.get("Asr", "").split(" ")[0],
                    "maghrib": timings.get("Maghrib", "").split(" ")[0],
                    "isha": timings.get("Isha", "").split(" ")[0],
                }
            }
            
            return result
    except Exception as e:
        logger.error(f"Error fetching prayer times: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch prayer times")

# Prayer Settings Endpoints
@api_router.get("/test-auth")
async def test_auth_endpoint(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    return {"message": "Test successful", "user_id": user.user_id}

@api_router.get("/prayer-settings")
async def get_prayer_settings(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    
    # Return hardcoded response first to test if the issue is with the endpoint itself
    return {
        "user_id": user.user_id,
        "fajr_adjustment": 0,
        "dhuhr_adjustment": 0,
        "asr_adjustment": 0,
        "maghrib_adjustment": 0,
        "isha_adjustment": 0,
        "default_city": "Sarajevo",
        "default_country": "Bosnia and Herzegovina",
        "created_at": "2026-02-20T10:00:00Z"
    }

@api_router.post("/prayer-settings")
async def update_prayer_settings(update: PrayerSettingsUpdate, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    
    existing = await db.prayer_settings.find_one({"user_id": user.user_id})
    
    update_data = {k: v for k, v in update.model_dump().items() if v is not None}
    
    if existing:
        await db.prayer_settings.update_one(
            {"user_id": user.user_id},
            {"$set": update_data}
        )
    else:
        settings = {
            "user_id": user.user_id,
            "fajr_adjustment": update.fajr_adjustment or 0,
            "dhuhr_adjustment": update.dhuhr_adjustment or 0,
            "asr_adjustment": update.asr_adjustment or 0,
            "maghrib_adjustment": update.maghrib_adjustment or 0,
            "isha_adjustment": update.isha_adjustment or 0,
            "default_city": update.default_city or "Sarajevo",
            "default_country": update.default_country or "Bosnia and Herzegovina",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.prayer_settings.insert_one(settings)
    
    return await db.prayer_settings.find_one({"user_id": user.user_id}, {"_id": 0})

# Quran Reciters
@api_router.get("/quran/reciters")
async def get_quran_reciters():
    return QURAN_RECITERS

# Quran Audio
@api_router.get("/quran/audio/{reciter_id}/{surah_number}/{ayah_number}")
async def get_quran_audio(reciter_id: str, surah_number: int, ayah_number: int):
    try:
        async with httpx.AsyncClient() as http_client:
            url = f"https://api.alquran.cloud/v1/ayah/{surah_number}:{ayah_number}/{reciter_id}"
            response = await http_client.get(url, timeout=10.0)
            response.raise_for_status()
            
            data = response.json()
            if data.get("code") != 200:
                raise HTTPException(status_code=404, detail="Audio not found")
            
            return {
                "audio_url": data.get("data", {}).get("audio"),
                "surah": surah_number,
                "ayah": ayah_number,
                "reciter": reciter_id
            }
    except Exception as e:
        logger.error(f"Error fetching audio: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch audio")

@api_router.get("/quran/audio-surah/{reciter_id}/{surah_number}")
async def get_surah_audio(reciter_id: str, surah_number: int):
    try:
        async with httpx.AsyncClient() as http_client:
            url = f"https://api.alquran.cloud/v1/surah/{surah_number}/{reciter_id}"
            response = await http_client.get(url, timeout=15.0)
            response.raise_for_status()
            
            data = response.json()
            if data.get("code") != 200:
                raise HTTPException(status_code=404, detail="Audio not found")
            
            ayahs = data.get("data", {}).get("ayahs", [])
            return {
                "surah": surah_number,
                "reciter": reciter_id,
                "ayahs": [{"number": a["numberInSurah"], "audio": a["audio"]} for a in ayahs]
            }
    except Exception as e:
        logger.error(f"Error fetching surah audio: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch surah audio")

# Quran Font Styles
@api_router.get("/quran/font-styles")
async def get_font_styles():
    return QURAN_FONT_STYLES

# Log listened ayah (audio recitation)
class QuranListenedLog(BaseModel):
    surah_number: int
    ayah_number: int
    reciter_id: str

@api_router.post("/quran/listened")
async def log_listened_ayah(log: QuranListenedLog, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    # Check if already listened today
    existing = await db.quran_listened_logs.find_one({
        "user_id": user.user_id,
        "surah_number": log.surah_number,
        "ayah_number": log.ayah_number,
        "date": today
    })
    
    if existing:
        return {"message": "Already logged today", "bereket_points_earned": 0}
    
    # Log listened
    log_id = f"listened_{uuid.uuid4().hex[:12]}"
    listened_doc = {
        "log_id": log_id,
        "user_id": user.user_id,
        "surah_number": log.surah_number,
        "ayah_number": log.ayah_number,
        "reciter_id": log.reciter_id,
        "date": today,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.quran_listened_logs.insert_one(listened_doc)
    
    # Award bereket points (1 point per listened ayah, max 3 per day for listening)
    today_listened_count = await db.quran_listened_logs.count_documents({
        "user_id": user.user_id,
        "date": today
    })
    
    points_to_award = 1 if today_listened_count <= 3 else 0
    
    if points_to_award > 0:
        bereket_log_id = f"bereket_log_{uuid.uuid4().hex[:12]}"
        bereket_log = {
            "log_id": bereket_log_id,
            "user_id": user.user_id,
            "activity_id": "quran_listening",
            "date": today,
            "points_earned": points_to_award,
            "is_secret": False,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.bereket_logs.insert_one(bereket_log)
    
    return {"message": "Logged successfully", "bereket_points_earned": points_to_award}

@api_router.get("/quran/listened-today")
async def get_listened_today(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    listened = await db.quran_listened_logs.find(
        {"user_id": user.user_id, "date": today},
        {"_id": 0}
    ).to_list(100)
    
    return {
        "count": len(listened),
        "listened_ayahs": [{"surah": l["surah_number"], "ayah": l["ayah_number"]} for l in listened]
    }

# Quran User Preferences
@api_router.get("/quran/preferences")
async def get_quran_preferences(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    
    prefs = await db.quran_preferences.find_one({"user_id": user.user_id}, {"_id": 0})
    
    if not prefs:
        prefs = {
            "user_id": user.user_id,
            "preferred_reciter": "ar.alafasy",
            "show_translation": True,
            "show_arabic": True,
            "reading_mode": "ayah",
            "ayahs_per_view": 1,
            "last_surah": 1,
            "last_ayah": 1,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.quran_preferences.insert_one(prefs)
    
    if "_id" in prefs:
        prefs.pop("_id")
    
    return prefs

@api_router.post("/quran/preferences")
async def update_quran_preferences(update: QuranPreferencesUpdate, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    
    update_data = {k: v for k, v in update.model_dump().items() if v is not None}
    
    existing = await db.quran_preferences.find_one({"user_id": user.user_id})
    
    if existing:
        await db.quran_preferences.update_one(
            {"user_id": user.user_id},
            {"$set": update_data}
        )
    else:
        prefs = {
            "user_id": user.user_id,
            "preferred_reciter": update.preferred_reciter or "ar.alafasy",
            "show_translation": update.show_translation if update.show_translation is not None else True,
            "show_arabic": update.show_arabic if update.show_arabic is not None else True,
            "reading_mode": update.reading_mode or "ayah",
            "ayahs_per_view": update.ayahs_per_view or 1,
            "last_surah": update.last_surah or 1,
            "last_ayah": update.last_ayah or 1,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.quran_preferences.insert_one(prefs)
    
    return await db.quran_preferences.find_one({"user_id": user.user_id}, {"_id": 0})

# Quran Reading Progress
@api_router.post("/quran/reading-progress")
async def log_reading_progress(log: QuranReadingLog, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    progress_id = f"reading_{uuid.uuid4().hex[:12]}"
    progress_doc = {
        "progress_id": progress_id,
        "user_id": user.user_id,
        "surah_number": log.surah_number,
        "ayah_start": log.ayah_start,
        "ayah_end": log.ayah_end,
        "page_number": log.page_number,
        "is_read": True,
        "is_memorized": log.is_memorized,
        "date": today,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.quran_reading_progress.insert_one(progress_doc)
    
    # Award bereket points for reading
    ayahs_read = log.ayah_end - log.ayah_start + 1
    base_points = min(ayahs_read, 5)  # 1 point per ayah, max 5
    if log.is_memorized:
        base_points += 3  # Bonus for memorization
    
    bereket_log_id = f"bereket_log_{uuid.uuid4().hex[:12]}"
    bereket_log = {
        "log_id": bereket_log_id,
        "user_id": user.user_id,
        "activity_id": "quran_reading",
        "date": today,
        "points_earned": base_points,
        "is_secret": False,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.bereket_logs.insert_one(bereket_log)
    
    # Remove MongoDB _id from response (not JSON serializable)
    progress_doc.pop("_id", None)
    
    return {"progress": progress_doc, "bereket_points_earned": base_points}

@api_router.get("/quran/reading-progress")
async def get_reading_progress(authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    
    # Get all reading progress
    progress = await db.quran_reading_progress.find(
        {"user_id": user.user_id},
        {"_id": 0}
    ).sort("created_at", -1).to_list(1000)
    
    # Calculate stats
    total_ayahs_read = sum(p["ayah_end"] - p["ayah_start"] + 1 for p in progress if p.get("is_read"))
    total_memorized = sum(p["ayah_end"] - p["ayah_start"] + 1 for p in progress if p.get("is_memorized"))
    
    # Get unique surahs read
    surahs_read = set(p["surah_number"] for p in progress)
    
    # Calculate juz completion (approximate)
    juz_completed = total_ayahs_read // 200  # Roughly 200 ayahs per juz
    
    return {
        "progress_entries": progress[:100],  # Last 100 entries
        "stats": {
            "total_ayahs_read": total_ayahs_read,
            "total_memorized": total_memorized,
            "surahs_touched": len(surahs_read),
            "juz_completed_estimate": min(juz_completed, 30)
        }
    }

@api_router.get("/quran/reading-progress/surah/{surah_number}")
async def get_surah_reading_progress(surah_number: int, authorization: Optional[str] = None, session_token: Optional[str] = Cookie(None)):
    user = await get_current_user(authorization, session_token)
    
    progress = await db.quran_reading_progress.find(
        {"user_id": user.user_id, "surah_number": surah_number},
        {"_id": 0}
    ).to_list(500)
    
    # Build a set of read and memorized ayahs
    read_ayahs = set()
    memorized_ayahs = set()
    
    for p in progress:
        for ayah in range(p["ayah_start"], p["ayah_end"] + 1):
            if p.get("is_read"):
                read_ayahs.add(ayah)
            if p.get("is_memorized"):
                memorized_ayahs.add(ayah)
    
    return {
        "surah_number": surah_number,
        "read_ayahs": sorted(list(read_ayahs)),
        "memorized_ayahs": sorted(list(memorized_ayahs)),
        "total_read": len(read_ayahs),
        "total_memorized": len(memorized_ayahs)
    }

# Quran multiple ayahs endpoint
@api_router.get("/quran/ayahs/{sura_number}")
async def get_multiple_ayahs(
    sura_number: int,
    start_ayah: int = 1,
    count: int = 10,
    language: str = "bosnian"
):
    if language == "en":
        translation_key = "english_saheeh"
    elif language == "hr":
        translation_key = "bosnian_korkut"  # Fallback for Croatian
    else:
        translation_key = "bosnian_korkut"
    
    try:
        async with httpx.AsyncClient() as http_client:
            url = f"https://quranenc.com/api/v1/translation/sura/{translation_key}/{sura_number}"
            response = await http_client.get(url, timeout=15.0)
            response.raise_for_status()
            
            data = response.json()
            all_ayahs = data.get("result", [])
            
            # Filter by range
            end_ayah = min(start_ayah + count - 1, len(all_ayahs))
            selected_ayahs = all_ayahs[start_ayah - 1:end_ayah]
            
            surah_info = next((s for s in QURAN_SURAHS_INFO if s["number"] == sura_number), None)
            
            return {
                "sura_number": sura_number,
                "sura_info": surah_info,
                "start_ayah": start_ayah,
                "end_ayah": end_ayah,
                "total_ayahs": len(all_ayahs),
                "ayahs": selected_ayahs
            }
    except Exception as e:
        logger.error(f"Error fetching ayahs: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch ayahs")

app.include_router(api_router)

# Moved middleware to top

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()