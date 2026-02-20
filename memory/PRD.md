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

9. **Prayer Times (Vaktija) - Separate Page**
   - Shows all 6 prayer times: Fajr, Sunrise, Dhuhr, Asr, Maghrib, Isha
   - Sunrise highlighted with amber styling
   - Individual time adjustments per prayer (+/- minutes)
   - City selection (Sarajevo, Zagreb, Mostar, Tuzla, Rijeka, Split)
   - Geolocation support
   - Hijri date display
   - API: api.aladhan.com

10. **Prayers Tracking - Simple Module**
    - Track 5 daily prayers (Fajr, Dhuhr, Asr, Maghrib, Isha)
    - Simple toggle to mark as completed
    - Daily counter (Today: X/5)
    - No prayer times shown (vaktija is separate)

11. **Enhanced Quran Reader**
    - **Reading Modes:**
      - Single Ayah, Multiple Ayahs (3-20), Full Surah
    - **Display Options:**
      - Toggle Arabic text on/off
      - Toggle Translation on/off (Besim Korkut)
    - **Arabic Font Styles:**
      - Uthmani (Medina Mushaf)
      - IndoPak (Nastaliq)
      - Simple Arabic
    - **Audio Recitation:**
      - 11 Qaris including Aziz Alili (Bošnjački)
      - Mishary Alafasy, Abdul Basit, As-Sudais, Al-Husary, etc.
      - Play/Pause controls (hidden for reciters without audio API)
      - Auto-tracks listened ayahs
    - **Progress Tracking:**
      - Mark as Read (logs progress)
      - Mark as Memorized (hifz tracking)
      - Listened today counter
      - Per-surah progress display
    - **Bereket Points:**
      - 1 point per ayah read (max 5 per action)
      - +3 bonus for memorization
      - 1 point per listened ayah (max 3 per day)
    - APIs: quranenc.com, api.alquran.cloud

---

## Database Schema

### Collections
- `users`: user_id, email, name, password_hash, picture, language_preference, created_at
- `user_sessions`: session_token, user_id, expires_at, created_at
- `prayers`: prayer_id, user_id, date, fajr, dhuhr, asr, maghrib, isha
- `prayer_settings`: user_id, fajr_adjustment, dhuhr_adjustment, asr_adjustment, maghrib_adjustment, isha_adjustment, default_city, default_country
- `sadaqah`: sadaqah_id, user_id, amount, description, date
- `good_deeds`: deed_id, user_id, title, description, date
- `dhikr_counts`: dhikr_id, user_id, count, date
- `bereket_logs`: log_id, user_id, activity_id, date, points_earned, is_secret
- `bereket_reflections`: reflection_id, user_id, date, question1-3
- `quran_juz_progress`: progress_id, user_id, juz_number, completed, completion_date
- `quran_surah_progress`: progress_id, user_id, surah_number, surah_name, reading_completed, memorization_status, notes
- `quran_daily_log`: log_id, user_id, date, pages_read, time_spent
- `quran_preferences`: user_id, preferred_reciter, show_translation, show_arabic, reading_mode, ayahs_per_view, last_surah, last_ayah
- `quran_reading_progress`: progress_id, user_id, surah_number, ayah_start, ayah_end, is_read, is_memorized, date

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
- GET `/api/quran/ayahs/{sura}?start_ayah=X&count=Y` (multiple ayahs)
- GET `/api/quran/reciters` (list of Qaris)
- GET `/api/quran/audio/{reciter_id}/{sura}/{aya}` (audio URL)
- GET `/api/quran/preferences` (user reading preferences)
- POST `/api/quran/preferences` (save preferences)
- POST `/api/quran/reading-progress` (log read/memorized)
- GET `/api/quran/reading-progress` (get all progress)
- GET `/api/quran/reading-progress/surah/{sura}` (per-surah progress)

### Prayer Times & Settings
- GET `/api/prayer-times/city?city=X&country=Y`
- GET `/api/prayer-times/coordinates?latitude=X&longitude=Y`
- GET `/api/prayer-settings` (user time adjustments)
- POST `/api/prayer-settings` (update adjustments)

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
https://bereket-tracker.preview.emergentagent.com
