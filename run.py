#!/usr/bin/env python3
"""
Flask Email Monitor - Main Entry Point
Simple runner script for the Flask application
"""

import os
import sys
from app import app

if __name__ == '__main__':
    # Set default environment variables if not set
    os.environ.setdefault('FLASK_ENV', 'development')
    os.environ.setdefault('DEBUG', 'True')
    
    print("🚀 Starting Flask Email Monitor...")
    print(f"   Environment: {os.environ.get('FLASK_ENV', 'development')}")
    print(f"   Debug Mode: {os.environ.get('DEBUG', 'False')}")
    print(f"   Database: {'MS Access' if os.environ.get('USE_ACCESS_DB', 'True') == 'True' else 'SQLite'}")
    print(f"   URL: http://localhost:5000")
    print(f"   Login: admin / admin123")
    print()
    
    try:
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=os.environ.get('DEBUG', 'True').lower() == 'true'
        )
    except KeyboardInterrupt:
        print("\n👋 Shutting down Flask Email Monitor...")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        sys.exit(1)