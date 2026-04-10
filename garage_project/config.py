# Database Configuration
import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'your_super_secret_key')
    # Use environment variables for production (Render), default to localhost for development
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_USER = os.environ.get('DB_USER', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
    DB_NAME = os.environ.get('DB_NAME', 'garage_db')
