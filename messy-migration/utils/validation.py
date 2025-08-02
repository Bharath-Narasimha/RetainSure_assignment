import re
from werkzeug.exceptions import BadRequest

def validate_email(email):
    """Basic email validation"""
    if not email or not isinstance(email, str):
        return False
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email.strip()) is not None

def validate_password(password):
    """Validate password strength"""
    if not password or not isinstance(password, str):
        return False
    
    # Minimum 6 characters
    if len(password) < 6:
        return False
    
    return True

def validate_name(name):
    """Validate name field"""
    if not name or not isinstance(name, str):
        return False
    
    # Remove extra whitespace and check if empty
    name = name.strip()
    if not name:
        return False
    
    # Check for reasonable length
    if len(name) > 100:
        return False
    
    return True

def validate_user_data(data, required_fields=None):
    """Validate user input data"""
    if required_fields is None:
        required_fields = ['name', 'email', 'password']
    
    if not isinstance(data, dict):
        raise BadRequest("Invalid JSON data")
    
    # Check for required fields
    for field in required_fields:
        if field not in data:
            raise BadRequest(f"Missing required field: {field}")
        
        value = data[field]
        if not isinstance(value, str) or not value.strip():
            raise BadRequest(f"Field {field} cannot be empty")
    
    # Validate specific fields
    if 'name' in data and not validate_name(data['name']):
        raise BadRequest("Invalid name format")
    
    if 'email' in data and not validate_email(data['email']):
        raise BadRequest("Invalid email format")
    
    if 'password' in data and not validate_password(data['password']):
        raise BadRequest("Password must be at least 6 characters long")
    
    return data

def sanitize_string(value):
    """Basic string sanitization"""
    if not isinstance(value, str):
        return ""
    
    # Remove leading/trailing whitespace
    value = value.strip()
    
    # Remove any null bytes
    value = value.replace('\x00', '')
    
    return value

def validate_search_query(query):
    """Validate search query"""
    if not query or not isinstance(query, str):
        return False
    
    query = query.strip()
    if not query:
        return False
    
    # Check for reasonable length
    if len(query) > 50:
        return False
    
    return True 