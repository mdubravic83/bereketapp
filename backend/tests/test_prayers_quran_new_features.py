"""
Backend API tests for Bereket App - New Features (Iteration 4)
- Prayers page: Simple tracking without times
- Prayer Times page: All 6 times including Sunrise
- Quran Reader: Font styles, Aziz Alili reciter, listened tracking
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test credentials
TEST_EMAIL = "test2026feb@test.com"
TEST_PASSWORD = "TestPass123!"


class TestAuthentication:
    """Authentication tests"""
    
    session_token = None
    
    def test_login(self):
        """Test login to get session token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        })
        assert response.status_code == 200, f"Login failed: {response.text}"
        
        data = response.json()
        assert "session_token" in data
        assert "user" in data
        TestAuthentication.session_token = data["session_token"]
        print(f"✓ Login successful, got session token")


class TestQuranReciters:
    """Test Quran reciters including Aziz Alili"""
    
    def test_get_reciters(self):
        """Test GET /api/quran/reciters - should include Aziz Alili"""
        response = requests.get(f"{BASE_URL}/api/quran/reciters")
        assert response.status_code == 200
        
        reciters = response.json()
        assert isinstance(reciters, list)
        assert len(reciters) > 0
        
        # Check for Aziz Alili (Bosnian Qari)
        aziz_alili = next((r for r in reciters if r["id"] == "aziz_alili"), None)
        assert aziz_alili is not None, "Aziz Alili not found in reciters"
        assert aziz_alili["name"] == "Aziz Alili"
        assert aziz_alili.get("is_bosnian") == True
        
        print(f"✓ Found {len(reciters)} reciters, including Aziz Alili (Bosnian Qari)")
        
        # Print all reciters
        for r in reciters:
            bosnian_tag = " [Bosnian]" if r.get("is_bosnian") else ""
            print(f"  - {r['name']} ({r['id']}){bosnian_tag}")


class TestQuranFontStyles:
    """Test Quran Arabic font styles"""
    
    def test_get_font_styles(self):
        """Test GET /api/quran/font-styles - Uthmani, IndoPak, Simple"""
        response = requests.get(f"{BASE_URL}/api/quran/font-styles")
        assert response.status_code == 200
        
        font_styles = response.json()
        assert isinstance(font_styles, list)
        assert len(font_styles) >= 3
        
        # Check for required font styles
        style_ids = [s["id"] for s in font_styles]
        assert "uthmani" in style_ids, "Uthmani font style not found"
        assert "indopak" in style_ids, "IndoPak font style not found"
        assert "simple" in style_ids, "Simple font style not found"
        
        print(f"✓ Found {len(font_styles)} font styles:")
        for style in font_styles:
            print(f"  - {style['name']} ({style['id']})")


class TestPrayerTimesAPI:
    """Test Prayer Times API with Sunrise included"""
    
    def test_get_prayer_times_city(self):
        """Test GET /api/prayer-times/city - should include Sunrise"""
        response = requests.get(f"{BASE_URL}/api/prayer-times/city", params={
            "city": "Sarajevo",
            "country": "Bosnia and Herzegovina"
        })
        assert response.status_code == 200
        
        data = response.json()
        assert "timings" in data
        
        timings = data["timings"]
        # Check all 6 prayer times including Sunrise
        required_times = ["fajr", "sunrise", "dhuhr", "asr", "maghrib", "isha"]
        for prayer in required_times:
            assert prayer in timings, f"Missing {prayer} in prayer times"
            assert timings[prayer] is not None, f"{prayer} time is None"
            assert ":" in timings[prayer], f"{prayer} time format invalid"
        
        print(f"✓ Prayer times for Sarajevo include all 6 times:")
        for prayer in required_times:
            print(f"  - {prayer.capitalize()}: {timings[prayer]}")


class TestPrayerSettings:
    """Test Prayer Settings API for time adjustments"""
    
    def test_get_prayer_settings(self):
        """Test GET /api/prayer-settings"""
        headers = {"Authorization": f"Bearer {TestAuthentication.session_token}"}
        response = requests.get(f"{BASE_URL}/api/prayer-settings", headers=headers)
        
        assert response.status_code == 200
        
        settings = response.json()
        # Check all adjustment fields exist
        for prayer in ["fajr", "dhuhr", "asr", "maghrib", "isha"]:
            key = f"{prayer}_adjustment"
            assert key in settings, f"Missing {key} in settings"
        
        assert "default_city" in settings
        assert "default_country" in settings
        
        print(f"✓ Prayer settings retrieved with all adjustment fields")
    
    def test_update_prayer_adjustment(self):
        """Test POST /api/prayer-settings - update time adjustment"""
        headers = {"Authorization": f"Bearer {TestAuthentication.session_token}"}
        
        # Set Fajr adjustment to +2 minutes
        response = requests.post(f"{BASE_URL}/api/prayer-settings", 
            headers=headers,
            json={"fajr_adjustment": 2}
        )
        
        assert response.status_code == 200
        
        settings = response.json()
        assert settings["fajr_adjustment"] == 2
        
        print(f"✓ Updated Fajr adjustment to +2 minutes")
        
        # Reset it back to 0
        requests.post(f"{BASE_URL}/api/prayer-settings", 
            headers=headers,
            json={"fajr_adjustment": 0}
        )


class TestQuranListenedTracking:
    """Test Quran listening tracking and Bereket points"""
    
    def test_get_listened_today(self):
        """Test GET /api/quran/listened-today"""
        headers = {"Authorization": f"Bearer {TestAuthentication.session_token}"}
        response = requests.get(f"{BASE_URL}/api/quran/listened-today", headers=headers)
        
        assert response.status_code == 200
        
        data = response.json()
        assert "count" in data
        assert "listened_ayahs" in data
        assert isinstance(data["listened_ayahs"], list)
        
        print(f"✓ Listened today: {data['count']} ayahs")
    
    def test_log_listened_ayah(self):
        """Test POST /api/quran/listened - log listening and award points"""
        headers = {"Authorization": f"Bearer {TestAuthentication.session_token}"}
        
        import random
        random_ayah = random.randint(1, 7)
        
        response = requests.post(f"{BASE_URL}/api/quran/listened", 
            headers=headers,
            json={
                "surah_number": 1,
                "ayah_number": random_ayah,
                "reciter_id": "ar.alafasy"
            }
        )
        
        assert response.status_code == 200
        
        data = response.json()
        assert "message" in data
        assert "bereket_points_earned" in data
        
        print(f"✓ Logged listening for Surah 1, Ayah {random_ayah}")
        print(f"  - Message: {data['message']}")
        print(f"  - Points earned: {data['bereket_points_earned']}")


class TestPrayersSimpleTracking:
    """Test Prayers API (simple tracking without times)"""
    
    def test_get_today_prayers(self):
        """Test GET /api/prayers/today - simple prayer tracking"""
        headers = {"Authorization": f"Bearer {TestAuthentication.session_token}"}
        response = requests.get(f"{BASE_URL}/api/prayers/today", headers=headers)
        
        assert response.status_code == 200
        
        data = response.json()
        # Should have 5 prayer flags (no times)
        prayers = ["fajr", "dhuhr", "asr", "maghrib", "isha"]
        for prayer in prayers:
            assert prayer in data, f"Missing {prayer} in prayer tracking"
            assert isinstance(data[prayer], bool), f"{prayer} should be boolean"
        
        print(f"✓ Prayers tracking (simple, no times):")
        for prayer in prayers:
            status = "✓" if data[prayer] else "○"
            print(f"  {status} {prayer.capitalize()}")
    
    def test_update_prayer(self):
        """Test POST /api/prayers/update"""
        headers = {"Authorization": f"Bearer {TestAuthentication.session_token}"}
        
        response = requests.post(f"{BASE_URL}/api/prayers/update",
            headers=headers,
            json={"prayer_name": "dhuhr", "completed": True}
        )
        
        assert response.status_code == 200
        
        data = response.json()
        assert data["dhuhr"] == True
        
        print(f"✓ Updated Dhuhr to completed")


class TestQuranPreferences:
    """Test Quran preferences including font style"""
    
    def test_get_preferences(self):
        """Test GET /api/quran/preferences"""
        headers = {"Authorization": f"Bearer {TestAuthentication.session_token}"}
        response = requests.get(f"{BASE_URL}/api/quran/preferences", headers=headers)
        
        assert response.status_code == 200
        
        prefs = response.json()
        assert "preferred_reciter" in prefs
        assert "show_translation" in prefs
        assert "show_arabic" in prefs
        
        print(f"✓ Quran preferences retrieved")
        print(f"  - Reciter: {prefs.get('preferred_reciter')}")
    
    def test_update_font_style(self):
        """Test POST /api/quran/preferences - update arabic_font_style"""
        headers = {"Authorization": f"Bearer {TestAuthentication.session_token}"}
        
        # Update to IndoPak font
        response = requests.post(f"{BASE_URL}/api/quran/preferences",
            headers=headers,
            json={"arabic_font_style": "indopak"}
        )
        
        assert response.status_code == 200
        
        prefs = response.json()
        assert prefs.get("arabic_font_style") == "indopak"
        
        print(f"✓ Updated Arabic font style to IndoPak")
        
        # Reset to uthmani
        requests.post(f"{BASE_URL}/api/quran/preferences",
            headers=headers,
            json={"arabic_font_style": "uthmani"}
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
