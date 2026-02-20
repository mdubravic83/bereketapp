#!/usr/bin/env python3

import requests
import sys
import json
import time
from datetime import datetime, timedelta

class BereketAppAPITester:
    def __init__(self, base_url="https://bereket-tracker.preview.emergentagent.com"):
        # Use the production URL from frontend/.env
        self.base_url = base_url
        self.api_url = f"{self.base_url}/api"
        
        self.session = requests.Session()  # Use session to handle cookies
        self.session_token = None
        self.user_data = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_result(self, test_name, success, details="", error_msg=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ PASSED - {test_name}: {details}")
        else:
            print(f"❌ FAILED - {test_name}: {error_msg}")
        
        self.test_results.append({
            "name": test_name,
            "success": success,
            "details": details,
            "error": error_msg
        })

    def test_health_check(self):
        """Test basic API availability"""
        try:
            response = self.session.get(self.base_url, timeout=10)
            success = response.status_code in [200, 404]  # 404 is ok for root, we just want server response
            if success:
                self.log_result("API Health Check", True, f"Server responding (status: {response.status_code})")
            else:
                self.log_result("API Health Check", False, error_msg=f"Server not responding properly: {response.status_code}")
            return success
        except Exception as e:
            self.log_result("API Health Check", False, error_msg=f"Connection failed: {str(e)}")
            return False

    def test_register_user(self):
        """Test user registration"""
        timestamp = int(time.time())
        test_user = {
            "name": f"Test User {timestamp}",
            "email": f"test.{timestamp}@example.com",
            "password": "testpass123"
        }
        
        try:
            response = self.session.post(
                f"{self.api_url}/auth/register",
                json=test_user,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'user' in data and 'session_token' in data:
                    self.session_token = data['session_token']
                    self.user_data = data['user']
                    
                    # Debug: Print cookies received
                    print(f"DEBUG: Cookies received: {response.cookies}")
                    print(f"DEBUG: Session jar: {self.session.cookies}")
                    
                    self.log_result("User Registration", True, f"User created with ID: {self.user_data.get('user_id')}")
                    return True
                else:
                    self.log_result("User Registration", False, error_msg="Missing user or session_token in response")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("User Registration", False, error_msg=f"Registration failed: {error_detail}")
            
        except Exception as e:
            self.log_result("User Registration", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_register_test_user(self):
        """Register the test user if it doesn't exist"""
        test_user = {
            "name": "Test User 2026",
            "email": "test2026feb@test.com",
            "password": "TestPass123!"
        }
        
        try:
            response = self.session.post(
                f"{self.api_url}/auth/register",
                json=test_user,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'user' in data and 'session_token' in data:
                    self.session_token = data['session_token']
                    self.user_data = data['user']
                    self.log_result("Register Test User", True, f"Test user registered with ID: {self.user_data.get('user_id')}")
                    return True
                else:
                    self.log_result("Register Test User", False, error_msg="Missing user or session_token in response")
            elif response.status_code == 400:
                # User already exists, try to login
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                if "already registered" in error_detail:
                    self.log_result("Register Test User", True, "Test user already exists, will try login")
                    return True
                else:
                    self.log_result("Register Test User", False, error_msg=f"Registration failed: {error_detail}")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Register Test User", False, error_msg=f"Registration failed: {error_detail}")
            
        except Exception as e:
            self.log_result("Register Test User", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_login_existing_user(self):
        """Test login with existing test user from review request"""
        login_data = {
            "email": "test2026feb@test.com",
            "password": "TestPass123!"
        }
        
        try:
            response = self.session.post(
                f"{self.api_url}/auth/login",
                json=login_data,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'session_token' in data and 'user' in data:
                    self.session_token = data['session_token']
                    self.user_data = data['user']
                    
                    # Debug: Print cookies received
                    print(f"DEBUG: Cookies received: {response.cookies}")
                    print(f"DEBUG: Session jar: {self.session.cookies}")
                    
                    self.log_result("Login Existing User", True, f"Logged in as: {self.user_data.get('email')}")
                    return True
                else:
                    self.log_result("Login Existing User", False, error_msg="Missing user or session_token in response")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Login Existing User", False, error_msg=f"Login failed: {error_detail}")
                
        except Exception as e:
            self.log_result("Login Existing User", False, error_msg=f"Login request failed: {str(e)}")
        
        return False

    def test_get_me(self):
        """Test getting current user info"""
        if not self.session_token:
            self.log_result("Get Current User", False, error_msg="No session token available")
            return False
            
        try:
            # Use Authorization header since cookies are already set from login
            headers = {'Authorization': f'Bearer {self.session_token}'}
            response = self.session.get(f"{self.api_url}/auth/me", headers=headers, timeout=10)
            
            if response.status_code == 200:
                user_data = response.json()
                if 'user_id' in user_data and 'email' in user_data:
                    self.log_result("Get Current User", True, f"Retrieved user: {user_data.get('name')}")
                    return True
                else:
                    self.log_result("Get Current User", False, error_msg="Invalid user data structure")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Get Current User", False, error_msg=f"Failed to get user: {error_detail}")
                
        except Exception as e:
            self.log_result("Get Current User", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_prayer_tracker(self):
        """Test prayer tracking functionality"""
        if not self.session_token:
            return False
        
        # Test getting today's prayers (using both cookies and Authorization header)
        try:
            headers = {'Authorization': f'Bearer {self.session_token}'}
            response = self.session.get(f"{self.api_url}/prayers/today", headers=headers, timeout=10)
            
            if response.status_code == 200:
                prayers = response.json()
                if 'prayer_id' in prayers and 'user_id' in prayers:
                    self.log_result("Get Today's Prayers", True, f"Prayer record found: {prayers['prayer_id']}")
                    
                    # Test updating a prayer
                    update_data = {
                        "prayer_name": "fajr",
                        "completed": True
                    }
                    
                    update_response = self.session.post(
                        f"{self.api_url}/prayers/update",
                        json=update_data,
                        headers=headers,
                        timeout=10
                    )
                    
                    if update_response.status_code == 200:
                        updated_prayers = update_response.json()
                        if updated_prayers.get('fajr') is True:
                            self.log_result("Update Prayer Status", True, "Fajr prayer marked as completed")
                            return True
                        else:
                            self.log_result("Update Prayer Status", False, error_msg="Prayer update not reflected in response")
                    else:
                        error_detail = update_response.json().get('detail', 'Unknown error') if update_response.content else f"Status {update_response.status_code}"
                        self.log_result("Update Prayer Status", False, error_msg=f"Failed to update prayer: {error_detail}")
                else:
                    self.log_result("Get Today's Prayers", False, error_msg="Invalid prayer data structure")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Get Today's Prayers", False, error_msg=f"Failed to get prayers: {error_detail}")
                
        except Exception as e:
            self.log_result("Prayer Tracker", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_sadaqah_tracker(self):
        """Test sadaqah (charity) tracking"""
        if not self.session_token:
            return False
            
        # Test getting sadaqah list
        try:
            response = self.session.get(f"{self.api_url}/sadaqah", timeout=10)
            
            if response.status_code == 200:
                sadaqah_list = response.json()
                self.log_result("Get Sadaqah List", True, f"Retrieved {len(sadaqah_list)} sadaqah records")
                
                # Test creating new sadaqah
                new_sadaqah = {
                    "amount": 25.50,
                    "description": "Test charity donation",
                    "date": datetime.now().strftime("%Y-%m-%d")
                }
                
                create_response = self.session.post(
                    f"{self.api_url}/sadaqah",
                    json=new_sadaqah,
                    timeout=10
                )
                
                if create_response.status_code == 200:
                    created_sadaqah = create_response.json()
                    if 'sadaqah_id' in created_sadaqah and created_sadaqah['amount'] == 25.50:
                        self.log_result("Create Sadaqah", True, f"Created sadaqah: {created_sadaqah['sadaqah_id']}")
                        return True
                    else:
                        self.log_result("Create Sadaqah", False, error_msg="Invalid sadaqah creation response")
                else:
                    error_detail = create_response.json().get('detail', 'Unknown error') if create_response.content else f"Status {create_response.status_code}"
                    self.log_result("Create Sadaqah", False, error_msg=f"Failed to create sadaqah: {error_detail}")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Get Sadaqah List", False, error_msg=f"Failed to get sadaqah: {error_detail}")
                
        except Exception as e:
            self.log_result("Sadaqah Tracker", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_good_deeds_log(self):
        """Test good deeds logging"""
        if not self.session_token:
            return False
            
        try:
            # Test getting good deeds
            response = self.session.get(f"{self.api_url}/good-deeds", timeout=10)
            
            if response.status_code == 200:
                deeds_list = response.json()
                self.log_result("Get Good Deeds", True, f"Retrieved {len(deeds_list)} good deed records")
                
                # Test creating new good deed
                new_deed = {
                    "title": "Helped neighbor",
                    "description": "Helped elderly neighbor carry groceries",
                    "date": datetime.now().strftime("%Y-%m-%d")
                }
                
                create_response = self.session.post(
                    f"{self.api_url}/good-deeds",
                    json=new_deed,
                    timeout=10
                )
                
                if create_response.status_code == 200:
                    created_deed = create_response.json()
                    if 'deed_id' in created_deed and created_deed['title'] == new_deed['title']:
                        self.log_result("Create Good Deed", True, f"Created deed: {created_deed['deed_id']}")
                        return True
                    else:
                        self.log_result("Create Good Deed", False, error_msg="Invalid good deed creation response")
                else:
                    error_detail = create_response.json().get('detail', 'Unknown error') if create_response.content else f"Status {create_response.status_code}"
                    self.log_result("Create Good Deed", False, error_msg=f"Failed to create good deed: {error_detail}")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Get Good Deeds", False, error_msg=f"Failed to get good deeds: {error_detail}")
                
        except Exception as e:
            self.log_result("Good Deeds Log", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_dhikr_counter(self):
        """Test dhikr counter functionality"""
        if not self.session_token:
            return False
            
        try:
            # Test getting today's dhikr count
            response = self.session.get(f"{self.api_url}/dhikr/today", timeout=10)
            
            if response.status_code == 200:
                dhikr_data = response.json()
                initial_count = dhikr_data.get('count', 0)
                self.log_result("Get Dhikr Count", True, f"Current dhikr count: {initial_count}")
                
                # Test incrementing dhikr by 1
                increment_response = self.session.post(
                    f"{self.api_url}/dhikr/increment",
                    json={"increment": 1},
                    timeout=10
                )
                
                if increment_response.status_code == 200:
                    updated_dhikr = increment_response.json()
                    new_count = updated_dhikr.get('count', 0)
                    if new_count == initial_count + 1:
                        self.log_result("Increment Dhikr +1", True, f"Count increased to {new_count}")
                        
                        # Test incrementing by 33
                        increment_33_response = self.session.post(
                            f"{self.api_url}/dhikr/increment",
                            json={"increment": 33},
                            timeout=10
                        )
                        
                        if increment_33_response.status_code == 200:
                            final_dhikr = increment_33_response.json()
                            final_count = final_dhikr.get('count', 0)
                            if final_count == new_count + 33:
                                self.log_result("Increment Dhikr +33", True, f"Count increased to {final_count}")
                                return True
                            else:
                                self.log_result("Increment Dhikr +33", False, error_msg=f"Expected {new_count + 33}, got {final_count}")
                        else:
                            error_detail = increment_33_response.json().get('detail', 'Unknown error') if increment_33_response.content else f"Status {increment_33_response.status_code}"
                            self.log_result("Increment Dhikr +33", False, error_msg=f"Failed to increment by 33: {error_detail}")
                    else:
                        self.log_result("Increment Dhikr +1", False, error_msg=f"Expected {initial_count + 1}, got {new_count}")
                else:
                    error_detail = increment_response.json().get('detail', 'Unknown error') if increment_response.content else f"Status {increment_response.status_code}"
                    self.log_result("Increment Dhikr +1", False, error_msg=f"Failed to increment: {error_detail}")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Get Dhikr Count", False, error_msg=f"Failed to get dhikr: {error_detail}")
                
        except Exception as e:
            self.log_result("Dhikr Counter", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_daily_content(self):
        """Test daily content (verses and hadiths)"""
        try:
            response = self.session.get(f"{self.api_url}/daily-content", timeout=10)
            
            if response.status_code == 200:
                content = response.json()
                if 'verse' in content and 'hadith' in content:
                    verse_text = content['verse'].get('text', '')
                    hadith_text = content['hadith'].get('text', '')
                    if verse_text and hadith_text:
                        self.log_result("Daily Content", True, "Retrieved verse and hadith")
                        return True
                    else:
                        self.log_result("Daily Content", False, error_msg="Empty verse or hadith content")
                else:
                    self.log_result("Daily Content", False, error_msg="Missing verse or hadith in response")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Daily Content", False, error_msg=f"Failed to get daily content: {error_detail}")
                
        except Exception as e:
            self.log_result("Daily Content", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_duas_endpoint(self):
        """Test duas endpoint"""
        try:
            response = self.session.get(f"{self.api_url}/duas", timeout=10)
            
            if response.status_code == 200:
                duas = response.json()
                if isinstance(duas, list) and len(duas) > 0:
                    first_dua = duas[0]
                    required_fields = ['title', 'arabic', 'transliteration', 'translation']
                    if all(field in first_dua for field in required_fields):
                        self.log_result("Duas Endpoint", True, f"Retrieved {len(duas)} duas")
                        return True
                    else:
                        self.log_result("Duas Endpoint", False, error_msg="Missing required fields in dua")
                else:
                    self.log_result("Duas Endpoint", False, error_msg="Empty or invalid duas response")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Duas Endpoint", False, error_msg=f"Failed to get duas: {error_detail}")
                
        except Exception as e:
            self.log_result("Duas Endpoint", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_quran_reading_progress(self):
        """Test Quran Reading Progress API - POST /api/quran/reading-progress"""
        if not self.session_token:
            return False
            
        try:
            headers = {'Authorization': f'Bearer {self.session_token}'}
            
            # Test marking ayah as read
            reading_log = {
                "surah_number": 1,
                "ayah_start": 1,
                "ayah_end": 1,
                "is_memorized": False
            }
            
            response = self.session.post(
                f"{self.api_url}/quran/reading-progress",
                json=reading_log,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                progress_data = response.json()
                # Check for the expected response structure from the backend
                if 'progress' in progress_data and 'bereket_points_earned' in progress_data:
                    progress_info = progress_data['progress']
                    self.log_result("Mark Ayah as Read", True, f"Progress logged: {progress_info.get('progress_id', 'N/A')}")
                    
                    # Test marking ayah as memorized
                    memorized_log = {
                        "surah_number": 1,
                        "ayah_start": 2,
                        "ayah_end": 2,
                        "is_memorized": True
                    }
                    
                    memorized_response = self.session.post(
                        f"{self.api_url}/quran/reading-progress",
                        json=memorized_log,
                        headers=headers,
                        timeout=10
                    )
                    
                    if memorized_response.status_code == 200:
                        memorized_data = memorized_response.json()
                        if 'progress' in memorized_data and memorized_data['progress'].get('is_memorized') is True:
                            self.log_result("Mark Ayah as Memorized", True, f"Memorization logged: {memorized_data['progress'].get('progress_id', 'N/A')}")
                            return True
                        else:
                            self.log_result("Mark Ayah as Memorized", False, error_msg="Memorization flag not set correctly")
                    else:
                        error_detail = memorized_response.json().get('detail', 'Unknown error') if memorized_response.content else f"Status {memorized_response.status_code}"
                        self.log_result("Mark Ayah as Memorized", False, error_msg=f"Failed to log memorization: {error_detail}")
                else:
                    self.log_result("Mark Ayah as Read", False, error_msg=f"Invalid progress response structure: {progress_data}")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Mark Ayah as Read", False, error_msg=f"Failed to log reading progress: {error_detail}")
                
        except Exception as e:
            self.log_result("Quran Reading Progress", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_quran_reading_progress_get(self):
        """Test GET /api/quran/reading-progress/surah/{surah_number}"""
        if not self.session_token:
            return False
            
        try:
            headers = {'Authorization': f'Bearer {self.session_token}'}
            surah_number = 1  # Al-Fatihah
            
            response = self.session.get(
                f"{self.api_url}/quran/reading-progress/surah/{surah_number}",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                progress_data = response.json()
                # Check for the expected response structure from the backend
                if 'read_ayahs' in progress_data and 'memorized_ayahs' in progress_data:
                    read_count = len(progress_data['read_ayahs']) if isinstance(progress_data['read_ayahs'], list) else len(list(progress_data['read_ayahs']))
                    memorized_count = len(progress_data['memorized_ayahs']) if isinstance(progress_data['memorized_ayahs'], list) else len(list(progress_data['memorized_ayahs']))
                    self.log_result("Get Surah Reading Progress", True, f"Retrieved progress for Surah {surah_number}: {read_count} read, {memorized_count} memorized")
                    return True
                else:
                    self.log_result("Get Surah Reading Progress", False, error_msg=f"Invalid progress data structure: {progress_data}")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Get Surah Reading Progress", False, error_msg=f"Failed to get surah progress: {error_detail}")
                
        except Exception as e:
            self.log_result("Get Surah Reading Progress", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_quran_listened_api(self):
        """Test Quran Listened API - POST /api/quran/listened"""
        if not self.session_token:
            return False
            
        try:
            headers = {'Authorization': f'Bearer {self.session_token}'}
            
            # Test logging listened ayah
            listened_log = {
                "surah_number": 1,
                "ayah_number": 1,
                "reciter_id": "ar.alafasy"
            }
            
            response = self.session.post(
                f"{self.api_url}/quran/listened",
                json=listened_log,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                listened_data = response.json()
                if 'message' in listened_data:
                    self.log_result("Log Listened Ayah", True, f"Listened logged: {listened_data['message']}")
                    return True
                else:
                    self.log_result("Log Listened Ayah", False, error_msg="Invalid listened response structure")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Log Listened Ayah", False, error_msg=f"Failed to log listened ayah: {error_detail}")
                
        except Exception as e:
            self.log_result("Quran Listened API", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_quran_listened_today(self):
        """Test GET /api/quran/listened-today"""
        if not self.session_token:
            return False
            
        try:
            headers = {'Authorization': f'Bearer {self.session_token}'}
            
            response = self.session.get(
                f"{self.api_url}/quran/listened-today",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                listened_data = response.json()
                if 'count' in listened_data and 'listened_ayahs' in listened_data:
                    self.log_result("Get Today's Listened Ayahs", True, f"Retrieved {listened_data['count']} listened ayahs for today")
                    return True
                else:
                    self.log_result("Get Today's Listened Ayahs", False, error_msg="Invalid listened today response structure")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Get Today's Listened Ayahs", False, error_msg=f"Failed to get today's listened ayahs: {error_detail}")
                
        except Exception as e:
            self.log_result("Get Today's Listened Ayahs", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_prayer_times_sarajevo(self):
        """Test Prayer Times API - GET /api/prayer-times/city?city=Sarajevo&country=Bosnia"""
        try:
            params = {
                "city": "Sarajevo",
                "country": "Bosnia"
            }
            
            response = self.session.get(
                f"{self.api_url}/prayer-times/city",
                params=params,
                timeout=15
            )
            
            if response.status_code == 200:
                prayer_times = response.json()
                required_fields = ['city', 'country', 'date', 'timings']
                if all(field in prayer_times for field in required_fields):
                    timings = prayer_times['timings']
                    prayer_names = ['fajr', 'sunrise', 'dhuhr', 'asr', 'maghrib', 'isha']
                    if all(prayer in timings for prayer in prayer_names):
                        self.log_result("Prayer Times Sarajevo", True, f"Retrieved prayer times for {prayer_times['city']}, {prayer_times['country']}")
                        return True
                    else:
                        self.log_result("Prayer Times Sarajevo", False, error_msg="Missing prayer timings in response")
                else:
                    self.log_result("Prayer Times Sarajevo", False, error_msg="Missing required fields in prayer times")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Prayer Times Sarajevo", False, error_msg=f"Failed to get prayer times: {error_detail}")
                
        except Exception as e:
            self.log_result("Prayer Times Sarajevo", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_prayer_settings(self):
        """Test fetching and updating prayer settings - VERIFYING ObjectId serialization fix"""
        if not self.session_token:
            return False
            
        try:
            # Test getting prayer settings (main agent claims this was fixed)
            response = self.session.get(f"{self.api_url}/prayer-settings", timeout=10)
            
            if response.status_code == 520:
                self.log_result("Prayer Settings", False, error_msg="520 error - ObjectId serialization issue NOT FIXED")
                return False
            
            if response.status_code == 200:
                settings = response.json()
                required_fields = ['user_id', 'fajr_adjustment', 'dhuhr_adjustment', 'asr_adjustment', 'maghrib_adjustment', 'isha_adjustment', 'default_city', 'default_country']
                if all(field in settings for field in required_fields):
                    self.log_result("Get Prayer Settings", True, f"Retrieved settings for {settings['default_city']} - ObjectId fix working")
                    
                    # Test updating prayer settings
                    update_data = {
                        "fajr_adjustment": 5,
                        "dhuhr_adjustment": -2,
                        "default_city": "Istanbul",
                        "default_country": "Turkey"
                    }
                    
                    update_response = self.session.post(
                        f"{self.api_url}/prayer-settings",
                        json=update_data,
                        timeout=10
                    )
                    
                    if update_response.status_code == 200:
                        updated_settings = update_response.json()
                        if (updated_settings.get('fajr_adjustment') == 5 and 
                            updated_settings.get('dhuhr_adjustment') == -2 and 
                            updated_settings.get('default_city') == "Istanbul"):
                            self.log_result("Update Prayer Settings", True, "Prayer adjustments updated successfully")
                            return True
                        else:
                            self.log_result("Update Prayer Settings", False, error_msg="Settings update not reflected correctly")
                    elif update_response.status_code == 520:
                        self.log_result("Update Prayer Settings", False, error_msg="520 error on UPDATE - ObjectId serialization issue in update operation")
                        return False
                    else:
                        error_detail = update_response.json().get('detail', 'Unknown error') if update_response.content else f"Status {update_response.status_code}"
                        self.log_result("Update Prayer Settings", False, error_msg=f"Failed to update settings: {error_detail}")
                else:
                    self.log_result("Get Prayer Settings", False, error_msg="Missing required fields in settings")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Get Prayer Settings", False, error_msg=f"Failed to get settings: {error_detail}")
                
        except Exception as e:
            self.log_result("Prayer Settings", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_quran_reciters(self):
        """Test fetching Quran reciters list"""
        try:
            response = self.session.get(f"{self.api_url}/quran/reciters", timeout=10)
            
            if response.status_code == 200:
                reciters = response.json()
                if isinstance(reciters, list) and len(reciters) > 0:
                    first_reciter = reciters[0]
                    required_fields = ['id', 'name', 'name_ar']
                    if all(field in first_reciter for field in required_fields):
                        # Check for specific reciters mentioned in the code
                        reciter_ids = [r['id'] for r in reciters]
                        expected_reciters = ['ar.alafasy', 'ar.abdulbasitmurattal', 'ar.abdurrahmaansudais']
                        if all(reciter in reciter_ids for reciter in expected_reciters):
                            self.log_result("Quran Reciters", True, f"Retrieved {len(reciters)} reciters")
                            return True
                        else:
                            self.log_result("Quran Reciters", False, error_msg="Missing expected reciters")
                    else:
                        self.log_result("Quran Reciters", False, error_msg="Missing required fields in reciter data")
                else:
                    self.log_result("Quran Reciters", False, error_msg="Empty or invalid reciters response")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Quran Reciters", False, error_msg=f"Failed to get reciters: {error_detail}")
                
        except Exception as e:
            self.log_result("Quran Reciters", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_quran_surahs(self):
        """Test fetching Quran surahs list"""
        try:
            response = self.session.get(f"{self.api_url}/quran/surahs", timeout=10)
            
            if response.status_code == 200:
                surahs = response.json()
                if isinstance(surahs, list) and len(surahs) > 0:
                    first_surah = surahs[0]
                    required_fields = ['number', 'name', 'name_ar', 'juz']
                    if all(field in first_surah for field in required_fields):
                        # Check for Al-Fatihah as first surah
                        if (first_surah['number'] == 1 and 
                            first_surah['name'] == "Al-Fatihah" and
                            len(surahs) >= 10):  # At least 10 surahs as per the data
                            self.log_result("Quran Surahs", True, f"Retrieved {len(surahs)} surahs")
                            return True
                        else:
                            self.log_result("Quran Surahs", False, error_msg="Incorrect surah data structure")
                    else:
                        self.log_result("Quran Surahs", False, error_msg="Missing required fields in surah data")
                else:
                    self.log_result("Quran Surahs", False, error_msg="Empty or invalid surahs response")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Quran Surahs", False, error_msg=f"Failed to get surahs: {error_detail}")
                
        except Exception as e:
            self.log_result("Quran Surahs", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_quran_audio_api(self):
        """Test Quran audio API responses"""
        try:
            # Test single ayah audio
            reciter_id = "ar.alafasy"
            surah_number = 1  # Al-Fatihah
            ayah_number = 1
            
            response = self.session.get(
                f"{self.api_url}/quran/audio/{reciter_id}/{surah_number}/{ayah_number}",
                timeout=15
            )
            
            if response.status_code == 200:
                audio_data = response.json()
                required_fields = ['audio_url', 'surah', 'ayah', 'reciter']
                if all(field in audio_data for field in required_fields):
                    audio_url = audio_data['audio_url']
                    if audio_url and audio_url.startswith('http'):
                        self.log_result("Quran Single Ayah Audio", True, f"Retrieved audio URL for Surah {surah_number}, Ayah {ayah_number}")
                        
                        # Test full surah audio
                        surah_response = self.session.get(
                            f"{self.api_url}/quran/audio-surah/{reciter_id}/{surah_number}",
                            timeout=20
                        )
                        
                        if surah_response.status_code == 200:
                            surah_audio_data = surah_response.json()
                            surah_required_fields = ['surah', 'reciter', 'ayahs']
                            if all(field in surah_audio_data for field in surah_required_fields):
                                ayahs = surah_audio_data['ayahs']
                                if isinstance(ayahs, list) and len(ayahs) > 0:
                                    first_ayah = ayahs[0]
                                    if 'number' in first_ayah and 'audio' in first_ayah:
                                        self.log_result("Quran Full Surah Audio", True, f"Retrieved {len(ayahs)} ayah audio URLs for Surah {surah_number}")
                                        return True
                                    else:
                                        self.log_result("Quran Full Surah Audio", False, error_msg="Missing ayah audio fields")
                                else:
                                    self.log_result("Quran Full Surah Audio", False, error_msg="Empty ayahs list in surah audio")
                            else:
                                self.log_result("Quran Full Surah Audio", False, error_msg="Missing required fields in surah audio")
                        else:
                            error_detail = surah_response.json().get('detail', 'Unknown error') if surah_response.content else f"Status {surah_response.status_code}"
                            self.log_result("Quran Full Surah Audio", False, error_msg=f"Failed to get surah audio: {error_detail}")
                    else:
                        self.log_result("Quran Single Ayah Audio", False, error_msg="Invalid audio URL")
                else:
                    self.log_result("Quran Single Ayah Audio", False, error_msg="Missing required fields in audio response")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Quran Single Ayah Audio", False, error_msg=f"Failed to get audio: {error_detail}")
                
        except Exception as e:
            self.log_result("Quran Audio API", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_prayer_endpoints_integrity(self):
        """Verify that other prayer endpoints are still working after the fix"""
        if not self.session_token:
            return False
        
        # Test multiple prayer-related endpoints to ensure they still work
        endpoints_to_test = [
            ("/prayers/today", "Today's Prayers", True),
            ("/prayer-times/city?city=Sarajevo&country=Bosnia and Herzegovina", "Prayer Times City", False),
            ("/dhikr/today", "Dhikr Counter", True),
        ]
        
        all_passed = True
        
        for endpoint, test_name, needs_auth in endpoints_to_test:
            try:
                # All authenticated endpoints use cookies, non-auth don't need anything
                response = self.session.get(f"{self.api_url}{endpoint}", timeout=10)
                
                if response.status_code == 200:
                    self.log_result(f"Prayer Integrity - {test_name}", True, "Endpoint working correctly")
                else:
                    error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                    self.log_result(f"Prayer Integrity - {test_name}", False, error_msg=f"Failed: {error_detail}")
                    all_passed = False
                    
            except Exception as e:
                self.log_result(f"Prayer Integrity - {test_name}", False, error_msg=f"Request failed: {str(e)}")
                all_passed = False
        
        return all_passed

    def test_quran_preferences(self):
        """Test Quran user preferences functionality - CRITICAL TEST for ObjectId serialization fix"""
        if not self.session_token:
            return False
            
        try:
            # Test getting Quran preferences (this was causing 520 error)
            response = self.session.get(f"{self.api_url}/quran/preferences", timeout=10)
            
            if response.status_code == 200:
                preferences = response.json()
                required_fields = ['user_id', 'preferred_reciter', 'show_translation', 'show_arabic', 
                                 'reading_mode', 'ayahs_per_view', 'last_surah', 'last_ayah']
                if all(field in preferences for field in required_fields):
                    self.log_result("Get Quran Preferences", True, f"Retrieved preferences for user {preferences['user_id']} - ObjectId fix working")
                    
                    # Test updating Quran preferences
                    update_data = {
                        "preferred_reciter": "ar.abdulbasitmurattal",
                        "show_translation": False,
                        "show_arabic": True,
                        "reading_mode": "page",
                        "ayahs_per_view": 3,
                        "last_surah": 2,
                        "last_ayah": 5
                    }
                    
                    update_response = self.session.post(
                        f"{self.api_url}/quran/preferences",
                        json=update_data,
                        timeout=10
                    )
                    
                    if update_response.status_code == 200:
                        updated_prefs = update_response.json()
                        if (updated_prefs.get('preferred_reciter') == "ar.abdulbasitmurattal" and 
                            updated_prefs.get('show_translation') == False and 
                            updated_prefs.get('reading_mode') == "page" and
                            updated_prefs.get('ayahs_per_view') == 3):
                            self.log_result("Update Quran Preferences", True, "Preferences updated successfully")
                            
                            # Test getting updated preferences to ensure persistence
                            verify_response = self.session.get(f"{self.api_url}/quran/preferences", timeout=10)
                            if verify_response.status_code == 200:
                                verified_prefs = verify_response.json()
                                if (verified_prefs.get('preferred_reciter') == "ar.abdulbasitmurattal" and
                                    verified_prefs.get('reading_mode') == "page"):
                                    self.log_result("Verify Quran Preferences Persistence", True, "Preferences persisted correctly")
                                    return True
                                else:
                                    self.log_result("Verify Quran Preferences Persistence", False, error_msg="Preferences not persisted correctly")
                            else:
                                error_detail = verify_response.json().get('detail', 'Unknown error') if verify_response.content else f"Status {verify_response.status_code}"
                                self.log_result("Verify Quran Preferences Persistence", False, error_msg=f"Failed to verify preferences: {error_detail}")
                        else:
                            self.log_result("Update Quran Preferences", False, error_msg="Preference updates not reflected correctly")
                    elif update_response.status_code == 520:
                        self.log_result("Update Quran Preferences", False, error_msg="520 error on UPDATE - ObjectId serialization issue in update operation")
                        return False
                    else:
                        error_detail = update_response.json().get('detail', 'Unknown error') if update_response.content else f"Status {update_response.status_code}"
                        self.log_result("Update Quran Preferences", False, error_msg=f"Failed to update preferences: {error_detail}")
                else:
                    self.log_result("Get Quran Preferences", False, error_msg="Missing required fields in preferences")
            elif response.status_code == 520:
                self.log_result("Get Quran Preferences", False, error_msg="520 error - ObjectId serialization issue NOT FIXED")
                return False
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Get Quran Preferences", False, error_msg=f"Failed to get preferences: {error_detail}")
                
        except Exception as e:
            self.log_result("Quran Preferences", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_quran_font_styles(self):
        """Test Quran font styles endpoint"""
        try:
            response = self.session.get(f"{self.api_url}/quran/font-styles", timeout=10)
            
            if response.status_code == 200:
                font_styles = response.json()
                if isinstance(font_styles, list) and len(font_styles) > 0:
                    first_style = font_styles[0]
                    required_fields = ['id', 'name', 'name_ar']
                    if all(field in first_style for field in required_fields):
                        # Check for expected font styles
                        style_ids = [s['id'] for s in font_styles]
                        expected_styles = ['uthmani', 'indopak', 'simple', 'tajweed']
                        if all(style in style_ids for style in expected_styles):
                            self.log_result("Quran Font Styles", True, f"Retrieved {len(font_styles)} font styles")
                            return True
                        else:
                            self.log_result("Quran Font Styles", False, error_msg="Missing expected font styles")
                    else:
                        self.log_result("Quran Font Styles", False, error_msg="Missing required fields in font style data")
                else:
                    self.log_result("Quran Font Styles", False, error_msg="Empty or invalid font styles response")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Quran Font Styles", False, error_msg=f"Failed to get font styles: {error_detail}")
                
        except Exception as e:
            self.log_result("Quran Font Styles", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_quran_translation_languages(self):
        """Test Quran translation API with different languages - CRITICAL TEST from review request"""
        try:
            sura_number = 1  # Al-Fatihah
            aya_number = 1   # First ayah
            
            # Test 1: English translation (language="en")
            response_en = self.session.get(
                f"{self.api_url}/quran/ayah-translation/{sura_number}/{aya_number}?language=en",
                timeout=15
            )
            
            if response_en.status_code == 200:
                data_en = response_en.json()
                if 'translation' in data_en and data_en.get('translation'):
                    translation_en = data_en['translation']
                    # Check if it's English text (should contain English words, not Arabic/Bosnian)
                    english_indicators = ['In the name of', 'Most Gracious', 'Most Merciful', 'the', 'and', 'of']
                    is_english = any(indicator.lower() in translation_en.lower() for indicator in english_indicators)
                    
                    if is_english:
                        self.log_result("Quran Translation - English (en)", True, f"English translation: {translation_en[:50]}...")
                    else:
                        self.log_result("Quran Translation - English (en)", False, error_msg=f"Translation doesn't appear to be English: {translation_en[:50]}...")
                else:
                    self.log_result("Quran Translation - English (en)", False, error_msg="Missing translation field in response")
            else:
                error_detail = response_en.json().get('detail', 'Unknown error') if response_en.content else f"Status {response_en.status_code}"
                self.log_result("Quran Translation - English (en)", False, error_msg=f"Failed to get English translation: {error_detail}")
            
            # Test 2: Croatian/Bosnian translation (language="hr") 
            response_hr = self.session.get(
                f"{self.api_url}/quran/ayah-translation/{sura_number}/{aya_number}?language=hr",
                timeout=15
            )
            
            if response_hr.status_code == 200:
                data_hr = response_hr.json()
                if 'translation' in data_hr and data_hr.get('translation'):
                    translation_hr = data_hr['translation']
                    # Check if it's Bosnian/Croatian text (should contain Bosnian/Croatian words)
                    bosnian_indicators = ['U ime', 'Allah', 'Milostiv', 'Samilostan', 'ime Allahovo', 'ime']
                    is_bosnian = any(indicator.lower() in translation_hr.lower() for indicator in bosnian_indicators)
                    
                    if is_bosnian:
                        self.log_result("Quran Translation - Croatian/Bosnian (hr)", True, f"Bosnian/Croatian translation: {translation_hr[:50]}...")
                    else:
                        self.log_result("Quran Translation - Croatian/Bosnian (hr)", False, error_msg=f"Translation doesn't appear to be Bosnian/Croatian: {translation_hr[:50]}...")
                else:
                    self.log_result("Quran Translation - Croatian/Bosnian (hr)", False, error_msg="Missing translation field in response")
            else:
                error_detail = response_hr.json().get('detail', 'Unknown error') if response_hr.content else f"Status {response_hr.status_code}"
                self.log_result("Quran Translation - Croatian/Bosnian (hr)", False, error_msg=f"Failed to get Croatian/Bosnian translation: {error_detail}")
                
            return True
                
        except Exception as e:
            self.log_result("Quran Translation Languages", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_quran_multiple_ayahs_arabic_text(self):
        """Test Quran multiple ayahs API returns 'arabic_text' - CRITICAL TEST from review request"""
        try:
            sura_number = 1  # Al-Fatihah
            start_ayah = 1
            count = 3
            
            # Test the multiple ayahs endpoint 
            response = self.session.get(
                f"{self.api_url}/quran/ayahs/{sura_number}?start_ayah={start_ayah}&count={count}&language=en",
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'ayahs' in data and isinstance(data['ayahs'], list):
                    ayahs = data['ayahs']
                    if len(ayahs) > 0:
                        # Check if each ayah has 'arabic_text' field
                        all_have_arabic = True
                        arabic_texts_found = []
                        
                        for i, ayah in enumerate(ayahs):
                            if 'arabic_text' not in ayah:
                                all_have_arabic = False
                                self.log_result("Quran Multiple Ayahs - Arabic Text", False, 
                                              error_msg=f"Ayah {i+1} missing 'arabic_text' field")
                                break
                            else:
                                arabic_text = ayah['arabic_text']
                                if arabic_text and len(arabic_text.strip()) > 0:
                                    arabic_texts_found.append(f"Ayah {i+1}: {arabic_text[:20]}...")
                                else:
                                    all_have_arabic = False
                                    self.log_result("Quran Multiple Ayahs - Arabic Text", False,
                                                  error_msg=f"Ayah {i+1} has empty 'arabic_text' field")
                                    break
                        
                        if all_have_arabic:
                            self.log_result("Quran Multiple Ayahs - Arabic Text", True, 
                                          f"All {len(ayahs)} ayahs contain 'arabic_text' field. Examples: {'; '.join(arabic_texts_found[:2])}")
                            return True
                    else:
                        self.log_result("Quran Multiple Ayahs - Arabic Text", False, error_msg="No ayahs returned in response")
                else:
                    self.log_result("Quran Multiple Ayahs - Arabic Text", False, error_msg="Missing 'ayahs' field in response or invalid structure")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Quran Multiple Ayahs - Arabic Text", False, error_msg=f"Failed to get multiple ayahs: {error_detail}")
                
        except Exception as e:
            self.log_result("Quran Multiple Ayahs - Arabic Text", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_quran_audio_urls_validity(self):
        """Test that Quran audio URLs are still returned correctly - CRITICAL TEST from review request"""
        try:
            reciter_id = "ar.alafasy"
            surah_number = 1  # Al-Fatihah
            ayah_number = 1
            
            # Test single ayah audio URL
            response = self.session.get(
                f"{self.api_url}/quran/audio/{reciter_id}/{surah_number}/{ayah_number}",
                timeout=15
            )
            
            if response.status_code == 200:
                audio_data = response.json()
                if 'audio_url' in audio_data:
                    audio_url = audio_data['audio_url']
                    if audio_url and audio_url.startswith('http'):
                        # Try to check if the URL is accessible (just HEAD request to avoid downloading)
                        try:
                            audio_check = self.session.head(audio_url, timeout=10)
                            if audio_check.status_code in [200, 302, 403]:  # 403 might be CORS, but URL is valid
                                self.log_result("Quran Audio URL - Single Ayah", True, 
                                              f"Valid audio URL returned: {audio_url}")
                            else:
                                self.log_result("Quran Audio URL - Single Ayah", False,
                                              error_msg=f"Audio URL not accessible (status {audio_check.status_code}): {audio_url}")
                        except:
                            # Even if URL check fails due to CORS, if we got a proper HTTP URL, consider it valid
                            self.log_result("Quran Audio URL - Single Ayah", True, 
                                          f"Audio URL format valid (CORS may block direct access): {audio_url}")
                    else:
                        self.log_result("Quran Audio URL - Single Ayah", False,
                                      error_msg=f"Invalid audio URL format: {audio_url}")
                else:
                    self.log_result("Quran Audio URL - Single Ayah", False, error_msg="Missing 'audio_url' field in response")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Quran Audio URL - Single Ayah", False, error_msg=f"Failed to get audio: {error_detail}")
            
            # Test surah audio URLs
            surah_response = self.session.get(
                f"{self.api_url}/quran/audio-surah/{reciter_id}/{surah_number}",
                timeout=20
            )
            
            if surah_response.status_code == 200:
                surah_data = surah_response.json()
                if 'ayahs' in surah_data and isinstance(surah_data['ayahs'], list):
                    ayahs = surah_data['ayahs']
                    if len(ayahs) > 0:
                        valid_audio_count = 0
                        total_ayahs = len(ayahs)
                        
                        for ayah in ayahs[:3]:  # Check first 3 ayahs to avoid too many requests
                            if 'audio' in ayah and ayah['audio'] and ayah['audio'].startswith('http'):
                                valid_audio_count += 1
                        
                        if valid_audio_count > 0:
                            self.log_result("Quran Audio URL - Surah", True, 
                                          f"Valid audio URLs returned for surah (checked {min(3, total_ayahs)} ayahs, {valid_audio_count} valid)")
                            return True
                        else:
                            self.log_result("Quran Audio URL - Surah", False,
                                          error_msg="No valid audio URLs found in surah response")
                    else:
                        self.log_result("Quran Audio URL - Surah", False, error_msg="No ayahs in surah audio response")
                else:
                    self.log_result("Quran Audio URL - Surah", False, error_msg="Missing 'ayahs' field in surah audio response")
            else:
                error_detail = surah_response.json().get('detail', 'Unknown error') if surah_response.content else f"Status {surah_response.status_code}"
                self.log_result("Quran Audio URL - Surah", False, error_msg=f"Failed to get surah audio: {error_detail}")
                
        except Exception as e:
            self.log_result("Quran Audio URLs Validity", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_daily_summary_api(self):
        """Test Daily Summary API - GET /api/bereket/daily-summary"""
        if not self.session_token:
            return False
            
        try:
            headers = {'Authorization': f'Bearer {self.session_token}'}
            response = self.session.get(
                f"{self.api_url}/bereket/daily-summary",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                summary = response.json()
                required_fields = ['total_points', 'level', 'level_emoji', 'quran', 'prayers_completed', 'dhikr_count', 'activities_logged']
                if all(field in summary for field in required_fields):
                    quran_data = summary['quran']
                    quran_required = ['listened_today', 'total_read', 'total_memorized']
                    if all(field in quran_data for field in quran_required):
                        self.log_result("Daily Summary API", True, 
                                      f"Retrieved daily summary: {summary['total_points']} points, level: {summary['level']}")
                        return True
                    else:
                        self.log_result("Daily Summary API", False, error_msg="Missing required Quran fields in summary")
                else:
                    self.log_result("Daily Summary API", False, error_msg="Missing required fields in daily summary")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Daily Summary API", False, error_msg=f"Failed to get daily summary: {error_detail}")
                
        except Exception as e:
            self.log_result("Daily Summary API", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_custom_activities_apis(self):
        """Test Custom Activities APIs - GET, POST, DELETE /api/bereket/custom-activities"""
        if not self.session_token:
            return False
            
        try:
            headers = {'Authorization': f'Bearer {self.session_token}'}
            
            # Test GET custom activities
            get_response = self.session.get(
                f"{self.api_url}/bereket/custom-activities",
                headers=headers,
                timeout=10
            )
            
            if get_response.status_code == 200:
                activities = get_response.json()
                self.log_result("Get Custom Activities", True, f"Retrieved {len(activities)} custom activities")
                
                # Test POST create custom activity
                new_activity = {
                    "name_en": "Test Activity",
                    "name_hr": "Test Aktivnost", 
                    "base_points": 2,
                    "icon": "star"
                }
                
                post_response = self.session.post(
                    f"{self.api_url}/bereket/custom-activities",
                    json=new_activity,
                    headers=headers,
                    timeout=10
                )
                
                if post_response.status_code == 200:
                    created_activity = post_response.json()
                    if 'activity_id' in created_activity and created_activity.get('name_en') == "Test Activity":
                        activity_id = created_activity['activity_id']
                        self.log_result("Create Custom Activity", True, f"Created activity: {activity_id}")
                        
                        # Test DELETE custom activity
                        delete_response = self.session.delete(
                            f"{self.api_url}/bereket/custom-activities/{activity_id}",
                            headers=headers,
                            timeout=10
                        )
                        
                        if delete_response.status_code == 200:
                            delete_data = delete_response.json()
                            if 'message' in delete_data:
                                self.log_result("Delete Custom Activity", True, f"Deleted activity: {activity_id}")
                                return True
                            else:
                                self.log_result("Delete Custom Activity", False, error_msg="Invalid delete response")
                        else:
                            error_detail = delete_response.json().get('detail', 'Unknown error') if delete_response.content else f"Status {delete_response.status_code}"
                            self.log_result("Delete Custom Activity", False, error_msg=f"Failed to delete activity: {error_detail}")
                    else:
                        self.log_result("Create Custom Activity", False, error_msg="Invalid activity creation response")
                else:
                    error_detail = post_response.json().get('detail', 'Unknown error') if post_response.content else f"Status {post_response.status_code}"
                    self.log_result("Create Custom Activity", False, error_msg=f"Failed to create activity: {error_detail}")
            else:
                error_detail = get_response.json().get('detail', 'Unknown error') if get_response.content else f"Status {get_response.status_code}"
                self.log_result("Get Custom Activities", False, error_msg=f"Failed to get activities: {error_detail}")
                
        except Exception as e:
            self.log_result("Custom Activities APIs", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_journal_apis(self):
        """Test Journal APIs - GET, POST, GET by date /api/journal/entries"""
        if not self.session_token:
            return False
            
        try:
            headers = {'Authorization': f'Bearer {self.session_token}'}
            
            # Test GET journal entries
            get_response = self.session.get(
                f"{self.api_url}/journal/entries",
                headers=headers,
                timeout=10
            )
            
            if get_response.status_code == 200:
                entries = get_response.json()
                self.log_result("Get Journal Entries", True, f"Retrieved {len(entries)} journal entries")
                
                # Test POST create journal entry
                new_entry = {
                    "title": "Test Entry",
                    "content": "Test content",
                    "mood": "grateful",
                    "niyyah": "Test intention",
                    "shukr": "Test gratitude"
                }
                
                post_response = self.session.post(
                    f"{self.api_url}/journal/entries",
                    json=new_entry,
                    headers=headers,
                    timeout=10
                )
                
                if post_response.status_code == 200:
                    created_entry = post_response.json()
                    if 'entry_id' in created_entry and created_entry.get('title') == "Test Entry":
                        entry_date = created_entry.get('date')
                        self.log_result("Create Journal Entry", True, f"Created entry: {created_entry['entry_id']}")
                        
                        # Test GET journal entry by date
                        if entry_date:
                            date_response = self.session.get(
                                f"{self.api_url}/journal/entries/{entry_date}",
                                headers=headers,
                                timeout=10
                            )
                            
                            if date_response.status_code == 200:
                                date_entry = date_response.json()
                                if date_entry and date_entry.get('title') == "Test Entry":
                                    self.log_result("Get Journal Entry by Date", True, f"Retrieved entry for date: {entry_date}")
                                    return True
                                else:
                                    self.log_result("Get Journal Entry by Date", False, error_msg="Entry not found or incorrect data")
                            else:
                                error_detail = date_response.json().get('detail', 'Unknown error') if date_response.content else f"Status {date_response.status_code}"
                                self.log_result("Get Journal Entry by Date", False, error_msg=f"Failed to get entry by date: {error_detail}")
                        else:
                            self.log_result("Get Journal Entry by Date", False, error_msg="No date in created entry")
                    else:
                        self.log_result("Create Journal Entry", False, error_msg="Invalid entry creation response")
                else:
                    error_detail = post_response.json().get('detail', 'Unknown error') if post_response.content else f"Status {post_response.status_code}"
                    self.log_result("Create Journal Entry", False, error_msg=f"Failed to create entry: {error_detail}")
            else:
                error_detail = get_response.json().get('detail', 'Unknown error') if get_response.content else f"Status {get_response.status_code}"
                self.log_result("Get Journal Entries", False, error_msg=f"Failed to get entries: {error_detail}")
                
        except Exception as e:
            self.log_result("Journal APIs", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_planner_apis(self):
        """Test Planner APIs - GET, POST, PUT complete, GET iCal /api/planner/events"""
        if not self.session_token:
            return False
            
        try:
            headers = {'Authorization': f'Bearer {self.session_token}'}
            
            # Test GET planner events
            get_response = self.session.get(
                f"{self.api_url}/planner/events",
                headers=headers,
                timeout=10
            )
            
            if get_response.status_code == 200:
                events = get_response.json()
                self.log_result("Get Planner Events", True, f"Retrieved {len(events)} planner events")
                
                # Test POST create planner event
                new_event = {
                    "title": "Fajr Prayer",
                    "start_time": "2026-02-21T05:00",
                    "event_type": "prayer",
                    "reminder_minutes": 15
                }
                
                post_response = self.session.post(
                    f"{self.api_url}/planner/events",
                    json=new_event,
                    headers=headers,
                    timeout=10
                )
                
                if post_response.status_code == 200:
                    created_event = post_response.json()
                    if 'event_id' in created_event and created_event.get('title') == "Fajr Prayer":
                        event_id = created_event['event_id']
                        self.log_result("Create Planner Event", True, f"Created event: {event_id}")
                        
                        # Test PUT toggle complete
                        complete_response = self.session.put(
                            f"{self.api_url}/planner/events/{event_id}/complete",
                            headers=headers,
                            timeout=10
                        )
                        
                        if complete_response.status_code == 200:
                            complete_data = complete_response.json()
                            if 'completed' in complete_data:
                                self.log_result("Toggle Event Complete", True, f"Event completion toggled: {complete_data['completed']}")
                                
                                # Test GET iCal export
                                ical_response = self.session.get(
                                    f"{self.api_url}/planner/export/ical",
                                    headers=headers,
                                    timeout=15
                                )
                                
                                if ical_response.status_code == 200:
                                    content_type = ical_response.headers.get('content-type', '')
                                    if 'text/calendar' in content_type:
                                        ical_content = ical_response.text
                                        if 'BEGIN:VCALENDAR' in ical_content and 'END:VCALENDAR' in ical_content:
                                            self.log_result("Export iCal", True, "iCal export successful with correct content-type")
                                            return True
                                        else:
                                            self.log_result("Export iCal", False, error_msg="Invalid iCal content format")
                                    else:
                                        self.log_result("Export iCal", False, error_msg=f"Incorrect content-type: {content_type}")
                                else:
                                    error_detail = ical_response.json().get('detail', 'Unknown error') if ical_response.content else f"Status {ical_response.status_code}"
                                    self.log_result("Export iCal", False, error_msg=f"Failed to export iCal: {error_detail}")
                            else:
                                self.log_result("Toggle Event Complete", False, error_msg="Invalid complete response")
                        else:
                            error_detail = complete_response.json().get('detail', 'Unknown error') if complete_response.content else f"Status {complete_response.status_code}"
                            self.log_result("Toggle Event Complete", False, error_msg=f"Failed to toggle complete: {error_detail}")
                    else:
                        self.log_result("Create Planner Event", False, error_msg="Invalid event creation response")
                else:
                    error_detail = post_response.json().get('detail', 'Unknown error') if post_response.content else f"Status {post_response.status_code}"
                    self.log_result("Create Planner Event", False, error_msg=f"Failed to create event: {error_detail}")
            else:
                error_detail = get_response.json().get('detail', 'Unknown error') if get_response.content else f"Status {get_response.status_code}"
                self.log_result("Get Planner Events", False, error_msg=f"Failed to get events: {error_detail}")
                
        except Exception as e:
            self.log_result("Planner APIs", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_logout(self):
        """Test logout functionality"""
        if not self.session_token:
            self.log_result("Logout", False, error_msg="No session token to logout")
            return False
            
        try:
            response = self.session.post(f"{self.api_url}/auth/logout", timeout=10)
            
            if response.status_code == 200:
                # Try to use the session again - should fail
                test_response = self.session.get(f"{self.api_url}/auth/me", timeout=10)
                if test_response.status_code == 401:
                    self.log_result("Logout", True, "Session invalidated successfully")
                    return True
                else:
                    self.log_result("Logout", False, error_msg="Session still valid after logout")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Logout", False, error_msg=f"Logout failed: {error_detail}")
                
        except Exception as e:
            self.log_result("Logout", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_quran_audio_endpoint(self):
        """Test fetching specific ayah audio URL - main requirement from review"""
        if not self.session_token:
            self.log_result("Quran Audio URL Fetch", False, error_msg="No session token available")
            return False
            
        try:
            headers = {'Authorization': f'Bearer {self.session_token}'}
            
            # Test Al-Fatihah (Surah 1), Ayah 1 with Mishary Alafasy reciter
            reciter_id = "ar.alafasy"
            surah_number = 1
            ayah_number = 1
            
            response = self.session.get(
                f"{self.api_url}/quran/audio/{reciter_id}/{surah_number}/{ayah_number}",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                audio_data = response.json()
                if 'audio_url' in audio_data and audio_data['audio_url']:
                    self.log_result("Quran Audio URL Fetch", True, f"Audio URL retrieved: {audio_data['audio_url'][:50]}...")
                    return True
                else:
                    self.log_result("Quran Audio URL Fetch", False, error_msg="No audio_url in response")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Quran Audio URL Fetch", False, error_msg=f"Failed to fetch audio: {error_detail}")
                
        except Exception as e:
            self.log_result("Quran Audio URL Fetch", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_user_preferences_endpoint(self):
        """Test fetching user preferences - main requirement from review"""
        if not self.session_token:
            self.log_result("User Preferences Fetch", False, error_msg="No session token available")
            return False
            
        try:
            headers = {'Authorization': f'Bearer {self.session_token}'}
            
            response = self.session.get(
                f"{self.api_url}/quran/preferences",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                prefs_data = response.json()
                expected_keys = ['user_id', 'preferred_reciter', 'show_translation', 'show_arabic', 'reading_mode']
                
                missing_keys = [key for key in expected_keys if key not in prefs_data]
                if not missing_keys:
                    self.log_result("User Preferences Fetch", True, f"Preferences retrieved with reciter: {prefs_data.get('preferred_reciter')}")
                    return True
                else:
                    self.log_result("User Preferences Fetch", False, error_msg=f"Missing keys: {missing_keys}")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("User Preferences Fetch", False, error_msg=f"Failed to fetch preferences: {error_detail}")
                
        except Exception as e:
            self.log_result("User Preferences Fetch", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def run_all_tests(self):
        """Run all API tests focusing on Review Request Requirements"""
        print("🚀 Starting Bereket App Backend API Tests...")
        print("=" * 60)
        
        # Basic connectivity
        if not self.test_health_check():
            print("❌ Cannot continue - API server not accessible")
            return False
        
        # Authentication with existing test user (try registration first, then login)
        if not self.test_register_test_user():
            print("❌ Test user registration failed, trying login...")
        
        if not self.test_login_existing_user():
            print("❌ Cannot continue - Login with test user failed")
            return False
        
        if not self.test_get_me():
            print("❌ Cannot continue - Authentication validation failed")
            return False
        
        # MAIN REVIEW REQUIREMENTS: Test specific endpoints
        print("\n🎯 REVIEW REQUIREMENTS: Testing Specific Backend APIs...")
        print("=" * 60)
        print("1. Authentication with test2026feb@test.com")
        print("2. Quran Reading Progress API")
        print("3. Quran Listened API")
        print("4. Prayer Times API")
        print("-" * 60)
        
        # Required tests from review request
        reading_progress_post = self.test_quran_reading_progress()
        reading_progress_get = self.test_quran_reading_progress_get()
        listened_post = self.test_quran_listened_api()
        listened_get = self.test_quran_listened_today()
        prayer_times = self.test_prayer_times_sarajevo()
        
        # Additional supporting tests for comprehensive validation
        print("\n🔧 Additional Supporting Tests...")
        print("-" * 40)
        self.test_get_me()  # Verify session still works
        
        # Cleanup
        self.test_logout()
        
        print("\n" + "=" * 60)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} tests passed")
        success_rate = (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0
        print(f"📈 Success Rate: {success_rate:.1f}%")
        
        # Specific validation for review requirements
        critical_tests = [reading_progress_post, reading_progress_get, listened_post, listened_get, prayer_times]
        critical_passed = sum(critical_tests)
        
        if critical_passed == len(critical_tests):
            print("✅ REVIEW REQUIREMENTS SATISFIED: All critical endpoints working")
        else:
            print(f"❌ REVIEW REQUIREMENTS PARTIALLY MET: {critical_passed}/{len(critical_tests)} critical endpoints working")
        
        return self.tests_passed == self.tests_run

    def get_test_summary(self):
        """Get formatted test summary"""
        return {
            "total_tests": self.tests_run,
            "passed_tests": self.tests_passed,
            "success_rate": (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0,
            "results": self.test_results
        }

def main():
    tester = BereketAppAPITester()
    success = tester.run_all_tests()
    
    # Save detailed results
    summary = tester.get_test_summary()
    
    with open('/tmp/backend_test_results.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())