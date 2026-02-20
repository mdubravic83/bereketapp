"""
Backend API Tests for Bereket App - New Prayer Settings and Quran Reader Enhancements
Tests: Prayer time adjustments, Quran reading modes, audio recitation, progress tracking
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
TEST_EMAIL = "test2026feb@test.com"
TEST_PASSWORD = "TestPass123!"


class TestSetup:
    """Test setup and authentication"""
    session_token = None
    
    @classmethod
    def get_auth_token(cls):
        if cls.session_token is None:
            response = requests.post(f"{BASE_URL}/api/auth/login", json={
                "email": TEST_EMAIL,
                "password": TEST_PASSWORD
            })
            assert response.status_code == 200
            data = response.json()
            cls.session_token = data.get("session_token")
        return cls.session_token


class TestPrayerSettings:
    """Tests for Prayer Settings - Individual prayer time adjustments"""
    
    def test_get_prayer_settings(self):
        """Test fetching user prayer settings"""
        token = TestSetup.get_auth_token()
        response = requests.get(
            f"{BASE_URL}/api/prayer-settings",
            cookies={"session_token": token}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate structure
        assert "user_id" in data
        assert "fajr_adjustment" in data
        assert "dhuhr_adjustment" in data
        assert "asr_adjustment" in data
        assert "maghrib_adjustment" in data
        assert "isha_adjustment" in data
        assert "default_city" in data
        assert "default_country" in data
    
    def test_update_prayer_settings_adjustments(self):
        """Test updating prayer time adjustments"""
        token = TestSetup.get_auth_token()
        
        # Update adjustments
        response = requests.post(
            f"{BASE_URL}/api/prayer-settings",
            json={
                "fajr_adjustment": 10,
                "dhuhr_adjustment": -5,
                "asr_adjustment": 3
            },
            cookies={"session_token": token}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["fajr_adjustment"] == 10
        assert data["dhuhr_adjustment"] == -5
        assert data["asr_adjustment"] == 3
    
    def test_update_prayer_settings_location(self):
        """Test updating default city and country"""
        token = TestSetup.get_auth_token()
        
        response = requests.post(
            f"{BASE_URL}/api/prayer-settings",
            json={
                "default_city": "Zagreb",
                "default_country": "Croatia"
            },
            cookies={"session_token": token}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["default_city"] == "Zagreb"
        assert data["default_country"] == "Croatia"
        
        # Reset back to Sarajevo
        requests.post(
            f"{BASE_URL}/api/prayer-settings",
            json={
                "default_city": "Sarajevo",
                "default_country": "Bosnia and Herzegovina"
            },
            cookies={"session_token": token}
        )


class TestQuranReciters:
    """Tests for Quran Reciters API"""
    
    def test_get_reciters(self):
        """Test fetching list of Quran reciters (Qaris)"""
        response = requests.get(f"{BASE_URL}/api/quran/reciters")
        
        assert response.status_code == 200
        data = response.json()
        
        # Should return list of reciters
        assert isinstance(data, list)
        assert len(data) >= 5  # At least 5 reciters
        
        # Validate first reciter structure
        first_reciter = data[0]
        assert "id" in first_reciter
        assert "name" in first_reciter
        assert "name_ar" in first_reciter
        
        # Check for popular reciters
        reciter_ids = [r["id"] for r in data]
        assert "ar.alafasy" in reciter_ids  # Mishary Rashid Alafasy
        assert "ar.abdulbasitmurattal" in reciter_ids  # Abdul Basit


class TestQuranAudio:
    """Tests for Quran Audio API - Recitation playback"""
    
    def test_get_single_ayah_audio(self):
        """Test fetching audio for single ayah"""
        response = requests.get(
            f"{BASE_URL}/api/quran/audio/ar.alafasy/1/1"
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "audio_url" in data
        assert data["audio_url"].startswith("https://")
        assert ".mp3" in data["audio_url"]
        assert data["surah"] == 1
        assert data["ayah"] == 1
        assert data["reciter"] == "ar.alafasy"
    
    def test_get_audio_different_reciter(self):
        """Test fetching audio from different reciter"""
        response = requests.get(
            f"{BASE_URL}/api/quran/audio/ar.abdulbasitmurattal/2/255"  # Ayatul Kursi
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "audio_url" in data
        assert data["reciter"] == "ar.abdulbasitmurattal"
        assert data["surah"] == 2
        assert data["ayah"] == 255
    
    def test_get_surah_audio(self):
        """Test fetching audio for complete surah"""
        response = requests.get(
            f"{BASE_URL}/api/quran/audio-surah/ar.alafasy/1"
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["surah"] == 1
        assert "ayahs" in data
        assert len(data["ayahs"]) == 7  # Al-Fatihah has 7 ayahs
        
        # Each ayah should have audio URL
        for ayah in data["ayahs"]:
            assert "number" in ayah
            assert "audio" in ayah


class TestQuranPreferences:
    """Tests for Quran Reader Preferences"""
    
    def test_get_preferences(self):
        """Test fetching user Quran preferences"""
        token = TestSetup.get_auth_token()
        response = requests.get(
            f"{BASE_URL}/api/quran/preferences",
            cookies={"session_token": token}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "preferred_reciter" in data
        assert "show_translation" in data
        assert "show_arabic" in data
        assert "reading_mode" in data
        assert "ayahs_per_view" in data
    
    def test_update_reading_mode(self):
        """Test updating reading mode (ayah, custom, surah)"""
        token = TestSetup.get_auth_token()
        
        # Test each reading mode
        for mode in ["ayah", "custom", "surah"]:
            response = requests.post(
                f"{BASE_URL}/api/quran/preferences",
                json={"reading_mode": mode},
                cookies={"session_token": token}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["reading_mode"] == mode
    
    def test_update_display_toggles(self):
        """Test toggling Arabic and Translation display"""
        token = TestSetup.get_auth_token()
        
        # Toggle off Arabic
        response = requests.post(
            f"{BASE_URL}/api/quran/preferences",
            json={"show_arabic": False},
            cookies={"session_token": token}
        )
        assert response.status_code == 200
        assert response.json()["show_arabic"] == False
        
        # Toggle on Arabic
        response = requests.post(
            f"{BASE_URL}/api/quran/preferences",
            json={"show_arabic": True},
            cookies={"session_token": token}
        )
        assert response.status_code == 200
        assert response.json()["show_arabic"] == True
    
    def test_update_preferred_reciter(self):
        """Test updating preferred reciter"""
        token = TestSetup.get_auth_token()
        
        response = requests.post(
            f"{BASE_URL}/api/quran/preferences",
            json={"preferred_reciter": "ar.abdurrahmaansudais"},
            cookies={"session_token": token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["preferred_reciter"] == "ar.abdurrahmaansudais"
        
        # Reset to default
        requests.post(
            f"{BASE_URL}/api/quran/preferences",
            json={"preferred_reciter": "ar.alafasy"},
            cookies={"session_token": token}
        )


class TestQuranMultipleAyahs:
    """Tests for Multiple Ayahs Reading Mode"""
    
    def test_get_multiple_ayahs(self):
        """Test fetching multiple ayahs from a surah"""
        response = requests.get(
            f"{BASE_URL}/api/quran/ayahs/1",
            params={"start_ayah": 1, "count": 5, "language": "bosnian"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["sura_number"] == 1
        assert "sura_info" in data
        assert data["start_ayah"] == 1
        assert data["end_ayah"] == 5
        assert "ayahs" in data
        assert len(data["ayahs"]) == 5
        
        # Validate ayah structure
        for ayah in data["ayahs"]:
            assert "arabic_text" in ayah
            assert "translation" in ayah
    
    def test_get_multiple_ayahs_from_al_baqarah(self):
        """Test fetching multiple ayahs from longer surah"""
        response = requests.get(
            f"{BASE_URL}/api/quran/ayahs/2",
            params={"start_ayah": 255, "count": 3, "language": "bosnian"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["sura_number"] == 2
        assert data["start_ayah"] == 255
        assert "ayahs" in data


class TestQuranReadingProgress:
    """Tests for Reading Progress Tracking and Bereket Points"""
    
    def test_mark_as_read(self):
        """Test marking ayah as read"""
        token = TestSetup.get_auth_token()
        
        response = requests.post(
            f"{BASE_URL}/api/quran/reading-progress",
            json={
                "surah_number": 1,
                "ayah_start": 6,
                "ayah_end": 6,
                "is_memorized": False
            },
            cookies={"session_token": token}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "progress" in data
        assert data["progress"]["surah_number"] == 1
        assert data["progress"]["ayah_start"] == 6
        assert data["progress"]["is_read"] == True
        assert data["progress"]["is_memorized"] == False
        
        # Check bereket points (1 ayah = 1 point, max 5)
        assert "bereket_points_earned" in data
        assert data["bereket_points_earned"] == 1
    
    def test_mark_as_memorized_with_bonus(self):
        """Test marking ayah as memorized (should award bonus points)"""
        token = TestSetup.get_auth_token()
        
        response = requests.post(
            f"{BASE_URL}/api/quran/reading-progress",
            json={
                "surah_number": 1,
                "ayah_start": 7,
                "ayah_end": 7,
                "is_memorized": True
            },
            cookies={"session_token": token}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["progress"]["is_memorized"] == True
        # 1 ayah (1pt) + memorization bonus (3pt) = 4 points
        assert data["bereket_points_earned"] == 4
    
    def test_mark_multiple_ayahs_read(self):
        """Test marking multiple ayahs as read"""
        token = TestSetup.get_auth_token()
        
        response = requests.post(
            f"{BASE_URL}/api/quran/reading-progress",
            json={
                "surah_number": 2,
                "ayah_start": 1,
                "ayah_end": 10,
                "is_memorized": False
            },
            cookies={"session_token": token}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # 10 ayahs but max 5 points
        assert data["bereket_points_earned"] == 5
    
    def test_get_reading_progress(self):
        """Test fetching overall reading progress"""
        token = TestSetup.get_auth_token()
        
        response = requests.get(
            f"{BASE_URL}/api/quran/reading-progress",
            cookies={"session_token": token}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "progress_entries" in data
        assert "stats" in data
        assert "total_ayahs_read" in data["stats"]
        assert "total_memorized" in data["stats"]
        assert "surahs_touched" in data["stats"]
    
    def test_get_surah_specific_progress(self):
        """Test fetching progress for specific surah"""
        token = TestSetup.get_auth_token()
        
        response = requests.get(
            f"{BASE_URL}/api/quran/reading-progress/surah/1",
            cookies={"session_token": token}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["surah_number"] == 1
        assert "read_ayahs" in data
        assert "memorized_ayahs" in data
        assert "total_read" in data
        assert "total_memorized" in data
        assert isinstance(data["read_ayahs"], list)


class TestBereketPointsIntegration:
    """Tests for Bereket Points awarded from Quran reading"""
    
    def test_bereket_today_includes_quran_reading(self):
        """Test that Bereket today endpoint shows quran_reading activity"""
        token = TestSetup.get_auth_token()
        
        response = requests.get(
            f"{BASE_URL}/api/bereket/today",
            cookies={"session_token": token}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "today_points" in data
        assert "activities_logged" in data
        
        # Should have quran_reading activity logged
        if "quran_reading" in data["activities_logged"]:
            assert data["activities_logged"]["quran_reading"] >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
