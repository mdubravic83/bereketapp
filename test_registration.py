import requests
import json

base_url = "http://localhost:8001/api"

# 1. Register a new user
register_data = {
    "email": "testuser_new@example.com",
    "password": "password123",
    "name": "Test User"
}

try:
    print("Attempting registration...")
    response = requests.post(f"{base_url}/auth/register", json=register_data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        print("Registration successful!")
    else:
        print("Registration failed.")

except Exception as e:
    print(f"Error: {e}")
