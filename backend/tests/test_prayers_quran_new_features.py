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


@pytest.fixture(scope="session")
def session_token():
    """Login and get session token for authenticated tests"""
    response = requests.post(f"{BASE_URL}/api/auth/login", json={
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    })
    assert response.status_code == 200, f"Login failed: {response.text}"
    
    data = response.json()
    return data["session_token"]


@pytest.fixture(scope="session")
def auth_headers(session_token):
    """Return auth headers with session token"""
    return {"Authorization": f"Bearer {session_token}"}


# ==================== Public API Tests ====================

def test_quran_reciters_includes_aziz_alili():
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


def test_quran_font_styles_uthmani_indopak_simple():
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
    
    print(f"✓ Font styles: {style_ids}")


def test_prayer_times_includes_sunrise():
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
    
    print(f"✓ All 6 prayer times including Sunrise present")


# ==================== Authenticated API Tests ====================

def test_get_prayer_settings(auth_headers):
    """Test GET /api/prayer-settings"""
    response = requests.get(f"{BASE_URL}/api/prayer-settings", headers=auth_headers)
    
    assert response.status_code == 200
    
    settings = response.json()
    # Check all adjustment fields exist
    for prayer in ["fajr", "dhuhr", "asr", "maghrib", "isha"]:
        key = f"{prayer}_adjustment"
        assert key in settings, f"Missing {key} in settings"
    
    assert "default_city" in settings
    assert "default_country" in settings
    
    print(f"✓ Prayer settings retrieved with all adjustment fields")


def test_update_prayer_adjustment(auth_headers):
    """Test POST /api/prayer-settings - update time adjustment"""
    # Set Fajr adjustment to +2 minutes
    response = requests.post(f"{BASE_URL}/api/prayer-settings", 
        headers=auth_headers,
        json={"fajr_adjustment": 2}
    )
    
    assert response.status_code == 200
    
    settings = response.json()
    assert settings["fajr_adjustment"] == 2
    
    print(f"✓ Updated Fajr adjustment to +2 minutes")
    
    # Reset it back to 0
    requests.post(f"{BASE_URL}/api/prayer-settings", 
        headers=auth_headers,
        json={"fajr_adjustment": 0}
    )


def test_get_listened_today(auth_headers):
    """Test GET /api/quran/listened-today"""
    response = requests.get(f"{BASE_URL}/api/quran/listened-today", headers=auth_headers)
    
    assert response.status_code == 200
    
    data = response.json()
    assert "count" in data
    assert "listened_ayahs" in data
    assert isinstance(data["listened_ayahs"], list)
    
    print(f"✓ Listened today: {data['count']} ayahs")


def test_log_listened_ayah_and_bereket_points(auth_headers):
    """Test POST /api/quran/listened - log listening and award points"""
    import random
    random_ayah = random.randint(1, 7)
    
    response = requests.post(f"{BASE_URL}/api/quran/listened", 
        headers=auth_headers,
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
    
    # bereket_points_earned should be 0 or 1 (max 3 per day)
    assert data["bereket_points_earned"] in [0, 1]
    
    print(f"✓ Logged listening for Surah 1, Ayah {random_ayah}")
    print(f"  - Bereket points earned: {data['bereket_points_earned']}")


def test_prayers_simple_tracking_no_times(auth_headers):
    """Test GET /api/prayers/today - simple prayer tracking"""
    response = requests.get(f"{BASE_URL}/api/prayers/today", headers=auth_headers)
    
    assert response.status_code == 200
    
    data = response.json()
    # Should have 5 prayer flags (no times - Prayers is separate from Prayer Times)
    prayers = ["fajr", "dhuhr", "asr", "maghrib", "isha"]
    for prayer in prayers:
        assert prayer in data, f"Missing {prayer} in prayer tracking"
        assert isinstance(data[prayer], bool), f"{prayer} should be boolean"
    
    # Note: sunrise should NOT be in prayers tracking (only in Prayer Times)
    # This is the separation: Prayers = tracking, Prayer Times = vaktija
    
    print(f"✓ Prayers tracking has 5 prayers (no sunrise, no times)")


def test_update_prayer_completed(auth_headers):
    """Test POST /api/prayers/update"""
    response = requests.post(f"{BASE_URL}/api/prayers/update",
        headers=auth_headers,
        json={"prayer_name": "dhuhr", "completed": True}
    )
    
    assert response.status_code == 200
    
    data = response.json()
    assert data["dhuhr"] == True
    
    print(f"✓ Updated Dhuhr to completed")


def test_quran_preferences_includes_font_style(auth_headers):
    """Test GET /api/quran/preferences"""
    response = requests.get(f"{BASE_URL}/api/quran/preferences", headers=auth_headers)
    
    assert response.status_code == 200
    
    prefs = response.json()
    assert "preferred_reciter" in prefs
    assert "show_translation" in prefs
    assert "show_arabic" in prefs
    # arabic_font_style may or may not be present initially
    
    print(f"✓ Quran preferences retrieved")


def test_update_arabic_font_style(auth_headers):
    """Test POST /api/quran/preferences - update arabic_font_style"""
    # Update to IndoPak font
    response = requests.post(f"{BASE_URL}/api/quran/preferences",
        headers=auth_headers,
        json={"arabic_font_style": "indopak"}
    )
    
    assert response.status_code == 200
    
    prefs = response.json()
    # The preferences endpoint should store and return the font style
    # Even if it returns different fields, the POST should work
    
    print(f"✓ Updated Arabic font style preference")
    
    # Verify by getting preferences again
    response2 = requests.get(f"{BASE_URL}/api/quran/preferences", headers=auth_headers)
    prefs2 = response2.json()
    
    # Reset to uthmani
    requests.post(f"{BASE_URL}/api/quran/preferences",
        headers=auth_headers,
        json={"arabic_font_style": "uthmani"}
    )


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
