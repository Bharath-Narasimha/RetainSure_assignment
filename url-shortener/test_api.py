#!/usr/bin/env python3
"""
Simple test script to verify the URL shortener API functionality.
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def test_api():
    print("Testing URL Shortener API...")
    
    # Test health check
    print("\n1. Testing health check...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test URL shortening
    print("\n2. Testing URL shortening...")
    data = {"url": "https://www.example.com/very/long/url"}
    response = requests.post(f"{BASE_URL}/api/shorten", json=data)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    
    if response.status_code == 201:
        short_code = result["short_code"]
        
        # Test stats
        print(f"\n3. Testing stats for {short_code}...")
        response = requests.get(f"{BASE_URL}/api/stats/{short_code}")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        # Test redirect
        print(f"\n4. Testing redirect for {short_code}...")
        response = requests.get(f"{BASE_URL}/{short_code}", allow_redirects=False)
        print(f"Status: {response.status_code}")
        print(f"Location: {response.headers.get('Location', 'None')}")
        
        # Test stats after redirect
        print(f"\n5. Testing stats after redirect...")
        response = requests.get(f"{BASE_URL}/api/stats/{short_code}")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    print("\nAPI test completed!")

if __name__ == "__main__":
    test_api() 