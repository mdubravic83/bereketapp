#!/usr/bin/env python3

import requests
import sys
import json

class QuranReviewTester:
    def __init__(self):
        self.base_url = "http://localhost:8001"
        self.api_url = f"{self.base_url}/api"
        self.session = requests.Session()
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

    def test_quran_translation_english(self):
        """Test Quran translation API with language=en returns English text"""
        try:
            sura_number = 1  # Al-Fatihah
            aya_number = 1   # First ayah
            
            response = self.session.get(
                f"{self.api_url}/quran/ayah-translation/{sura_number}/{aya_number}?language=en",
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'translation' in data and data.get('translation'):
                    translation = data['translation']
                    # Check if it contains English indicators
                    english_indicators = ['In the name of', 'Most Gracious', 'Most Merciful', 'the', 'and', 'of', 'Allah']
                    is_english = any(indicator.lower() in translation.lower() for indicator in english_indicators)
                    
                    if is_english:
                        self.log_result("Quran Translation API - English (language=en)", True, 
                                      f"English translation returned: {translation[:100]}...")
                        return True
                    else:
                        self.log_result("Quran Translation API - English (language=en)", False, 
                                      error_msg=f"Translation doesn't appear to be English: {translation[:100]}...")
                else:
                    self.log_result("Quran Translation API - English (language=en)", False, 
                                  error_msg="Missing translation field in response")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Quran Translation API - English (language=en)", False, 
                              error_msg=f"Failed to get English translation: {error_detail}")
                
        except Exception as e:
            self.log_result("Quran Translation API - English (language=en)", False, 
                          error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_quran_translation_croatian(self):
        """Test Quran translation API with language=hr returns Bosnian/Croatian text"""
        try:
            sura_number = 1  # Al-Fatihah
            aya_number = 1   # First ayah
            
            response = self.session.get(
                f"{self.api_url}/quran/ayah-translation/{sura_number}/{aya_number}?language=hr",
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'translation' in data and data.get('translation'):
                    translation = data['translation']
                    # Check if it contains Bosnian/Croatian indicators
                    bosnian_indicators = ['U ime', 'Allah', 'Milostiv', 'Samilostan', 'ime Allahovo', 'ime', 'u']
                    is_bosnian = any(indicator.lower() in translation.lower() for indicator in bosnian_indicators)
                    
                    if is_bosnian:
                        self.log_result("Quran Translation API - Croatian (language=hr)", True, 
                                      f"Bosnian/Croatian translation returned: {translation[:100]}...")
                        return True
                    else:
                        self.log_result("Quran Translation API - Croatian (language=hr)", False, 
                                      error_msg=f"Translation doesn't appear to be Bosnian/Croatian: {translation[:100]}...")
                else:
                    self.log_result("Quran Translation API - Croatian (language=hr)", False, 
                                  error_msg="Missing translation field in response")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Quran Translation API - Croatian (language=hr)", False, 
                              error_msg=f"Failed to get Croatian translation: {error_detail}")
                
        except Exception as e:
            self.log_result("Quran Translation API - Croatian (language=hr)", False, 
                          error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_quran_multiple_ayahs_arabic_text(self):
        """Test Quran multiple ayahs API returns 'arabic_text' in result list items"""
        try:
            sura_number = 1  # Al-Fatihah
            
            response = self.session.get(
                f"{self.api_url}/quran/ayahs/{sura_number}?start_ayah=1&count=3&language=en",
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
                                self.log_result("Quran Multiple Ayahs API - Arabic Text", False, 
                                              error_msg=f"Ayah {i+1} missing 'arabic_text' field. Available fields: {list(ayah.keys())}")
                                return False
                            else:
                                arabic_text = ayah['arabic_text']
                                if arabic_text and len(arabic_text.strip()) > 0:
                                    arabic_texts_found.append(f"Ayah {i+1}: {arabic_text[:30]}...")
                                else:
                                    all_have_arabic = False
                                    self.log_result("Quran Multiple Ayahs API - Arabic Text", False,
                                                  error_msg=f"Ayah {i+1} has empty 'arabic_text' field")
                                    return False
                        
                        if all_have_arabic:
                            self.log_result("Quran Multiple Ayahs API - Arabic Text", True, 
                                          f"All {len(ayahs)} ayahs contain 'arabic_text' field. Examples: {'; '.join(arabic_texts_found[:2])}")
                            return True
                    else:
                        self.log_result("Quran Multiple Ayahs API - Arabic Text", False, error_msg="No ayahs returned in response")
                else:
                    self.log_result("Quran Multiple Ayahs API - Arabic Text", False, 
                                  error_msg=f"Missing 'ayahs' field in response or invalid structure. Response keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Quran Multiple Ayahs API - Arabic Text", False, 
                              error_msg=f"Failed to get multiple ayahs: {error_detail}")
                
        except Exception as e:
            self.log_result("Quran Multiple Ayahs API - Arabic Text", False, 
                          error_msg=f"Request failed: {str(e)}")
        
        return False

    def test_quran_audio_urls(self):
        """Test that audio URLs are returned correctly"""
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
                        self.log_result("Quran Audio URLs - Single Ayah", True, 
                                      f"Valid audio URL returned: {audio_url}")
                        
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
                                    
                                    for ayah in ayahs[:3]:  # Check first 3 ayahs
                                        if 'audio' in ayah and ayah['audio'] and ayah['audio'].startswith('http'):
                                            valid_audio_count += 1
                                    
                                    if valid_audio_count > 0:
                                        self.log_result("Quran Audio URLs - Surah", True, 
                                                      f"Valid audio URLs returned for surah (checked {min(3, total_ayahs)} ayahs, {valid_audio_count} valid)")
                                        return True
                                    else:
                                        self.log_result("Quran Audio URLs - Surah", False,
                                                      error_msg="No valid audio URLs found in surah response")
                                else:
                                    self.log_result("Quran Audio URLs - Surah", False, error_msg="No ayahs in surah audio response")
                            else:
                                self.log_result("Quran Audio URLs - Surah", False, 
                                              error_msg=f"Missing 'ayahs' field in surah audio response. Response keys: {list(surah_data.keys()) if isinstance(surah_data, dict) else 'Not a dict'}")
                        else:
                            error_detail = surah_response.json().get('detail', 'Unknown error') if surah_response.content else f"Status {surah_response.status_code}"
                            self.log_result("Quran Audio URLs - Surah", False, error_msg=f"Failed to get surah audio: {error_detail}")
                    else:
                        self.log_result("Quran Audio URLs - Single Ayah", False,
                                      error_msg=f"Invalid audio URL format: {audio_url}")
                else:
                    self.log_result("Quran Audio URLs - Single Ayah", False, 
                                  error_msg=f"Missing 'audio_url' field in response. Available fields: {list(audio_data.keys()) if isinstance(audio_data, dict) else 'Not a dict'}")
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.content else f"Status {response.status_code}"
                self.log_result("Quran Audio URLs - Single Ayah", False, error_msg=f"Failed to get audio: {error_detail}")
                
        except Exception as e:
            self.log_result("Quran Audio URLs", False, error_msg=f"Request failed: {str(e)}")
        
        return False

    def run_review_tests(self):
        """Run the specific tests mentioned in the review request"""
        print("🔍 Running Quran API Review Tests...")
        print("=" * 50)
        
        # Check basic API connectivity
        try:
            response = self.session.get(self.base_url, timeout=5)
            print(f"✅ API server accessible (status: {response.status_code})")
        except Exception as e:
            print(f"❌ Cannot connect to API server: {str(e)}")
            return False
        
        print("\n📖 Testing Quran Translation & Audio APIs...")
        print("-" * 50)
        
        # Run the 4 specific tests from the review request
        self.test_quran_translation_english()
        self.test_quran_translation_croatian()
        self.test_quran_multiple_ayahs_arabic_text()
        self.test_quran_audio_urls()
        
        print("\n" + "=" * 50)
        print(f"📊 Review Test Results: {self.tests_passed}/{self.tests_run} tests passed")
        success_rate = (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0
        print(f"📈 Success Rate: {success_rate:.1f}%")
        
        if self.tests_passed == self.tests_run:
            print("✅ All review requirements PASSED!")
        else:
            print("❌ Some review requirements FAILED!")
        
        return self.tests_passed == self.tests_run

    def get_summary(self):
        """Get formatted test summary"""
        return {
            "total_tests": self.tests_run,
            "passed_tests": self.tests_passed,
            "success_rate": (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0,
            "results": self.test_results
        }

def main():
    tester = QuranReviewTester()
    success = tester.run_review_tests()
    
    # Save results
    summary = tester.get_summary()
    
    with open('/tmp/review_test_results.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())