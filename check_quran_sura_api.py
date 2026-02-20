import requests
import json

def check_quranenc_sura(key, sura):
    url = f"https://quranenc.com/api/v1/translation/sura/{key}/{sura}"
    try:
        response = requests.get(url, timeout=10)
        print(f"--- Checking {key} Sura ---")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            result = data.get("result", [])
            if result:
                first_ayah = result[0]
                print(f"Keys in first ayah: {first_ayah.keys()}")
                if 'arabic_text' in first_ayah:
                    print(f"Arabic Sample: {first_ayah['arabic_text'][:50]}...")
            else:
                print("No results")
        else:
            print("Failed")
    except Exception as e:
        print(f"Error: {e}")
    print("\n")

check_quranenc_sura("bosnian_korkut", 1)
