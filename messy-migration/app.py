from flask import Flask, request, jsonify
import sqlite3
import json
import re
import hashlib
import os
from contextlib import contextmanager
from werkzeug.exceptions import BadRequest, NotFound

app = Flask(__name__)

# Configuration
DATABASE_PATH = 'users.db'

def get_db_connection():
    """Create a new database connection"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # This enables column access by name
    return conn

@contextmanager
def get_db():
    """Context manager for database operations"""
    conn = get_db_connection()
    try:
        yield conn
    finally:
        conn.close()

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def validate_email(email):
    """Basic email validation"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_user_data(data, required_fields=None):
    """Validate user input data"""
    if required_fields is None:
        required_fields = ['name', 'email', 'password']
    
    if not isinstance(data, dict):
        raise BadRequest("Invalid JSON data")
    
    for field in required_fields:
        if field not in data:
            raise BadRequest(f"Missing required field: {field}")
        
        value = data[field]
        if not isinstance(value, str) or not value.strip():
            raise BadRequest(f"Field {field} cannot be empty")
    
    # Validate email format
    if 'email' in data and not validate_email(data['email']):
        raise BadRequest("Invalid email format")
    
    # Validate password strength
    if 'password' in data and len(data['password']) < 6:
        raise BadRequest("Password must be at least 6 characters long")
    
    return data

def user_to_dict(user):
    """Convert database row to dictionary"""
    return {
        'id': user['id'],
        'name': user['name'],
        'email': user['email']
        # Note: password is intentionally excluded for security
    }

@app.route('/')
def home():
    """Health check endpoint"""
    return jsonify({
        "message": "User Management System",
        "status": "running"
    }), 200

@app.route('/users', methods=['GET'])
def get_all_users():
    """Get all users"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, email FROM users")
            users = cursor.fetchall()
            
            return jsonify({
                "users": [user_to_dict(user) for user in users],
                "count": len(users)
            }), 200
    except Exception as e:
        return jsonify({"error": "Database error"}), 500

@app.route('/user/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Get specific user by ID"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,))
            user = cursor.fetchone()
            
            if user:
                return jsonify(user_to_dict(user)), 200
            else:
                return jsonify({"error": "User not found"}), 404
    except Exception as e:
        return jsonify({"error": "Database error"}), 500

@app.route('/users', methods=['POST'])
def create_user():
    """Create a new user"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid JSON data"}), 400
        
        # Validate input data
        validated_data = validate_user_data(data)
        
        # Hash the password
        hashed_password = hash_password(validated_data['password'])
        
        with get_db() as conn:
            cursor = conn.cursor()
            
            # Check if email already exists
            cursor.execute("SELECT id FROM users WHERE email = ?", (validated_data['email'],))
            if cursor.fetchone():
                return jsonify({"error": "Email already exists"}), 409
            
            # Insert new user
            cursor.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (validated_data['name'], validated_data['email'], hashed_password)
            )
            conn.commit()
            
            # Get the created user
            user_id = cursor.lastrowid
            cursor.execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,))
            user = cursor.fetchone()
            
            return jsonify({
                "message": "User created successfully",
                "user": user_to_dict(user)
            }), 201
            
    except BadRequest as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Database error"}), 500

@app.route('/user/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    """Update an existing user"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid JSON data"}), 400
        
        # Validate input data (email and password are optional for updates)
        if 'email' in data and not validate_email(data['email']):
            return jsonify({"error": "Invalid email format"}), 400
        
        with get_db() as conn:
            cursor = conn.cursor()
            
            # Check if user exists
            cursor.execute("SELECT id FROM users WHERE id = ?", (user_id,))
            if not cursor.fetchone():
                return jsonify({"error": "User not found"}), 404
            
            # Check if email is being changed and if it already exists
            if 'email' in data:
                cursor.execute("SELECT id FROM users WHERE email = ? AND id != ?", (data['email'], user_id))
                if cursor.fetchone():
                    return jsonify({"error": "Email already exists"}), 409
            
            # Build update query dynamically
            update_fields = []
            update_values = []
            
            if 'name' in data:
                update_fields.append("name = ?")
                update_values.append(data['name'])
            
            if 'email' in data:
                update_fields.append("email = ?")
                update_values.append(data['email'])
            
            if 'password' in data:
                update_fields.append("password = ?")
                update_values.append(hash_password(data['password']))
            
            if not update_fields:
                return jsonify({"error": "No valid fields to update"}), 400
            
            # Execute update
            update_values.append(user_id)
            query = f"UPDATE users SET {', '.join(update_fields)} WHERE id = ?"
            cursor.execute(query, update_values)
            conn.commit()
            
            # Get updated user
            cursor.execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,))
            user = cursor.fetchone()
            
            return jsonify({
                "message": "User updated successfully",
                "user": user_to_dict(user)
            }), 200
            
    except Exception as e:
        return jsonify({"error": "Database error"}), 500

@app.route('/user/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Delete a user"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            
            # Check if user exists
            cursor.execute("SELECT id FROM users WHERE id = ?", (user_id,))
            if not cursor.fetchone():
                return jsonify({"error": "User not found"}), 404
            
            # Delete user
            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
            
            return jsonify({"message": "User deleted successfully"}), 200
            
    except Exception as e:
        return jsonify({"error": "Database error"}), 500

@app.route('/search', methods=['GET'])
def search_users():
    """Search users by name"""
    try:
        name = request.args.get('name')
        
        if not name or not name.strip():
            return jsonify({"error": "Please provide a name to search"}), 400
        
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, email FROM users WHERE name LIKE ?",
                (f'%{name.strip()}%',)
            )
            users = cursor.fetchall()
            
            return jsonify({
                "users": [user_to_dict(user) for user in users],
                "count": len(users)
            }), 200
            
    except Exception as e:
        return jsonify({"error": "Database error"}), 500

@app.route('/login', methods=['POST'])
def login():
    """User login"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid JSON data"}), 400
        
        # Validate required fields
        if 'email' not in data or 'password' not in data:
            return jsonify({"error": "Email and password are required"}), 400
        
        email = data['email'].strip()
        password = data['password']
        
        if not email or not password:
            return jsonify({"error": "Email and password cannot be empty"}), 400
        
        # Hash the provided password
        hashed_password = hash_password(password)
        
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, email FROM users WHERE email = ? AND password = ?",
                (email, hashed_password)
            )
            user = cursor.fetchone()
            
            if user:
                return jsonify({
                    "status": "success",
                    "message": "Login successful",
                    "user": user_to_dict(user)
                }), 200
            else:
                return jsonify({
                    "status": "failed",
                    "error": "Invalid email or password"
                }), 401
                
    except Exception as e:
        return jsonify({"error": "Database error"}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({"error": "Method not allowed"}), 405

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5009, debug=True)