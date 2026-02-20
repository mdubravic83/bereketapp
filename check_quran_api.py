import requests
import json

def check_quranenc(key, sura, aya):
    url = f"https://quranenc.com/api/v1/translation/aya/{key}/{sura}/{aya}"
    try:
        response = requests.get(url, timeout=10)
        print(f"--- Checking {key} ---")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            result = data.get("result", {})
            print(f"Has Arabic Text: {'arabic_text' in result}")
            if 'arabic_text' in result:
                print(f"Arabic Sample: {result['arabic_text'][:50]}...")
            print(f"Translation Sample: {result.get('translation', '')[:50]}...")
        else:
            print("Failed")
    except Exception as e:
        print(f"Error: {e}")
    print("\n")

check_quranenc("bosnian_korkut", 1, 1)
check_quranenc("english_saheeh", 1, 1)
check_quranenc("croatian_korkut", 1, 1)
