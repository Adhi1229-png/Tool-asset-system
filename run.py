#!/usr/bin/env python3
"""
Startup script for Tool Asset Monitoring System
This script initializes the database and starts the Flask application.
"""

import sys
import os
from app import init_db, app, DEBUG

def main():
    """Main startup function"""
    print("=" * 60)
    print("🔧 Tool Asset Monitoring System")
    print("=" * 60)
    print()
    
    try:
        # Initialize database
        print("📊 Initializing database...")
        init_db()
        print("✅ Database initialized successfully!")
        print()
        
        # Start the application
        print("🚀 Starting Flask application...")
        print(f"🌐 Web interface: http://localhost:5000")
        print(f"📱 QR Scanner: http://localhost:5000/scan")
        print()
        print("Press Ctrl+C to stop the server")
        print("=" * 60)
        
        # Run the Flask app
        app.run(debug=DEBUG, host='0.0.0.0', port=5000)
        
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down gracefully...")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        print("\nTroubleshooting tips:")
        print("1. Check your MySQL server is running")
        print("2. Verify database credentials in database_config.py")
        print("3. Ensure all dependencies are installed: pip install -r requirements.txt")
        sys.exit(1)

if __name__ == '__main__':
    main()
