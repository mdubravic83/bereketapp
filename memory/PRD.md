# Bereket App - Product Requirements Document

## Overview
Mobile-first (PWA) and web application to help practicing Muslims increase their "Bereket" (blessings) through tracking spiritual and practical good deeds.

## Tech Stack
- **Backend:** FastAPI (Python), MongoDB
- **Frontend:** React, Tailwind CSS, Shadcn/UI
- **APIs:** QuranEnc, Aladhan Prayer Times

## Languages
- English (EN)
- Croatian/Bosnian (HR)

---

## Implemented Features

### Core Features (Completed)
1. **User Authentication**
   - JWT-based registration/login
   - Google OAuth integration
   - Session management with cookies

2. **Dashboard**
   - Daily overview of spiritual activities
   - Quick stats display
   - Daily verse and hadith

3. **Prayer Tracker**
   - Track 5 daily prayers (Fajr, Dhuhr, Asr, Maghrib, Isha)
   - Daily completion progress

4. **Sadaqah (Charity) Tracker**
   - Record charity amounts with descriptions
   - History view

5. **Good Deeds Log**
   - Log daily good deeds
   - Title and description

6. **Dhikr Counter**
   - Digital tasbih counter
   - Daily count tracking

7. **Bereket Points System (Gamification)**
   - 21 activities across 3 tiers:
     - Basic (1 point): Bismillah, Dhikr, Intention, etc.
     - Medium (3 points): Sadaqah, Duha prayer, Early waking, etc.
     - Advanced (5 points): Istikhara, Double Quran, etc.
   - Daily levels: Starting Journey → Awareness → Growth → Barakah → Breakthrough
   - Secret deed bonus (+2 points)
   - Streak tracking

8. **Quran Juz Tracker**
   - Track completion of 30 Juz
   - Progress visualization

### New Features (February 2026)

9. **Quran Reader (QuranEnc API)**
   - Read Quran with Bosnian/Croatian translation (Besim Korkut)
   - Arabic text display
   - Surah selector (114 surahs)
   - Ayah navigation (Previous/Next)
   - Ayah view mode (single verse)
   - Surah view mode (full chapter)
   - API: quranenc.com

10. **Prayer Times (Aladhan API)**
    - Daily prayer times display
    - Popular cities: Sarajevo, Zagreb, Mostar, Tuzla, Rijeka, Split
    - Custom city/country search
    - Geolocation support
    - Hijri date display
    - Current prayer highlighting
    - API: api.aladhan.com

---

## Database Schema

### Collections
- `users`: user_id, email, name, password_hash, picture, language_preference, created_at
- `user_sessions`: session_token, user_id, expires_at, created_at
- `prayers`: prayer_id, user_id, date, fajr, dhuhr, asr, maghrib, isha
- `sadaqah`: sadaqah_id, user_id, amount, description, date
- `good_deeds`: deed_id, user_id, title, description, date
- `dhikr_counts`: dhikr_id, user_id, count, date
- `bereket_logs`: log_id, user_id, activity_id, date, points_earned, is_secret
- `bereket_reflections`: reflection_id, user_id, date, question1-3
- `quran_juz_progress`: progress_id, user_id, juz_number, completed, completion_date
- `quran_surah_progress`: progress_id, user_id, surah_number, surah_name, reading_completed, memorization_status, notes
- `quran_daily_log`: log_id, user_id, date, pages_read, time_spent

---

## API Endpoints

### Authentication
- POST `/api/auth/register`
- POST `/api/auth/login`
- POST `/api/auth/logout`
- GET `/api/auth/me`

### Prayer & Good Deeds
- GET/POST `/api/prayers/today`, `/api/prayers/update`
- GET/POST `/api/sadaqah`
- GET/POST `/api/good-deeds`
- GET/POST `/api/dhikr/today`, `/api/dhikr/increment`

### Bereket System
- GET `/api/bereket/activities`
- POST `/api/bereket/log`
- GET `/api/bereket/today`
- GET `/api/bereket/stats`

### Quran
- GET `/api/quran/juz/progress`
- POST `/api/quran/juz/update`
- GET `/api/quran/surahs-info`
- GET `/api/quran/ayah-translation/{sura}/{aya}`
- GET `/api/quran/surah-translation/{sura}`

### Prayer Times
- GET `/api/prayer-times/city?city=X&country=Y`
- GET `/api/prayer-times/coordinates?latitude=X&longitude=Y`

---

## Upcoming Tasks (P1)

### Hadith API Integration
- Integrate hadith API for daily hadith with source
- Consider: hadithapi.com, sunnah.com/api

---

## Future Features (Backlog)

1. **Community Features**
   - Share achievements
   - Group challenges

2. **Ramadan Mode**
   - Fasting tracker
   - Taraweeh tracking
   - Iftar/Suhoor times

3. **Notifications**
   - Prayer time reminders
   - Streak reminders

4. **PWA Enhancements**
   - Offline support
   - Push notifications
   - Add to home screen

5. **Analytics Dashboard**
   - Monthly/yearly statistics
   - Progress graphs
   - Export data

---

## Test Credentials
- Email: test2026feb@test.com
- Password: TestPass123!

## Preview URL
https://barakah-app.preview.emergentagent.com
