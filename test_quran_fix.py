#!/usr/bin/env python3
"""
Focused test script to verify the Quran preferences ObjectId serialization fix
Uses direct curl calls to avoid cookie handling issues
"""
import subprocess
import json
import time
import tempfile
import os

def run_curl_command(cmd):
    """Run curl command and return result"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15)
        return result.returncode, result.stdout, result.stderr
    except Exception as e:
        return 1, "", str(e)

def test_quran_preferences_fix():
    """Test the specific ObjectId serialization fix for Quran preferences"""
    print("🔧 Testing Quran Preferences ObjectId Serialization Fix")
    print("=" * 60)
    
    base_url = "http://localhost:8001/api"
    
    # Create a temporary cookie file
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as cookie_file:
        cookie_path = cookie_file.name
    
    try:
        # Step 1: Register a user
        timestamp = int(time.time())
        register_data = {
            "name": f"Test User {timestamp}",
            "email": f"test.{timestamp}@example.com", 
            "password": "testpass123"
        }
        
        print("1. Registering test user...")
        
        register_cmd = f'''curl -X POST "{base_url}/auth/register" \\
            -H "Content-Type: application/json" \\
            -d '{json.dumps(register_data)}' \\
            -c {cookie_path} -s'''
        
        exit_code, stdout, stderr = run_curl_command(register_cmd)
        
        if exit_code != 0:
            print(f"❌ Registration failed: {stderr}")
            return False
        
        try:
            register_response = json.loads(stdout)
            user_id = register_response['user']['user_id']
            session_token = register_response['session_token']
            print(f"✅ User registered successfully: {user_id}")
        except (json.JSONDecodeError, KeyError) as e:
            print(f"❌ Registration response parsing failed: {e}")
            print(f"Response: {stdout}")
            return False
        
        # Step 2: Test GET Quran preferences (this was causing 520 error)
        print("\\n2. Testing GET /api/quran/preferences (was causing 520 error)...")
        
        get_prefs_cmd = f'''curl -X GET "{base_url}/quran/preferences" \\
            -H "Content-Type: application/json" \\
            -b {cookie_path} -s -w "\\n%{{http_code}}"'''
        
        exit_code, stdout, stderr = run_curl_command(get_prefs_cmd)
        
        if exit_code != 0:
            print(f"❌ GET preferences failed: {stderr}")
            return False
        
        # Split response and status code
        lines = stdout.strip().split('\\n')
        status_code = lines[-1]
        response_body = '\\n'.join(lines[:-1]) if len(lines) > 1 else "" if len(lines) > 1 else ""
        
        if status_code == "520":
            print("❌ CRITICAL: 520 error still occurring - ObjectId serialization NOT FIXED")
            return False
        elif status_code == "200":
            try:
                prefs_data = json.loads(response_body)
                print("✅ GET preferences successful - ObjectId fix working!")
                print(f"   User ID: {prefs_data.get('user_id')}")
                print(f"   Preferred reciter: {prefs_data.get('preferred_reciter')}")
                print(f"   Reading mode: {prefs_data.get('reading_mode')}")
            except json.JSONDecodeError as e:
                print(f"❌ GET preferences response parsing failed: {e}")
                return False
        else:
            print(f"❌ GET preferences failed with status {status_code}")
            print(f"   Response: {response_body}")
            return False
        
        # Step 3: Test POST (update) Quran preferences
        print("\\n3. Testing POST /api/quran/preferences (update preferences)...")
        update_data = {
            "preferred_reciter": "ar.abdulbasitmurattal",
            "show_translation": False,
            "reading_mode": "page",
            "ayahs_per_view": 5
        }
        
        update_cmd = f'''curl -X POST "{base_url}/quran/preferences" \\
            -H "Content-Type: application/json" \\
            -d '{json.dumps(update_data)}' \\
            -b {cookie_path} -s -w "\\n%{{http_code}}"'''
        
        exit_code, stdout, stderr = run_curl_command(update_cmd)
        
        if exit_code != 0:
            print(f"❌ POST preferences failed: {stderr}")
            return False
        
        lines = stdout.strip().split('\\n')
        status_code = lines[-1]
        response_body = '\\n'.join(lines[:-1]) if len(lines) > 1 else ""
        
        if status_code == "520":
            print("❌ CRITICAL: 520 error on UPDATE - ObjectId serialization issue in update operation")
            return False
        elif status_code == "200":
            try:
                updated_prefs = json.loads(response_body)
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
            except json.JSONDecodeError as e:
                print(f"❌ POST preferences response parsing failed: {e}")
                return False
        else:
            print(f"❌ POST preferences failed with status {status_code}")
            print(f"   Response: {response_body}")
            return False
        
        # Step 4: Test prayer settings (also was affected by ObjectId issue)
        print("\\n4. Testing Prayer Settings (also affected by ObjectId issue)...")
        
        prayer_settings_cmd = f'''curl -X GET "{base_url}/prayer-settings" \\
            -H "Content-Type: application/json" \\
            -b {cookie_path} -s -w "\\n%{{http_code}}"'''
        
        exit_code, stdout, stderr = run_curl_command(prayer_settings_cmd)
        
        if exit_code != 0:
            print(f"❌ Prayer settings request failed: {stderr}")
            return False
        
        lines = stdout.strip().split('\\n')
        status_code = lines[-1]
        response_body = '\\n'.join(lines[:-1]) if len(lines) > 1 else ""
        
        if status_code == "520":
            print("❌ Prayer settings still has 520 error - ObjectId issue not fully fixed")
            return False
        elif status_code == "200":
            try:
                settings_data = json.loads(response_body)
                print("✅ Prayer settings working - ObjectId fix working!")
                print(f"   Default city: {settings_data.get('default_city')}")
                print(f"   Fajr adjustment: {settings_data.get('fajr_adjustment')}")
            except json.JSONDecodeError as e:
                print(f"❌ Prayer settings response parsing failed: {e}")
                return False
        else:
            print(f"❌ Prayer settings failed with status {status_code}")
            print(f"   Response: {response_body}")
            return False
        
        # Step 5: Test other prayer endpoints for integrity
        print("\\n5. Testing prayer endpoints integrity...")
        endpoints_to_test = [
            ("/prayers/today", "Today's Prayers", True),
            ("/dhikr/today", "Dhikr Counter", True), 
            ("/prayer-times/city?city=Sarajevo&country=Bosnia and Herzegovina", "Prayer Times", False)
        ]
        
        all_good = True
        for endpoint, name, needs_auth in endpoints_to_test:
            if needs_auth:
                test_cmd = f'''curl -X GET "{base_url}{endpoint}" -H "Content-Type: application/json" -b {cookie_path} -s -w "\\n%{{http_code}}"'''
            else:
                test_cmd = f'''curl -X GET "{base_url}{endpoint}" -H "Content-Type: application/json" -s -w "\\n%{{http_code}}"'''
            
            exit_code, stdout, stderr = run_curl_command(test_cmd)
            
            if exit_code != 0:
                print(f"❌ {name} request failed: {stderr}")
                all_good = False
                continue
            
            lines = stdout.strip().split('\\n')
            status_code = lines[-1]
            
            if status_code == "200":
                print(f"✅ {name} working correctly")
            else:
                print(f"❌ {name} failed: {status_code}")
                all_good = False
        
        if all_good:
            print("\\n🎉 ALL TESTS PASSED - ObjectId serialization fix is working correctly!")
            print("\\n📋 SUMMARY:")
            print("   ✅ Quran preferences GET works (no 520 error)")
            print("   ✅ Quran preferences POST/update works")
            print("   ✅ Prayer settings works (no 520 error)")
            print("   ✅ All other prayer endpoints working")
            print("\\n   The main agent's ObjectId serialization fix has been successfully verified!")
            return True
        else:
            print("\\n❌ Some tests failed - see details above")
            return False
    
    finally:
        # Clean up cookie file
        if os.path.exists(cookie_path):
            os.unlink(cookie_path)

if __name__ == "__main__":
    success = test_quran_preferences_fix()
    exit(0 if success else 1)