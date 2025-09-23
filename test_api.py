import requests
import json

# Test registration and login
register_url = "http://127.0.0.1:8001/api/v1/auth/register"
login_url = "http://127.0.0.1:8001/api/v1/auth/login"

# Register a test user
register_data = {
    "name": "Test User",
    "email": "test@example.com",
    "password": "password123",
    "role": "MEMBER"
}

try:
    print("Registering test user...")
    response = requests.post(register_url, json=register_data)
    print(f"Registration Status: {response.status_code}")
    if response.status_code == 200:
        print(f"Registration Response: {response.json()}")
        print("Registration successful!")
    else:
        print(f"Registration failed: {response.text}")
    
    # Login with the test user
    print("\nLogging in...")
    login_data = {
        "username": "test@example.com",
        "password": "password123"
    }
    response = requests.post(login_url, data=login_data)
    print(f"Login Status: {response.status_code}")
    if response.status_code == 200:
        print(f"Login Response: {response.json()}")
        print("Login successful!")
    else:
        print(f"Login failed: {response.text}")
        
except Exception as e:
    print(f"Error: {e}")