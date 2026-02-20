#!/usr/bin/env python3
"""
Focused test script to verify the Quran preferences ObjectId serialization fix
"""
import requests
import json
import time

def test_quran_preferences_fix():
    """Test the specific ObjectId serialization fix for Quran preferences"""
    print("🔧 Testing Quran Preferences ObjectId Serialization Fix")
    print("=" * 60)
    
    base_url = "http://localhost:8001/api"
    
    # Step 1: Register a user
    timestamp = int(time.time())
    register_data = {
        "name": f"Test User {timestamp}",
        "email": f"test.{timestamp}@example.com", 
        "password": "testpass123"
    }
    
    print("1. Registering test user...")
    session = requests.Session()
    
    try:
        register_response = session.post(f"{base_url}/auth/register", json=register_data, timeout=10)
        if register_response.status_code != 200:
            print(f"❌ Registration failed: {register_response.status_code}")
            return False
        
        data = register_response.json()
        session_token = data['session_token']
        user_id = data['user']['user_id']
        print(f"✅ User registered successfully: {user_id}")
        
        # Manually set the cookie for localhost testing
        session.cookies.set('session_token', session_token, domain='localhost', path='/')
        
    except Exception as e:
        print(f"❌ Registration error: {e}")
        return False
    
    # Step 2: Test GET Quran preferences (this was causing 520 error)
    print("\n2. Testing GET /api/quran/preferences (was causing 520 error)...")
    try:
        prefs_response = session.get(f"{base_url}/quran/preferences", timeout=10)
        
        if prefs_response.status_code == 520:
            print("❌ CRITICAL: 520 error still occurring - ObjectId serialization NOT FIXED")
            return False
        elif prefs_response.status_code == 200:
            prefs_data = prefs_response.json()
            print(f"✅ GET preferences successful - ObjectId fix working!")
            print(f"   User ID: {prefs_data.get('user_id')}")
            print(f"   Preferred reciter: {prefs_data.get('preferred_reciter')}")
            print(f"   Reading mode: {prefs_data.get('reading_mode')}")
        else:
            print(f"❌ GET preferences failed with status {prefs_response.status_code}")
            print(f"   Response: {prefs_response.text}")
            return False
            
    except Exception as e:
        print(f"❌ GET preferences error: {e}")
        return False
    
    # Step 3: Test POST (update) Quran preferences
    print("\n3. Testing POST /api/quran/preferences (update preferences)...")
    update_data = {
        "preferred_reciter": "ar.abdulbasitmurattal",
        "show_translation": False,
        "reading_mode": "page",
        "ayahs_per_view": 5
    }
    
    try:
        update_response = session.post(f"{base_url}/quran/preferences", json=update_data, timeout=10)
        
        if update_response.status_code == 520:
            print("❌ CRITICAL: 520 error on UPDATE - ObjectId serialization issue in update operation")
            return False
        elif update_response.status_code == 200:
            updated_prefs = update_response.json()
            print("✅ POST preferences successful - Update working!")
            print(f"   Updated reciter: {updated_prefs.get('preferred_reciter')}")
            print(f"   Updated mode: {updated_prefs.get('reading_mode')}")
            print(f"   Updated ayahs per view: {updated_prefs.get('ayahs_per_view')}")
            
            # Verify the updates took effect
            if (updated_prefs.get('preferred_reciter') == "ar.abdulbasitmurattal" and
                updated_prefs.get('reading_mode') == "page" and 
                updated_prefs.get('ayahs_per_view') == 5):
                print("✅ Preferences updated correctly")
            else:
                print("❌ Preferences not updated correctly")
                return False
        else:
            print(f"❌ POST preferences failed with status {update_response.status_code}")
            print(f"   Response: {update_response.text}")
            return False
            
    except Exception as e:
        print(f"❌ POST preferences error: {e}")
        return False
    
    # Step 4: Test prayer settings (also was affected by ObjectId issue)
    print("\n4. Testing Prayer Settings (also affected by ObjectId issue)...")
    try:
        prayer_settings_response = session.get(f"{base_url}/prayer-settings", timeout=10)
        
        if prayer_settings_response.status_code == 520:
            print("❌ Prayer settings still has 520 error - ObjectId issue not fully fixed")
            return False
        elif prayer_settings_response.status_code == 200:
            settings_data = prayer_settings_response.json()
            print("✅ Prayer settings working - ObjectId fix working!")
            print(f"   Default city: {settings_data.get('default_city')}")
            print(f"   Fajr adjustment: {settings_data.get('fajr_adjustment')}")
        else:
            print(f"❌ Prayer settings failed with status {prayer_settings_response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Prayer settings error: {e}")
        return False
    
    # Step 5: Test other prayer endpoints for integrity
    print("\n5. Testing prayer endpoints integrity...")
    endpoints_to_test = [
        ("/prayers/today", "Today's Prayers"),
        ("/dhikr/today", "Dhikr Counter"),
        ("/prayer-times/city?city=Sarajevo&country=Bosnia and Herzegovina", "Prayer Times")
    ]
    
    all_good = True
    for endpoint, name in endpoints_to_test:
        try:
            resp = session.get(f"{base_url}{endpoint}", timeout=10)
            if resp.status_code == 200:
                print(f"✅ {name} working correctly")
            else:
                print(f"❌ {name} failed: {resp.status_code}")
                all_good = False
        except Exception as e:
            print(f"❌ {name} error: {e}")
            all_good = False
    
    if all_good:
        print("\n🎉 ALL TESTS PASSED - ObjectId serialization fix is working correctly!")
        return True
    else:
        print("\n❌ Some tests failed - see details above")
        return False

if __name__ == "__main__":
    success = test_quran_preferences_fix()
    exit(0 if success else 1)