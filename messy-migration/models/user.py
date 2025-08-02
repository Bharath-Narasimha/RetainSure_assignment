import sqlite3
import hashlib
import re
from contextlib import contextmanager

class UserModel:
    def __init__(self, db_path='users.db'):
        self.db_path = db_path
    
    def get_db_connection(self):
        """Create a new database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    @contextmanager
    def get_db(self):
        """Context manager for database operations"""
        conn = self.get_db_connection()
        try:
            yield conn
        finally:
            conn.close()
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def validate_email(self, email):
        """Basic email validation"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def user_to_dict(self, user):
        """Convert database row to dictionary"""
        return {
            'id': user['id'],
            'name': user['name'],
            'email': user['email']
        }
    
    def get_all_users(self):
        """Get all users"""
        with self.get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, email FROM users")
            users = cursor.fetchall()
            return [self.user_to_dict(user) for user in users]
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        with self.get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,))
            user = cursor.fetchone()
            return self.user_to_dict(user) if user else None
    
    def get_user_by_email(self, email):
        """Get user by email"""
        with self.get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, email FROM users WHERE email = ?", (email,))
            user = cursor.fetchone()
            return self.user_to_dict(user) if user else None
    
    def create_user(self, name, email, password):
        """Create a new user"""
        with self.get_db() as conn:
            cursor = conn.cursor()
            
            # Check if email already exists
            cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
            if cursor.fetchone():
                raise ValueError("Email already exists")
            
            # Hash password and insert user
            hashed_password = self.hash_password(password)
            cursor.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, hashed_password)
            )
            conn.commit()
            
            # Get the created user
            user_id = cursor.lastrowid
            return self.get_user_by_id(user_id)
    
    def update_user(self, user_id, **kwargs):
        """Update user fields"""
        with self.get_db() as conn:
            cursor = conn.cursor()
            
            # Check if user exists
            cursor.execute("SELECT id FROM users WHERE id = ?", (user_id,))
            if not cursor.fetchone():
                raise ValueError("User not found")
            
            # Check if email is being changed and if it already exists
            if 'email' in kwargs:
                cursor.execute("SELECT id FROM users WHERE email = ? AND id != ?", (kwargs['email'], user_id))
                if cursor.fetchone():
                    raise ValueError("Email already exists")
            
            # Build update query
            update_fields = []
            update_values = []
            
            if 'name' in kwargs:
                update_fields.append("name = ?")
                update_values.append(kwargs['name'])
            
            if 'email' in kwargs:
                update_fields.append("email = ?")
                update_values.append(kwargs['email'])
            
            if 'password' in kwargs:
                update_fields.append("password = ?")
                update_values.append(self.hash_password(kwargs['password']))
            
            if not update_fields:
                raise ValueError("No valid fields to update")
            
            # Execute update
            update_values.append(user_id)
            query = f"UPDATE users SET {', '.join(update_fields)} WHERE id = ?"
            cursor.execute(query, update_values)
            conn.commit()
            
            return self.get_user_by_id(user_id)
    
    def delete_user(self, user_id):
        """Delete a user"""
        with self.get_db() as conn:
            cursor = conn.cursor()
            
            # Check if user exists
            cursor.execute("SELECT id FROM users WHERE id = ?", (user_id,))
            if not cursor.fetchone():
                raise ValueError("User not found")
            
            # Delete user
            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
            return True
    
    def search_users(self, name):
        """Search users by name"""
        with self.get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, email FROM users WHERE name LIKE ?",
                (f'%{name.strip()}%',)
            )
            users = cursor.fetchall()
            return [self.user_to_dict(user) for user in users]
    
    def authenticate_user(self, email, password):
        """Authenticate user login"""
        with self.get_db() as conn:
            cursor = conn.cursor()
            hashed_password = self.hash_password(password)
            cursor.execute(
                "SELECT id, name, email FROM users WHERE email = ? AND password = ?",
                (email, hashed_password)
            )
            user = cursor.fetchone()
            return self.user_to_dict(user) if user else None 