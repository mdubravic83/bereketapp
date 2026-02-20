# Bereket App - Kompletna Dokumentacija za Novog Agenta

## 1. PREGLED APLIKACIJE

**Bereket** je mobilno-prilagođena (PWA) web aplikacija namijenjena praktičnim muslimanima za povećanje "Bereketa" (blagoslova) kroz praćenje duhovnih i praktičnih dobrih djela.

### Tehnički Stack
- **Backend:** FastAPI (Python 3.11+), MongoDB
- **Frontend:** React 18, Tailwind CSS, Shadcn/UI komponente
- **Baza podataka:** MongoDB (Atlas ili lokalna)
- **Jezik aplikacije:** Dvojezično (Hrvatski/Bosanski + Engleski)

### Preview URL
```
https://bereket-tracker.preview.emergentagent.com
```

---

## 2. ARHITEKTURA PROJEKTA

```
/app/
├── backend/
│   ├── .env                    # MongoDB URL, DB_NAME
│   ├── requirements.txt        # Python dependencies
│   ├── server.py              # Glavni FastAPI server (SVA logika ovdje)
│   └── tests/                 # Pytest testovi
│
├── frontend/
│   ├── .env                   # REACT_APP_BACKEND_URL
│   ├── package.json           # Node dependencies
│   └── src/
│       ├── App.js             # React Router - sve rute
│       ├── index.js           # Entry point
│       ├── index.css          # Globalni stilovi + arapski fontovi
│       ├── i18n.js            # Internacionalizacija (EN/HR)
│       ├── components/
│       │   ├── Layout.js      # Glavna navigacija
│       │   └── ui/            # Shadcn komponente
│       └── pages/
│           ├── Auth/Login.js, Register.js
│           ├── Dashboard.js
│           ├── Prayers.js         # Praćenje 5 namaza
│           ├── PrayerTimes.js     # Vaktija s korekcijama
│           ├── QuranReader.js     # Čitanje Kurana
│           ├── Quran.js           # Juz tracker
│           ├── Barakah.js         # Bereket bodovni sustav
│           ├── Dhikr.js           # Zikr brojač
│           ├── Sadaqah.js         # Praćenje sadake
│           └── GoodDeeds.js       # Praćenje dobrih djela
│
├── memory/
│   └── PRD.md                 # Product Requirements Document
│
└── test_reports/
    └── iteration_*.json       # Rezultati testiranja
```

---

## 3. BAZA PODATAKA - MongoDB Kolekcije

### Pristup bazi podataka

```python
# U server.py
from pymongo import MongoClient

MONGO_URL = os.environ.get("MONGO_URL")  # Iz backend/.env
DB_NAME = os.environ.get("DB_NAME", "bereket_app")

client = MongoClient(MONGO_URL)
db = client[DB_NAME]
```

### Kolekcije i Schema

#### 3.1 `users` - Korisnici
```javascript
{
  "user_id": "user_abc123",           // UUID
  "email": "korisnik@email.com",
  "name": "Ime Prezime",
  "password_hash": "hashed_password", // bcrypt
  "picture": "url_to_picture",        // Nullable
  "language_preference": "hr",        // "hr" ili "en"
  "created_at": "2026-02-20T10:00:00Z"
}
```

#### 3.2 `user_sessions` - Sesije
```javascript
{
  "session_token": "sess_xyz789",
  "user_id": "user_abc123",
  "expires_at": "2026-02-27T10:00:00Z",
  "created_at": "2026-02-20T10:00:00Z"
}
```

#### 3.3 `prayers` - Dnevni namazi
```javascript
{
  "prayer_id": "prayer_def456",
  "user_id": "user_abc123",
  "date": "2026-02-20",              // Format: YYYY-MM-DD
  "fajr": true,                      // Boolean
  "dhuhr": false,
  "asr": true,
  "maghrib": false,
  "isha": false,
  "created_at": "2026-02-20T05:30:00Z"
}
```

#### 3.4 `prayer_settings` - Postavke vaktije
```javascript
{
  "user_id": "user_abc123",
  "fajr_adjustment": 5,              // Minuta (+/-)
  "dhuhr_adjustment": -2,
  "asr_adjustment": 0,
  "maghrib_adjustment": 3,
  "isha_adjustment": 0,
  "default_city": "Sarajevo",
  "default_country": "Bosnia and Herzegovina",
  "created_at": "2026-02-20T10:00:00Z"
}
```

#### 3.5 `sadaqah` - Sadaka
```javascript
{
  "sadaqah_id": "sadaqah_ghi789",
  "user_id": "user_abc123",
  "amount": 50.00,                   // Iznos
  "currency": "BAM",
  "description": "Pomoć siromašnima",
  "date": "2026-02-20",
  "created_at": "2026-02-20T10:00:00Z"
}
```

#### 3.6 `good_deeds` - Dobra djela
```javascript
{
  "deed_id": "deed_jkl012",
  "user_id": "user_abc123",
  "title": "Pomogao susjedu",
  "description": "Odnio namirnice starijoj osobi",
  "date": "2026-02-20",
  "created_at": "2026-02-20T10:00:00Z"
}
```

#### 3.7 `dhikr_counts` - Zikr brojač
```javascript
{
  "dhikr_id": "dhikr_mno345",
  "user_id": "user_abc123",
  "count": 100,                      // Broj zikra
  "date": "2026-02-20",
  "created_at": "2026-02-20T10:00:00Z"
}
```

#### 3.8 `bereket_logs` - Bereket bodovi
```javascript
{
  "log_id": "bereket_log_pqr678",
  "user_id": "user_abc123",
  "activity_id": "quran_reading",    // ID aktivnosti
  "date": "2026-02-20",
  "points_earned": 3,
  "is_secret": false,                // Tajno djelo (+2 bonus)
  "created_at": "2026-02-20T10:00:00Z"
}
```

#### 3.9 `quran_preferences` - Postavke čitanja Kurana
```javascript
{
  "user_id": "user_abc123",
  "preferred_reciter": "ar.alafasy",
  "show_translation": true,
  "show_arabic": true,
  "reading_mode": "ayah",            // "ayah", "custom", "surah"
  "ayahs_per_view": 5,
  "arabic_font_style": "uthmani",    // "uthmani", "indopak", "simple"
  "last_surah": 2,
  "last_ayah": 15,
  "created_at": "2026-02-20T10:00:00Z"
}
```

#### 3.10 `quran_reading_progress` - Napredak čitanja
```javascript
{
  "progress_id": "reading_stu901",
  "user_id": "user_abc123",
  "surah_number": 2,
  "ayah_start": 1,
  "ayah_end": 10,
  "page_number": null,
  "is_read": true,
  "is_memorized": false,
  "date": "2026-02-20",
  "created_at": "2026-02-20T10:00:00Z"
}
```

#### 3.11 `quran_listened_logs` - Preslušani ajeti
```javascript
{
  "log_id": "listened_vwx234",
  "user_id": "user_abc123",
  "surah_number": 1,
  "ayah_number": 1,
  "reciter_id": "ar.alafasy",
  "date": "2026-02-20",
  "created_at": "2026-02-20T10:00:00Z"
}
```

#### 3.12 `quran_juz_progress` - Džuz napredak
```javascript
{
  "progress_id": "juz_yza567",
  "user_id": "user_abc123",
  "juz_number": 1,                   // 1-30
  "completed": true,
  "completion_date": "2026-02-20"
}
```

---

## 4. API ENDPOINTI

### Autentifikacija
| Metoda | Endpoint | Opis |
|--------|----------|------|
| POST | `/api/auth/register` | Registracija |
| POST | `/api/auth/login` | Prijava |
| POST | `/api/auth/logout` | Odjava |
| GET | `/api/auth/me` | Trenutni korisnik |

### Namazi
| Metoda | Endpoint | Opis |
|--------|----------|------|
| GET | `/api/prayers/today` | Današnji namazi |
| POST | `/api/prayers/update` | Označi namaz |

### Vaktija
| Metoda | Endpoint | Opis |
|--------|----------|------|
| GET | `/api/prayer-times/city?city=X&country=Y` | Vremena po gradu |
| GET | `/api/prayer-times/coordinates?lat=X&lon=Y` | Vremena po koordinatama |
| GET | `/api/prayer-settings` | Korisničke postavke |
| POST | `/api/prayer-settings` | Ažuriraj postavke |

### Kuran
| Metoda | Endpoint | Opis |
|--------|----------|------|
| GET | `/api/quran/surahs-info` | Lista sura (114) |
| GET | `/api/quran/ayah-translation/{sura}/{aya}` | Prijevod ajeta |
| GET | `/api/quran/ayahs/{sura}?start_ayah=X&count=Y` | Više ajeta |
| GET | `/api/quran/reciters` | Lista učača (11) |
| GET | `/api/quran/font-styles` | Stilovi pisanja (3) |
| GET | `/api/quran/audio/{reciter}/{sura}/{aya}` | Audio URL |
| GET | `/api/quran/preferences` | Postavke čitanja |
| POST | `/api/quran/preferences` | Spremi postavke |
| POST | `/api/quran/reading-progress` | Zabilježi čitanje |
| GET | `/api/quran/reading-progress` | Dohvati napredak |
| GET | `/api/quran/reading-progress/surah/{sura}` | Napredak po suri |
| POST | `/api/quran/listened` | Zabilježi preslušano |
| GET | `/api/quran/listened-today` | Danas preslušano |

### Bereket
| Metoda | Endpoint | Opis |
|--------|----------|------|
| GET | `/api/bereket/activities` | Lista aktivnosti (21) |
| POST | `/api/bereket/log` | Zabilježi aktivnost |
| GET | `/api/bereket/today` | Današnji bodovi |
| GET | `/api/bereket/stats` | Statistika |

### Ostalo
| Metoda | Endpoint | Opis |
|--------|----------|------|
| GET/POST | `/api/sadaqah` | Sadaka |
| GET/POST | `/api/good-deeds` | Dobra djela |
| GET/POST | `/api/dhikr/today` | Zikr danas |
| POST | `/api/dhikr/increment` | Povećaj zikr |

---

## 5. VANJSKI API-JI

### 5.1 Aladhan Prayer Times API
- **URL:** `http://api.aladhan.com/v1/timingsByCity`
- **Korištenje:** Vremena namaza
- **API Key:** Nije potreban

### 5.2 QuranEnc API
- **URL:** `https://quranenc.com/api/v1/translation/`
- **Korištenje:** Prijevod Kurana (Besim Korkut)
- **API Key:** Nije potreban

### 5.3 AlQuran Cloud API
- **URL:** `https://api.alquran.cloud/v1/`
- **Korištenje:** Audio učenje Kurana
- **API Key:** Nije potreban

---

## 6. BEREKET BODOVNI SUSTAV

### Aktivnosti i bodovi
| Tier | Aktivnosti | Bodovi |
|------|-----------|--------|
| Basic | Bismillah, Zikr, Nijet, Zahvalnost, Istaghfar, Selam, Dova | 1 |
| Medium | Sadaka, Duha namaz, Rano buđenje, Učenje Kurana, Pomirenje, Post ponedeljak/četvrtak, Halal hrana | 3 |
| Advanced | Istihara, Dvostruko čitanje Kurana, Noćni namaz, Umra/Hadždž | 5 |

### Bonus bodovi
- Tajno djelo: +2 boda
- Hifz (napamet): +3 boda
- Preslušano: 1 bod po ajetu (max 3/dan)

### Dnevni nivoi
| Bodovi | Nivo |
|--------|------|
| 0-4 | Početak putovanja |
| 5-9 | Dan svjesnosti |
| 10-14 | Dan rasta |
| 15-19 | Dan bereketa |
| 20+ | Dan proboja |

---

## 7. TESTNI KORISNIK

```
Email: test2026feb@test.com
Password: TestPass123!
```

---

## 8. POKRETANJE SERVISA

### Backend
```bash
cd /app/backend
sudo supervisorctl restart backend
tail -f /var/log/supervisor/backend.err.log
```

### Frontend
```bash
cd /app/frontend
sudo supervisorctl restart frontend
tail -f /var/log/supervisor/frontend.out.log
```

### Provjera statusa
```bash
sudo supervisorctl status
```

---

## 9. PREUZIMANJE PODATAKA IZ BAZE

### Preko MongoDB Shell
```bash
# Pristup MongoDB-u
mongosh "$MONGO_URL"

# Odaberi bazu
use bereket_app

# Primjeri upita
db.users.find()                              # Svi korisnici
db.prayers.find({date: "2026-02-20"})        # Namazi za datum
db.bereket_logs.find({user_id: "..."})       # Bereket logovi korisnika
db.quran_reading_progress.aggregate([        # Statistika po korisniku
  {$group: {_id: "$user_id", total: {$sum: 1}}}
])
```

### Preko Python skripte
```python
from pymongo import MongoClient
import os

MONGO_URL = os.environ.get("MONGO_URL")
client = MongoClient(MONGO_URL)
db = client["bereket_app"]

# Dohvati sve korisnike
users = list(db.users.find({}, {"_id": 0, "password_hash": 0}))

# Dohvati napredak korisnika
user_id = "user_abc123"
prayers = list(db.prayers.find({"user_id": user_id}, {"_id": 0}))
bereket = list(db.bereket_logs.find({"user_id": user_id}, {"_id": 0}))
quran = list(db.quran_reading_progress.find({"user_id": user_id}, {"_id": 0}))

# Statistika
total_prayers = db.prayers.count_documents({"user_id": user_id})
total_points = sum([log["points_earned"] for log in bereket])
```

### Preko API-ja (curl)
```bash
# Dohvati sesijski token
TOKEN=$(curl -s -X POST "$API_URL/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"test2026feb@test.com","password":"TestPass123!"}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['session_token'])")

# Koristi token za API pozive
curl -s "$API_URL/api/quran/reading-progress" \
  -H "Cookie: session_token=$TOKEN"

curl -s "$API_URL/api/bereket/stats" \
  -H "Cookie: session_token=$TOKEN"
```

---

## 10. POZNATI PROBLEMI I RJEŠENJA

### MongoDB ObjectId
- Uvijek isključi `_id` iz odgovora: `{"_id": 0}`
- Koristi Pydantic modele za serijalizaciju

### CORS
- Backend ima CORS middleware konfiguriran
- Frontend koristi `withCredentials: true` za axios

### Sesije
- JWT token u cookie-u (`session_token`)
- Istek: 7 dana

---

## 11. BUDUĆI ZADACI

### P1 (Prioritet)
- [ ] Hadith API integracija
- [ ] Audio za Aziz Alili (potreban vanjski izvor)

### P2 (Planirano)
- [ ] Push notifikacije za namaze
- [ ] Ramadan mode (praćenje posta)
- [ ] PWA offline podrška

### P3 (Backlog)
- [ ] Community features
- [ ] Analytics dashboard
- [ ] Export podataka

---

## 12. KONTAKT I RESURSI

- **Preview URL:** https://bereket-tracker.preview.emergentagent.com
- **Test izvještaji:** `/app/test_reports/`
- **PRD dokument:** `/app/memory/PRD.md`
