from flask import Flask, request, jsonify
from werkzeug.exceptions import BadRequest
import sys
import os

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.user import UserModel
from utils.validation import validate_user_data, validate_search_query, sanitize_string

app = Flask(__name__)

# Initialize the user model
user_model = UserModel()

@app.route('/')
def home():
    """Health check endpoint"""
    return jsonify({
        "message": "User Management System",
        "status": "running",
        "version": "2.0"
    }), 200

@app.route('/users', methods=['GET'])
def get_all_users():
    """Get all users"""
    try:
        users = user_model.get_all_users()
        return jsonify({
            "users": users,
            "count": len(users)
        }), 200
    except Exception as e:
        return jsonify({"error": "Database error"}), 500

@app.route('/user/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Get specific user by ID"""
    try:
        user = user_model.get_user_by_id(user_id)
        if user:
            return jsonify(user), 200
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
        
        # Sanitize inputs
        name = sanitize_string(validated_data['name'])
        email = sanitize_string(validated_data['email'])
        password = validated_data['password']  # Don't sanitize password
        
        # Create user
        user = user_model.create_user(name, email, password)
        
        return jsonify({
            "message": "User created successfully",
            "user": user
        }), 201
        
    except BadRequest as e:
        return jsonify({"error": str(e)}), 400
    except ValueError as e:
        return jsonify({"error": str(e)}), 409
    except Exception as e:
        return jsonify({"error": "Database error"}), 500

@app.route('/user/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    """Update an existing user"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid JSON data"}), 400
        
        # Prepare update data
        update_data = {}
        
        if 'name' in data:
            if not user_model.validate_name(data['name']):
                return jsonify({"error": "Invalid name format"}), 400
            update_data['name'] = sanitize_string(data['name'])
        
        if 'email' in data:
            if not user_model.validate_email(data['email']):
                return jsonify({"error": "Invalid email format"}), 400
            update_data['email'] = sanitize_string(data['email'])
        
        if 'password' in data:
            if not user_model.validate_password(data['password']):
                return jsonify({"error": "Password must be at least 6 characters long"}), 400
            update_data['password'] = data['password']  # Don't sanitize password
        
        if not update_data:
            return jsonify({"error": "No valid fields to update"}), 400
        
        # Update user
        user = user_model.update_user(user_id, **update_data)
        
        return jsonify({
            "message": "User updated successfully",
            "user": user
        }), 200
        
    except ValueError as e:
        if "not found" in str(e).lower():
            return jsonify({"error": "User not found"}), 404
        elif "already exists" in str(e).lower():
            return jsonify({"error": str(e)}), 409
        else:
            return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Database error"}), 500

@app.route('/user/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Delete a user"""
    try:
        user_model.delete_user(user_id)
        return jsonify({"message": "User deleted successfully"}), 200
        
    except ValueError as e:
        if "not found" in str(e).lower():
            return jsonify({"error": "User not found"}), 404
        else:
            return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Database error"}), 500

@app.route('/search', methods=['GET'])
def search_users():
    """Search users by name"""
    try:
        name = request.args.get('name')
        
        if not validate_search_query(name):
            return jsonify({"error": "Please provide a valid name to search"}), 400
        
        # Sanitize search query
        search_query = sanitize_string(name)
        users = user_model.search_users(search_query)
        
        return jsonify({
            "users": users,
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
        
        email = sanitize_string(data['email'])
        password = data['password']  # Don't sanitize password
        
        if not email or not password:
            return jsonify({"error": "Email and password cannot be empty"}), 400
        
        # Authenticate user
        user = user_model.authenticate_user(email, password)
        
        if user:
            return jsonify({
                "status": "success",
                "message": "Login successful",
                "user": user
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