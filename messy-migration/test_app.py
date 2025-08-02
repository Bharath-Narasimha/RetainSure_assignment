import requests
import json
import sys
import os

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

BASE_URL = "http://localhost:5009"

def test_health_check():
    """Test the health check endpoint"""
    print("Testing health check...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_get_all_users():
    """Test getting all users"""
    print("Testing get all users...")
    response = requests.get(f"{BASE_URL}/users")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_create_user():
    """Test creating a new user"""
    print("Testing create user...")
    user_data = {
        "name": "Test User",
        "email": "test@example.com",
        "password": "securepassword123"
    }
    response = requests.post(f"{BASE_URL}/users", json=user_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()
    return response.json().get('user', {}).get('id')

def test_sql_injection_prevention():
    """Test SQL injection prevention"""
    print("Testing SQL injection prevention...")
    
    # Test malicious input in user creation
    malicious_data = {
        "name": "'; DROP TABLE users; --",
        "email": "malicious@example.com",
        "password": "password123"
    }
    response = requests.post(f"{BASE_URL}/users", json=malicious_data)
    print(f"SQL Injection test - Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_input_validation():
    """Test input validation"""
    print("Testing input validation...")
    
    # Test invalid email
    invalid_email_data = {
        "name": "Test User",
        "email": "invalid-email",
        "password": "password123"
    }
    response = requests.post(f"{BASE_URL}/users", json=invalid_email_data)
    print(f"Invalid email test - Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()
    
    # Test weak password
    weak_password_data = {
        "name": "Test User",
        "email": "test2@example.com",
        "password": "123"
    }
    response = requests.post(f"{BASE_URL}/users", json=weak_password_data)
    print(f"Weak password test - Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_login():
    """Test user login"""
    print("Testing login...")
    
    # Test with existing user
    login_data = {
        "email": "john@example.com",
        "password": "password123"
    }
    response = requests.post(f"{BASE_URL}/login", json=login_data)
    print(f"Login test - Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_search():
    """Test user search"""
    print("Testing search...")
    response = requests.get(f"{BASE_URL}/search?name=John")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def main():
    """Run all tests"""
    print("=== User Management API Tests ===\n")
    
    try:
        test_health_check()
        test_get_all_users()
        test_sql_injection_prevention()
        test_input_validation()
        test_create_user()
        test_login()
        test_search()
        
        print("=== All tests completed ===")
        
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the server. Make sure the app is running on http://localhost:5009")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main() 