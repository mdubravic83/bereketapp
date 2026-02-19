#!/usr/bin/env python3

import requests
import sys
import json
import time
from datetime import datetime, timedelta

class BereketAPITester:
    def __init__(self, base_url="https://blessing-tracker.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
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

    def test_login_user(self):
        """Test user login (alternative to registration)"""
        if not self.user_data:
            return False
            
        login_data = {
            "email": self.user_data['email'],
            "password": "testpass123"
        }
        
        try:
            response = requests.post(
                f"{self.api_url}/auth/login",
                json=login_data,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'session_token' in data:
                    self.session_token = data['session_token']
                    self.log_result("User Login", True, "Login successful")
                    return True
                else:
                    self.log_result("User Login", False, error_msg="Missing session_token in login response")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("User Login", False, error_msg=f"Login failed: {error_detail}")
                
        except Exception as e:
            self.log_result("User Login", False, error_msg=f"Login request failed: {str(e)}")
        
        return False

    def test_get_me(self):
        """Test getting current user info"""
        if not self.session_token:
            self.log_result("Get Current User", False, error_msg="No session token available")
            return False
            
        try:
            headers = {'Authorization': f'Bearer {self.session_token}'}
            response = requests.get(f"{self.api_url}/auth/me", headers=headers, timeout=10)
            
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
            
        headers = {'Authorization': f'Bearer {self.session_token}'}
        
        # Test getting today's prayers
        try:
            response = requests.get(f"{self.api_url}/prayers/today", headers=headers, timeout=10)
            
            if response.status_code == 200:
                prayers = response.json()
                if 'prayer_id' in prayers and 'user_id' in prayers:
                    self.log_result("Get Today's Prayers", True, f"Prayer record found: {prayers['prayer_id']}")
                    
                    # Test updating a prayer
                    update_data = {
                        "prayer_name": "fajr",
                        "completed": True
                    }
                    
                    update_response = requests.post(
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
            
        headers = {'Authorization': f'Bearer {self.session_token}'}
        
        # Test getting sadaqah list
        try:
            response = requests.get(f"{self.api_url}/sadaqah", headers=headers, timeout=10)
            
            if response.status_code == 200:
                sadaqah_list = response.json()
                self.log_result("Get Sadaqah List", True, f"Retrieved {len(sadaqah_list)} sadaqah records")
                
                # Test creating new sadaqah
                new_sadaqah = {
                    "amount": 25.50,
                    "description": "Test charity donation",
                    "date": datetime.now().strftime("%Y-%m-%d")
                }
                
                create_response = requests.post(
                    f"{self.api_url}/sadaqah",
                    json=new_sadaqah,
                    headers=headers,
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
            
        headers = {'Authorization': f'Bearer {self.session_token}'}
        
        try:
            # Test getting good deeds
            response = requests.get(f"{self.api_url}/good-deeds", headers=headers, timeout=10)
            
            if response.status_code == 200:
                deeds_list = response.json()
                self.log_result("Get Good Deeds", True, f"Retrieved {len(deeds_list)} good deed records")
                
                # Test creating new good deed
                new_deed = {
                    "title": "Helped neighbor",
                    "description": "Helped elderly neighbor carry groceries",
                    "date": datetime.now().strftime("%Y-%m-%d")
                }
                
                create_response = requests.post(
                    f"{self.api_url}/good-deeds",
                    json=new_deed,
                    headers=headers,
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
            
        headers = {'Authorization': f'Bearer {self.session_token}'}
        
        try:
            # Test getting today's dhikr count
            response = requests.get(f"{self.api_url}/dhikr/today", headers=headers, timeout=10)
            
            if response.status_code == 200:
                dhikr_data = response.json()
                initial_count = dhikr_data.get('count', 0)
                self.log_result("Get Dhikr Count", True, f"Current dhikr count: {initial_count}")
                
                # Test incrementing dhikr by 1
                increment_response = requests.post(
                    f"{self.api_url}/dhikr/increment",
                    json={"increment": 1},
                    headers=headers,
                    timeout=10
                )
                
                if increment_response.status_code == 200:
                    updated_dhikr = increment_response.json()
                    new_count = updated_dhikr.get('count', 0)
                    if new_count == initial_count + 1:
                        self.log_result("Increment Dhikr +1", True, f"Count increased to {new_count}")
                        
                        # Test incrementing by 33
                        increment_33_response = requests.post(
                            f"{self.api_url}/dhikr/increment",
                            json={"increment": 33},
                            headers=headers,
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
            response = requests.get(f"{self.api_url}/daily-content", timeout=10)
            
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
            response = requests.get(f"{self.api_url}/duas", timeout=10)
            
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

    def test_logout(self):
        """Test logout functionality"""
        if not self.session_token:
            self.log_result("Logout", False, error_msg="No session token to logout")
            return False
            
        try:
            headers = {'Authorization': f'Bearer {self.session_token}'}
            response = requests.post(f"{self.api_url}/auth/logout", headers=headers, timeout=10)
            
            if response.status_code == 200:
                # Try to use the token again - should fail
                test_response = requests.get(f"{self.api_url}/auth/me", headers=headers, timeout=10)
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

    def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting Bereket API Tests...")
        print("=" * 50)
        
        # Basic connectivity
        if not self.test_health_check():
            print("❌ Cannot continue - API server not accessible")
            return False
        
        # Authentication flow
        if not self.test_register_user():
            print("❌ Cannot continue - User registration failed")
            return False
        
        if not self.test_get_me():
            print("❌ Cannot continue - Authentication validation failed")
            return False
        
        # Core features
        self.test_prayer_tracker()
        self.test_sadaqah_tracker()
        self.test_good_deeds_log()
        self.test_dhikr_counter()
        
        # Content endpoints
        self.test_daily_content()
        self.test_duas_endpoint()
        
        # Cleanup
        self.test_logout()
        
        print("\n" + "=" * 50)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} tests passed")
        success_rate = (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0
        print(f"📈 Success Rate: {success_rate:.1f}%")
        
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
    tester = BereketAPITester()
    success = tester.run_all_tests()
    
    # Save detailed results
    summary = tester.get_test_summary()
    
    with open('/tmp/backend_test_results.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())