#!/usr/bin/env python3
"""
Bereket App - Database Export Script
=====================================
Skripta za preuzimanje i izvoz podataka iz MongoDB baze.

Korištenje:
    python export_data.py --all              # Izvezi sve kolekcije
    python export_data.py --users            # Samo korisnici
    python export_data.py --user-id USER_ID  # Podaci jednog korisnika
    python export_data.py --stats            # Statistika
"""

import os
import json
import argparse
from datetime import datetime
from pymongo import MongoClient

# Konfiguracija
MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DB_NAME", "bereket_app")

# Kolekcije
COLLECTIONS = [
    "users",
    "user_sessions", 
    "prayers",
    "prayer_settings",
    "sadaqah",
    "good_deeds",
    "dhikr_counts",
    "bereket_logs",
    "quran_preferences",
    "quran_reading_progress",
    "quran_listened_logs",
    "quran_juz_progress"
]

def get_db():
    """Povezivanje s bazom podataka"""
    client = MongoClient(MONGO_URL)
    return client[DB_NAME]

def export_collection(db, collection_name, output_dir="exports"):
    """Izvoz jedne kolekcije u JSON"""
    os.makedirs(output_dir, exist_ok=True)
    
    # Dohvati sve dokumente (bez ObjectId)
    docs = list(db[collection_name].find({}, {"_id": 0}))
    
    # Spremi u JSON
    filename = f"{output_dir}/{collection_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(docs, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"✓ Izvezeno {len(docs)} dokumenata iz '{collection_name}' -> {filename}")
    return docs

def export_all(db):
    """Izvoz svih kolekcija"""
    print("\n📦 Izvoz svih kolekcija...")
    print("=" * 50)
    
    for collection in COLLECTIONS:
        try:
            export_collection(db, collection)
        except Exception as e:
            print(f"✗ Greška pri izvozu '{collection}': {e}")
    
    print("\n✓ Izvoz završen!")

def export_user_data(db, user_id):
    """Izvoz svih podataka jednog korisnika"""
    print(f"\n👤 Izvoz podataka za korisnika: {user_id}")
    print("=" * 50)
    
    output_dir = f"exports/user_{user_id}"
    os.makedirs(output_dir, exist_ok=True)
    
    user_data = {}
    
    # Korisnik
    user = db.users.find_one({"user_id": user_id}, {"_id": 0, "password_hash": 0})
    if user:
        user_data["user"] = user
        print(f"✓ Korisnik pronađen: {user.get('email')}")
    else:
        print(f"✗ Korisnik nije pronađen!")
        return
    
    # Namazi
    prayers = list(db.prayers.find({"user_id": user_id}, {"_id": 0}))
    user_data["prayers"] = prayers
    print(f"✓ Namazi: {len(prayers)} zapisa")
    
    # Postavke vaktije
    settings = db.prayer_settings.find_one({"user_id": user_id}, {"_id": 0})
    user_data["prayer_settings"] = settings
    print(f"✓ Postavke vaktije: {'Da' if settings else 'Ne'}")
    
    # Sadaka
    sadaqah = list(db.sadaqah.find({"user_id": user_id}, {"_id": 0}))
    user_data["sadaqah"] = sadaqah
    print(f"✓ Sadaka: {len(sadaqah)} zapisa")
    
    # Dobra djela
    deeds = list(db.good_deeds.find({"user_id": user_id}, {"_id": 0}))
    user_data["good_deeds"] = deeds
    print(f"✓ Dobra djela: {len(deeds)} zapisa")
    
    # Zikr
    dhikr = list(db.dhikr_counts.find({"user_id": user_id}, {"_id": 0}))
    user_data["dhikr"] = dhikr
    print(f"✓ Zikr: {len(dhikr)} zapisa")
    
    # Bereket bodovi
    bereket = list(db.bereket_logs.find({"user_id": user_id}, {"_id": 0}))
    user_data["bereket_logs"] = bereket
    total_points = sum(log.get("points_earned", 0) for log in bereket)
    print(f"✓ Bereket: {len(bereket)} zapisa, ukupno {total_points} bodova")
    
    # Kuran postavke
    quran_prefs = db.quran_preferences.find_one({"user_id": user_id}, {"_id": 0})
    user_data["quran_preferences"] = quran_prefs
    print(f"✓ Kuran postavke: {'Da' if quran_prefs else 'Ne'}")
    
    # Kuran napredak
    reading = list(db.quran_reading_progress.find({"user_id": user_id}, {"_id": 0}))
    user_data["quran_reading_progress"] = reading
    print(f"✓ Kuran čitanje: {len(reading)} zapisa")
    
    # Preslušano
    listened = list(db.quran_listened_logs.find({"user_id": user_id}, {"_id": 0}))
    user_data["quran_listened"] = listened
    print(f"✓ Preslušano: {len(listened)} zapisa")
    
    # Džuz napredak
    juz = list(db.quran_juz_progress.find({"user_id": user_id}, {"_id": 0}))
    user_data["quran_juz_progress"] = juz
    print(f"✓ Džuz napredak: {len(juz)} zapisa")
    
    # Spremi sve
    filename = f"{output_dir}/complete_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(user_data, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"\n📄 Svi podaci spremljeni u: {filename}")
    return user_data

def show_stats(db):
    """Prikaži statistiku baze"""
    print("\n📊 Statistika baze podataka")
    print("=" * 50)
    
    # Broj korisnika
    users_count = db.users.count_documents({})
    print(f"👥 Ukupno korisnika: {users_count}")
    
    # Aktivni korisnici (imaju barem jedan zapis)
    active_users = db.prayers.distinct("user_id")
    print(f"✓ Aktivnih korisnika (namazi): {len(active_users)}")
    
    # Namazi
    prayers_count = db.prayers.count_documents({})
    completed_fajr = db.prayers.count_documents({"fajr": True})
    print(f"🕌 Ukupno namaz zapisa: {prayers_count}")
    print(f"   - Sabah obavljen: {completed_fajr} puta")
    
    # Bereket bodovi
    bereket_pipeline = [
        {"$group": {"_id": None, "total_points": {"$sum": "$points_earned"}}}
    ]
    bereket_result = list(db.bereket_logs.aggregate(bereket_pipeline))
    total_points = bereket_result[0]["total_points"] if bereket_result else 0
    print(f"⭐ Ukupno Bereket bodova: {total_points}")
    
    # Kuran čitanje
    reading_count = db.quran_reading_progress.count_documents({})
    memorized_count = db.quran_reading_progress.count_documents({"is_memorized": True})
    print(f"📖 Kuran zapisi: {reading_count}")
    print(f"   - Napamet naučeno: {memorized_count}")
    
    # Preslušano
    listened_count = db.quran_listened_logs.count_documents({})
    print(f"🎧 Preslušanih ajeta: {listened_count}")
    
    # Sadaka
    sadaqah_pipeline = [
        {"$group": {"_id": None, "total": {"$sum": "$amount"}}}
    ]
    sadaqah_result = list(db.sadaqah.aggregate(sadaqah_pipeline))
    total_sadaqah = sadaqah_result[0]["total"] if sadaqah_result else 0
    print(f"💰 Ukupna sadaka: {total_sadaqah}")
    
    # Top korisnici po bodovima
    top_users_pipeline = [
        {"$group": {"_id": "$user_id", "points": {"$sum": "$points_earned"}}},
        {"$sort": {"points": -1}},
        {"$limit": 5}
    ]
    top_users = list(db.bereket_logs.aggregate(top_users_pipeline))
    print(f"\n🏆 Top 5 korisnika po bodovima:")
    for i, user in enumerate(top_users, 1):
        print(f"   {i}. {user['_id'][:20]}... - {user['points']} bodova")

def list_users(db):
    """Prikaži listu korisnika"""
    print("\n👥 Lista korisnika")
    print("=" * 50)
    
    users = db.users.find({}, {"_id": 0, "password_hash": 0})
    for user in users:
        print(f"  ID: {user.get('user_id')}")
        print(f"  Email: {user.get('email')}")
        print(f"  Ime: {user.get('name')}")
        print(f"  Jezik: {user.get('language_preference', 'en')}")
        print("-" * 30)

def main():
    parser = argparse.ArgumentParser(description="Bereket App - Database Export")
    parser.add_argument("--all", action="store_true", help="Izvezi sve kolekcije")
    parser.add_argument("--users", action="store_true", help="Prikaži listu korisnika")
    parser.add_argument("--user-id", type=str, help="Izvezi podatke za korisnika")
    parser.add_argument("--stats", action="store_true", help="Prikaži statistiku")
    parser.add_argument("--collection", type=str, help="Izvezi specifičnu kolekciju")
    
    args = parser.parse_args()
    
    try:
        db = get_db()
        print(f"✓ Povezano s bazom: {DB_NAME}")
    except Exception as e:
        print(f"✗ Greška pri povezivanju: {e}")
        return
    
    if args.all:
        export_all(db)
    elif args.users:
        list_users(db)
    elif args.user_id:
        export_user_data(db, args.user_id)
    elif args.stats:
        show_stats(db)
    elif args.collection:
        export_collection(db, args.collection)
    else:
        # Default: prikaži statistiku
        show_stats(db)
        print("\n💡 Koristi --help za više opcija")

if __name__ == "__main__":
    main()
