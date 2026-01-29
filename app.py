from flask import Flask, request, jsonify
from flask_cors import CORS
from models import db, User, Comment
from werkzeug.security import generate_password_hash, check_password_hash
import smtplib
from email.mime.text import MIMEText
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

CORS(app)
db.init_app(app)

# Dummy email configuration (Replace with real ones or env vars)
SMTP_SERVER = "smtp.example.com"
SMTP_PORT = 587
SMTP_USER = "your_email@example.com"
SMTP_PASSWORD = "your_password"
ADMIN_EMAIL = "admin@example.com"

# Setup DB
with app.app_context():
    db.create_all()

def send_notification_email(user_email, comment_content):
    # This is a placeholder. In production, use async task or valid credentials
    print(f"--- EMAIL SIMULATION ---\nTo: {ADMIN_EMAIL}\nFrom: System\nSubject: New Comment from {user_email}\nBody: {comment_content}\n-----------------------")
    # Real implementation commented out to avoid crashing without creds
    # msg = MIMEText(f"User {user_email} commented: {comment_content}")
    # msg['Subject'] = 'New Comment Received'
    # msg['From'] = SMTP_USER
    # msg['To'] = ADMIN_EMAIL
    # with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
    #     server.starttls()
    #     server.login(SMTP_USER, SMTP_PASSWORD)
    #     server.send_message(msg)

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Email already registered'}), 400
    
    hashed_password = generate_password_hash(data['password'])
    new_user = User(email=data['email'], password_hash=hashed_password)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({'message': 'User created successfully'}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()
    if user and check_password_hash(user.password_hash, data['password']):
        return jsonify({'message': 'Login successful', 'user_id': user.id, 'email': user.email}), 200
    return jsonify({'message': 'Invalid credentials'}), 401

@app.route('/api/comments', methods=['GET', 'POST'])
def handle_comments():
    if request.method == 'POST':
        data = request.get_json()
        user_id = data.get('user_id')
        content = data.get('content')
        
        if not user_id or not content:
            return jsonify({'message': 'Missing data'}), 400
            
        new_comment = Comment(user_id=user_id, content=content)
        db.session.add(new_comment)
        db.session.commit()
        
        # Fetch user email for notification
        user = User.query.get(user_id)
        if user:
            send_notification_email(user.email, content)
            
        return jsonify({'message': 'Comment added'}), 201
        
    comments = Comment.query.order_by(Comment.created_at.desc()).all()
    return jsonify([c.to_dict() for c in comments]), 200

@app.route('/api/cars', methods=['GET'])
def get_cars():
    # Mock data for cars
    cars = [
        {
            "id": 1,
            "image": "https://images.unsplash.com/photo-1583121274602-3e2820c69888?ixlib=rb-1.2.1&auto=format&fit=crop&w=800&q=80",
            "title": "Ferrari 488 Spider",
            "description": "Red standard Ferrari 488 Spider.",
            "price": "$280,000"
        },
        {
            "id": 2,
            "image": "https://images.unsplash.com/photo-1605559424843-9e4c228bf1c2?ixlib=rb-1.2.1&auto=format&fit=crop&w=800&q=80",
            "title": "Mercedes-Benz G-Class",
            "description": "Luxury SUV with off-road capability.",
            "price": "$150,000"
        },
        {
            "id": 3,
            "image": "https://images.unsplash.com/photo-1503376763036-066120622c74?ixlib=rb-1.2.1&auto=format&fit=crop&w=800&q=80",
            "title": "Porsche 911 Carrera",
            "description": "Classic sports car design and performance.",
            "price": "$120,000"
        }
    ]
    return jsonify(cars)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
