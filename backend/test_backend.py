# Test script to verify backend is working
import requests
import time

def test_backend():
    try:
        # Wait a moment for the server to start
        time.sleep(2)
        
        # Test the root endpoint
        response = requests.get('http://localhost:8000')
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        # Test the health endpoint
        response = requests.get('http://localhost:8000/health')
        print(f"Health Status Code: {response.status_code}")
        print(f"Health Response: {response.json()}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_backend()