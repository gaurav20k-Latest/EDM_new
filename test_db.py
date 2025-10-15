#!/usr/bin/env python3
"""
Database Connection Test Script
Tests both MS Access and SQLite database connections
"""

import os
import sys
from services.database_service import DatabaseService
from config import Config

def test_database_connection():
    """Test database connection and display information"""
    print("=" * 60)
    print("📊 EMAIL MONITOR - DATABASE CONNECTION TEST")
    print("=" * 60)
    
    # Display configuration
    print(f"🔧 Configuration:")
    print(f"   DATABASE_PATH: {Config.DATABASE_PATH}")
    print(f"   USE_ACCESS_DB: {Config.USE_ACCESS_DB}")
    print(f"   File exists: {os.path.exists(Config.DATABASE_PATH)}")
    print()
    
    # Test database service
    try:
        print("🔄 Initializing database service...")
        db = DatabaseService()
        
        print(f"   Database type: {'MS Access (.accdb)' if not db.use_sqlite else 'SQLite (.db)'}")
        print(f"   Connection string: {db.connection_string}")
        print()
        
        print("🔗 Testing connection...")
        conn = db.get_connection()
        
        print("✅ Connection successful!")
        
        # Test basic operations
        cursor = conn.cursor()
        
        # Check if tables exist
        if db.use_sqlite:
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        else:
            cursor.execute("SELECT MSysObjects.Name FROM MSysObjects WHERE MSysObjects.Type=1 AND MSysObjects.Flags=0")
        
        tables = cursor.fetchall()
        print(f"📋 Found {len(tables)} tables in database")
        
        if tables:
            print("   Tables:")
            for table in tables:
                table_name = table[0] if db.use_sqlite else table[0]
                print(f"   - {table_name}")
        
        conn.close()
        print()
        print("🎉 Database connection test completed successfully!")
        
    except Exception as e:
        print(f"❌ Database connection failed!")
        print(f"   Error: {str(e)}")
        print()
        print("💡 Troubleshooting tips:")
        
        if "pyodbc" in str(e):
            print("   - Install pyodbc: pip install pyodbc")
            print("   - Install Microsoft Access Database Engine")
        elif "Driver" in str(e):
            print("   - Install Microsoft Access Database Engine Redistributable")
            print("   - Ensure 32/64-bit compatibility with Python")
        elif "does not exist" in str(e):
            print("   - Check if database file path exists")
            print("   - Create directory: mkdir C:\\email_monitor")
        else:
            print(f"   - Check database permissions")
            print(f"   - Verify database file is not locked")
            print(f"   - Consider switching to SQLite (set USE_ACCESS_DB=False)")
        
        return False
    
    return True

def create_directory():
    """Create database directory if it doesn't exist"""
    db_dir = os.path.dirname(Config.DATABASE_PATH)
    if not os.path.exists(db_dir):
        try:
            os.makedirs(db_dir)
            print(f"📁 Created directory: {db_dir}")
        except Exception as e:
            print(f"❌ Failed to create directory {db_dir}: {e}")
            return False
    return True

if __name__ == "__main__":
    print("\n🚀 Starting database connection test...\n")
    
    # Create directory if needed
    if not create_directory():
        sys.exit(1)
    
    # Test connection
    success = test_database_connection()
    
    if success:
        print("\n✅ All tests passed! Database is ready for use.")
        sys.exit(0)
    else:
        print("\n❌ Database setup needs attention. Check the troubleshooting tips above.")
        sys.exit(1)