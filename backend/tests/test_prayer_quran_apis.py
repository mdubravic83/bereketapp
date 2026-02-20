"""
Backend API Tests for Prayer Times and Quran Reader features
Tests the new Aladhan Prayer Times API and QuranEnc API integrations
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestPrayerTimesAPI:
    """Tests for Prayer Times API endpoints - Aladhan integration"""
    
    def test_get_prayer_times_sarajevo(self):
        """Test fetching prayer times for Sarajevo, Bosnia"""
        response = requests.get(f"{BASE_URL}/api/prayer-times/city", params={
            "city": "Sarajevo",
            "country": "Bosnia and Herzegovina"
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate response structure
        assert "city" in data
        assert data["city"] == "Sarajevo"
        assert "country" in data
        assert "date" in data
        assert "hijri_date" in data
        assert "timings" in data
        
        # Validate prayer timings structure
        timings = data["timings"]
        assert "fajr" in timings
        assert "sunrise" in timings
        assert "dhuhr" in timings
        assert "asr" in timings
        assert "maghrib" in timings
        assert "isha" in timings
        
        # Validate time format (HH:MM)
        for prayer, time in timings.items():
            assert ":" in time, f"Prayer time {prayer} should be in HH:MM format"
    
    def test_get_prayer_times_zagreb(self):
        """Test fetching prayer times for Zagreb, Croatia"""
        response = requests.get(f"{BASE_URL}/api/prayer-times/city", params={
            "city": "Zagreb",
            "country": "Croatia"
        })
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["city"] == "Zagreb"
        assert data["country"] == "Croatia"
        assert "timings" in data
        assert len(data["timings"]) == 6  # 6 prayer times
    
    def test_get_prayer_times_mostar(self):
        """Test fetching prayer times for Mostar"""
        response = requests.get(f"{BASE_URL}/api/prayer-times/city", params={
            "city": "Mostar",
            "country": "Bosnia and Herzegovina"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["city"] == "Mostar"
    
    def test_get_prayer_times_tuzla(self):
        """Test fetching prayer times for Tuzla"""
        response = requests.get(f"{BASE_URL}/api/prayer-times/city", params={
            "city": "Tuzla",
            "country": "Bosnia and Herzegovina"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data["city"] == "Tuzla"
    
    def test_get_prayer_times_by_coordinates(self):
        """Test fetching prayer times by coordinates (Sarajevo)"""
        response = requests.get(f"{BASE_URL}/api/prayer-times/coordinates", params={
            "latitude": 43.8563,
            "longitude": 18.4131
        })
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["latitude"] == 43.8563
        assert data["longitude"] == 18.4131
        assert "timings" in data


class TestQuranReaderAPI:
    """Tests for Quran Reader API endpoints - QuranEnc integration"""
    
    def test_get_surahs_info(self):
        """Test fetching list of surahs with info"""
        response = requests.get(f"{BASE_URL}/api/quran/surahs-info")
        
        assert response.status_code == 200
        data = response.json()
        
        # Should return list of surahs
        assert isinstance(data, list)
        assert len(data) >= 10  # At least first 10 surahs
        
        # Validate first surah (Al-Fatihah)
        first_surah = data[0]
        assert first_surah["number"] == 1
        assert first_surah["name"] == "Al-Fatihah"
        assert first_surah["name_arabic"] == "الفاتحة"
        assert first_surah["total_ayahs"] == 7
        assert first_surah["revelation_place"] == "Makkah"
    
    def test_get_ayah_translation_bosnian(self):
        """Test fetching ayah 1:1 (Al-Fatihah) with Bosnian translation"""
        response = requests.get(
            f"{BASE_URL}/api/quran/ayah-translation/1/1",
            params={"language": "bosnian"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate response structure
        assert data["sura"] == 1
        assert data["aya"] == 1
        assert "arabic_text" in data
        assert data["arabic_text"] is not None
        assert len(data["arabic_text"]) > 0  # Arabic text should be present
        
        assert "translation" in data
        assert len(data["translation"]) > 0
        assert "Allah" in data["translation"]
        
        assert data["translator_name"] == "Besim Korkut"
    
    def test_get_ayah_translation_al_fatihah_ayah_2(self):
        """Test fetching ayah 1:2"""
        response = requests.get(
            f"{BASE_URL}/api/quran/ayah-translation/1/2",
            params={"language": "bosnian"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["sura"] == 1
        assert data["aya"] == 2
        assert "arabic_text" in data
        assert "translation" in data
    
    def test_get_full_surah_translation(self):
        """Test fetching complete surah Al-Fatihah with translation"""
        response = requests.get(
            f"{BASE_URL}/api/quran/surah-translation/1",
            params={"language": "bosnian"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["sura_number"] == 1
        assert "sura_info" in data
        assert data["sura_info"]["name"] == "Al-Fatihah"
        
        # Al-Fatihah has 7 ayahs
        assert "ayahs" in data
        assert len(data["ayahs"]) == 7
        
        # Check first ayah structure
        first_ayah = data["ayahs"][0]
        assert "arabic_text" in first_ayah
        assert "translation" in first_ayah
    
    def test_get_ayah_al_baqarah(self):
        """Test fetching ayah from Surah Al-Baqarah (2:255 - Ayatul Kursi)"""
        response = requests.get(
            f"{BASE_URL}/api/quran/ayah-translation/2/255",
            params={"language": "bosnian"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["sura"] == 2
        assert data["aya"] == 255
        assert "arabic_text" in data
        assert "translation" in data


class TestAuthAndIntegration:
    """Test authentication flow and session management"""
    
    def test_login_with_test_credentials(self):
        """Test login with provided test credentials"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "test2026feb@test.com",
            "password": "TestPass123!"
        })
        
        assert response.status_code == 200
        data = response.json()
        
        assert "user" in data
        assert "session_token" in data
        assert data["user"]["email"] == "test2026feb@test.com"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
