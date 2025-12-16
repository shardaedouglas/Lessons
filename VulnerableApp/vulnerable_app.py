"""
VULNERABLE FLASK APPLICATION - FOR EDUCATIONAL PURPOSES ONLY
This application contains multiple security vulnerabilities for demonstration.
DO NOT USE IN PRODUCTION!

This application demonstrates common security vulnerabilities that should be fixed:
1. SQL Injection
2. No Input Validation
3. Command Injection
4. Weak Authentication
5. Broken Authorization
6. Insecure Data Handling
7. Information Disclosure
8. Hardcoded Secrets
9. Missing Security Headers
10. Insecure Logging
"""

from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os
import subprocess
import logging
import json
from datetime import datetime, timedelta
import sqlite3

app = Flask(__name__)

# VULNERABILITY: Hardcoded secret key
app.config['SECRET_KEY'] = 'dev-secret-key-12345'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///vulnerable_app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# VULNERABILITY: Hardcoded API keys and secrets
API_KEY = "sk_live_1234567890abcdef"
DATABASE_PASSWORD = "password123"
ADMIN_PASSWORD = "admin123"

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)  # VULNERABILITY: Storing plain text passwords
    role = db.Column(db.String(20), default='user')
    
    def __repr__(self):
        return f'<User {self.username}>'


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# Initialize database
with app.app_context():
    db.create_all()
    # Create admin user if doesn't exist
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            email='admin@example.com',
            password='admin123',  # VULNERABILITY: Plain text password
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()


# ============================================================================
# VULNERABILITY 1: No Input Validation
# ============================================================================

@app.route('/api/users', methods=['POST'])
def create_user():
    """VULNERABLE: No input validation"""
    data = request.json
    # VULNERABILITY: No validation, accepting any input
    user = User(
        username=data.get('username'),
        email=data.get('email'),
        password=data.get('password')  # Storing plain text!
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'User created', 'user': user.username}), 201


@app.route('/api/search', methods=['GET'])
def search():
    """VULNERABLE: No input validation on search"""
    query = request.args.get('q', '')
    # VULNERABILITY: No validation of search query
    users = User.query.filter(User.username.contains(query)).all()
    return jsonify([{'id': u.id, 'username': u.username, 'email': u.email} for u in users])


# ============================================================================
# VULNERABILITY 2: SQL Injection
# ============================================================================

@app.route('/api/user/<user_id>', methods=['GET'])
def get_user(user_id):
    """VULNERABLE: SQL Injection"""
    # VULNERABILITY: Direct string interpolation in SQL query
    conn = sqlite3.connect('vulnerable_app.db')
    cursor = conn.cursor()
    query = f"SELECT * FROM user WHERE id = {user_id}"
    cursor.execute(query)
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return jsonify({'id': result[0], 'username': result[1], 'email': result[2]})
    return jsonify({'error': 'User not found'}), 404


@app.route('/api/users/by-email', methods=['GET'])
def get_user_by_email():
    """VULNERABLE: SQL Injection in email lookup"""
    email = request.args.get('email', '')
    # VULNERABILITY: SQL injection via email parameter
    conn = sqlite3.connect('vulnerable_app.db')
    cursor = conn.cursor()
    query = f"SELECT * FROM user WHERE email = '{email}'"
    cursor.execute(query)
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return jsonify({'id': result[0], 'username': result[1], 'email': result[2]})
    return jsonify({'error': 'User not found'}), 404


# ============================================================================
# VULNERABILITY 3: Command Injection
# ============================================================================

@app.route('/api/files/<filename>', methods=['GET'])
def get_file(filename):
    """VULNERABLE: Command Injection"""
    # VULNERABILITY: Command injection via filename
    import os
    result = os.system(f"cat files/{filename}")
    return jsonify({'status': 'File processed', 'filename': filename})


@app.route('/api/process', methods=['POST'])
def process_file():
    """VULNERABLE: Command Injection in file processing"""
    data = request.json
    filename = data.get('filename', '')
    # VULNERABILITY: No validation, direct command execution
    command = f"process_file.sh {filename}"
    result = subprocess.check_output(command, shell=True)
    return jsonify({'result': result.decode()})


# ============================================================================
# VULNERABILITY 4: Weak Authentication
# ============================================================================

@app.route('/api/login', methods=['POST'])
def login():
    """VULNERABLE: Weak authentication"""
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    # VULNERABILITY: No rate limiting
    # VULNERABILITY: Plain text password comparison
    # VULNERABILITY: Weak password requirements
    user = User.query.filter_by(email=email).first()
    
    if user and user.password == password:  # Plain text comparison!
        session['user_id'] = user.id
        session['username'] = user.username
        session['role'] = user.role
        
        # VULNERABILITY: Logging sensitive information
        logger.info(f"User {user.username} logged in with password {password}")
        
        return jsonify({'message': 'Login successful', 'user': user.username})
    
    # VULNERABILITY: Information disclosure - reveals if user exists
    return jsonify({'error': f'User with email {email} not found or incorrect password'}), 401


@app.route('/api/register', methods=['POST'])
def register():
    """VULNERABLE: Weak registration"""
    data = request.json
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    
    # VULNERABILITY: No password strength requirements
    # VULNERABILITY: Storing plain text passwords
    user = User(username=username, email=email, password=password)
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'message': 'User registered', 'user': username}), 201


# ============================================================================
# VULNERABILITY 5: Broken Authorization
# ============================================================================

@app.route('/api/admin/users', methods=['GET'])
def list_all_users():
    """VULNERABLE: Broken access control"""
    # VULNERABILITY: Only checking if user is logged in, not if admin
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    # VULNERABILITY: No role check!
    users = User.query.all()
    return jsonify([{
        'id': u.id,
        'username': u.username,
        'email': u.email,
        'password': u.password  # VULNERABILITY: Exposing passwords!
    } for u in users])


@app.route('/api/users/<user_id>', methods=['DELETE'])
def delete_user(user_id):
    """VULNERABLE: Broken authorization - users can delete other users"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    # VULNERABILITY: No check if user owns the account or is admin
    user = User.query.get(user_id)
    if user:
        db.session.delete(user)
        db.session.commit()
        return jsonify({'message': 'User deleted'})
    return jsonify({'error': 'User not found'}), 404


@app.route('/api/users/<user_id>/password', methods=['PUT'])
def change_password(user_id):
    """VULNERABLE: Broken authorization - anyone can change any password"""
    data = request.json
    new_password = data.get('password')
    
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    # VULNERABILITY: No check if user_id matches session or is admin
    user = User.query.get(user_id)
    if user:
        user.password = new_password  # VULNERABILITY: Plain text storage
        db.session.commit()
        return jsonify({'message': 'Password changed'})
    return jsonify({'error': 'User not found'}), 404


# ============================================================================
# VULNERABILITY 6: Insecure Data Handling
# ============================================================================

@app.route('/api/posts', methods=['POST'])
def create_post():
    """VULNERABLE: Insecure data handling"""
    data = request.json
    
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    # VULNERABILITY: No validation, no sanitization
    # VULNERABILITY: Storing sensitive data without encryption
    post = Post(
        title=data.get('title'),
        content=data.get('content'),
        user_id=session['user_id']
    )
    db.session.add(post)
    db.session.commit()
    
    # VULNERABILITY: Logging user data
    logger.info(f"Post created: {data}")
    
    return jsonify({'message': 'Post created', 'post_id': post.id}), 201


@app.route('/api/users/<user_id>/profile', methods=['GET'])
def get_profile(user_id):
    """VULNERABLE: Exposing sensitive data"""
    user = User.query.get(user_id)
    if user:
        # VULNERABILITY: Exposing password hash (should be hidden)
        # VULNERABILITY: No access control
        return jsonify({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'password': user.password,  # Exposing password!
            'role': user.role
        })
    return jsonify({'error': 'User not found'}), 404


# ============================================================================
# VULNERABILITY 7: Information Disclosure in Errors
# ============================================================================

@app.route('/api/debug/user/<user_id>', methods=['GET'])
def debug_user(user_id):
    """VULNERABLE: Information disclosure"""
    try:
        user = User.query.get(user_id)
        if not user:
            raise Exception(f"Database connection failed for user_id {user_id}. Stack trace: ...")
        
        # VULNERABILITY: Exposing internal details
        return jsonify({
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            },
            'database_info': {
                'connection': 'sqlite:///vulnerable_app.db',
                'table': 'user',
                'schema': str(User.__table__.columns)
            }
        })
    except Exception as e:
        # VULNERABILITY: Exposing stack traces and internal errors
        return jsonify({
            'error': str(e),
            'traceback': repr(e),
            'type': type(e).__name__
        }), 500


@app.route('/api/files/read', methods=['POST'])
def read_file():
    """VULNERABLE: Path traversal and information disclosure"""
    data = request.json
    filepath = data.get('filepath', '')
    
    # VULNERABILITY: Path traversal - no validation
    # VULNERABILITY: Information disclosure in errors
    try:
        with open(filepath, 'r') as f:
            content = f.read()
        return jsonify({'content': content})
    except Exception as e:
        # VULNERABILITY: Exposing file system paths
        return jsonify({
            'error': f'Failed to read file: {str(e)}',
            'filepath': filepath,
            'current_directory': os.getcwd(),
            'traceback': repr(e)
        }), 500


# ============================================================================
# VULNERABILITY 8: Missing Security Headers
# ============================================================================

@app.route('/')
def index():
    """Home page - no security headers configured"""
    return render_template('index.html')


@app.route('/login')
def login_page():
    """Login page"""
    return render_template('login.html')


@app.route('/admin')
def admin_page():
    """Admin page - no authorization check"""
    return render_template('admin.html')


# ============================================================================
# VULNERABILITY 9: Insecure Session Management
# ============================================================================

@app.route('/api/session', methods=['GET'])
def get_session():
    """VULNERABLE: Exposing session data"""
    # VULNERABILITY: No session timeout
    # VULNERABILITY: Session data exposed
    return jsonify({
        'session_id': session.get('user_id'),
        'session_data': dict(session),
        'session_permanent': session.permanent
    })


# ============================================================================
# VULNERABILITY 10: SSRF (Server-Side Request Forgery)
# ============================================================================

@app.route('/api/fetch', methods=['POST'])
def fetch_url():
    """VULNERABLE: SSRF"""
    import urllib.request
    data = request.json
    url = data.get('url', '')
    
    # VULNERABILITY: No URL validation, can request internal resources
    try:
        response = urllib.request.urlopen(url)
        content = response.read().decode('utf-8')
        return jsonify({'content': content, 'url': url})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# VULNERABILITY 11: XSS (Cross-Site Scripting) - in templates
# ============================================================================

@app.route('/api/posts/<post_id>', methods=['GET'])
def get_post(post_id):
    """Return post data - may be vulnerable to XSS when rendered"""
    post = Post.query.get(post_id)
    if post:
        return jsonify({
            'id': post.id,
            'title': post.title,
            'content': post.content,  # VULNERABILITY: No sanitization
            'user_id': post.user_id
        })
    return jsonify({'error': 'Post not found'}), 404


@app.route('/logout', methods=['POST'])
def logout():
    """Logout - insecure session clearing"""
    # VULNERABILITY: Not properly clearing session
    session.pop('user_id', None)
    return jsonify({'message': 'Logged out'})


if __name__ == '__main__':
    print("=" * 80)
    print("WARNING: This application contains multiple security vulnerabilities!")
    print("DO NOT use in production. This is for educational purposes only.")
    print("=" * 80)
    app.run(debug=True, host='0.0.0.0', port=5000)
