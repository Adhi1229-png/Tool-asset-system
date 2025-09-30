# Database Configuration
# Supports both MySQL and PostgreSQL for local and cloud deployment

import os
import pymysql
import psycopg2
from urllib.parse import urlparse

# Get database URL from environment (for cloud deployment)
DATABASE_URL = os.environ.get('DATABASE_URL')

if DATABASE_URL:
    # Cloud deployment - parse DATABASE_URL
    parsed_url = urlparse(DATABASE_URL)
    
    if parsed_url.scheme == 'postgresql':
        # PostgreSQL configuration for cloud
        DB_CONFIG = {
            'host': parsed_url.hostname,
            'port': parsed_url.port or 5432,
            'user': parsed_url.username,
            'password': parsed_url.password,
            'database': parsed_url.path[1:],  # Remove leading slash
        }
        DB_TYPE = 'postgresql'
    else:
        # MySQL configuration for cloud
        DB_CONFIG = {
            'host': parsed_url.hostname,
            'port': parsed_url.port or 3306,
            'user': parsed_url.username,
            'password': parsed_url.password,
            'database': parsed_url.path[1:],  # Remove leading slash
        }
        DB_TYPE = 'mysql'
else:
    # Local development - MySQL configuration
    DB_CONFIG = {
        'host': 'localhost',
        'port': 3306,
        'user': 'root',
        'password': 'root',  # Update this with your MySQL password
        'database': 'tool_assets',
    }
    DB_TYPE = 'mysql'

# Flask Configuration
SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-here-change-in-production')
DEBUG = os.environ.get('FLASK_ENV') != 'production'
