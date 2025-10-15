#!/usr/bin/env python3
"""
MS Access Database Creation Script
Creates the email_monitor.accdb database with all required tables
"""

import os
import sys
from pathlib import Path
from services.database_service import DatabaseService
from config import Config

def create_access_database():
    """Create MS Access database and initialize with tables"""
    
    print("🗄️ MS Access Database Setup")
    print("=" * 50)
    
    # Check if database directory exists
    db_dir = os.path.dirname(Config.DATABASE_PATH)
    if not os.path.exists(db_dir):
        print(f"📁 Creating database directory: {db_dir}")
        os.makedirs(db_dir, exist_ok=True)
    
    # Check if database file already exists
    if os.path.exists(Config.DATABASE_PATH):
        response = input(f"⚠️  Database {Config.DATABASE_PATH} already exists. Recreate? (y/N): ")
        if response.lower() != 'y':
            print("❌ Database creation cancelled.")
            return False
        
        # Backup existing database
        backup_path = Config.DATABASE_PATH.replace('.accdb', '_backup.accdb')
        try:
            os.rename(Config.DATABASE_PATH, backup_path)
            print(f"📦 Existing database backed up to: {backup_path}")
        except Exception as e:
            print(f"⚠️  Could not backup existing database: {e}")
    
    # Create new database file
    try:
        print(f"🔧 Creating new MS Access database: {Config.DATABASE_PATH}")
        
        # Create empty Access database file
        import pyodbc
        
        # Connection string for creating new database
        conn_str = f"DRIVER={{Microsoft Access Driver (*.mdb, *.accdb)}};DBQ={Config.DATABASE_PATH};FILEDSN=;"
        
        # Create the database file
        conn = pyodbc.connect(conn_str)
        conn.close()
        
        print("✅ Empty database file created successfully")
        
        # Initialize database with tables and data
        print("📋 Creating database tables...")
        db_service = DatabaseService()
        db_service.initialize_database()
        
        print("✅ Database tables created successfully")
        print("👤 Admin user created (username: admin, password: admin123)")
        print("📊 Initial application data added")
        
        # Verify database
        print("\n🔍 Verifying database structure...")
        conn = db_service.get_connection()
        cursor = conn.cursor()
        
        # List all tables
        cursor.execute("""
            SELECT MSysObjects.Name 
            FROM MSysObjects 
            WHERE MSysObjects.Type=1 AND MSysObjects.Flags=0
        """)
        
        tables = [row[0] for row in cursor.fetchall()]
        print(f"📋 Created {len(tables)} tables:")
        for table in sorted(tables):
            print(f"   - {table}")
        
        # Test admin user
        cursor.execute("SELECT username, role FROM users WHERE role = 'admin'")
        admin_users = cursor.fetchall()
        print(f"👥 Admin users: {len(admin_users)}")
        
        # Test applications
        cursor.execute("SELECT COUNT(*) FROM applications")
        app_count = cursor.fetchone()[0]
        print(f"🏢 Applications created: {app_count}")
        
        conn.close()
        
        print(f"\n🎉 MS Access database setup completed successfully!")
        print(f"📍 Database location: {Config.DATABASE_PATH}")
        print(f"💾 Database size: {os.path.getsize(Config.DATABASE_PATH) / 1024:.1f} KB")
        
        return True
        
    except ImportError:
        print("❌ Error: pyodbc not installed")
        print("   Install with: pip install pyodbc")
        return False
        
    except Exception as e:
        error_msg = str(e)
        print(f"❌ Database creation failed: {error_msg}")
        
        if "driver" in error_msg.lower():
            print("\n💡 Microsoft Access Database Engine not found!")
            print("   Download and install from:")
            print("   https://www.microsoft.com/en-us/download/details.aspx?id=54920")
            print("   Make sure to install the version matching your Python (32-bit or 64-bit)")
        
        return False

def test_database():
    """Test database connection and basic operations"""
    print("\n🧪 Testing database connection...")
    
    try:
        db_service = DatabaseService()
        conn = db_service.get_connection()
        
        print("✅ Database connection successful")
        
        # Test authentication
        user = db_service.authenticate_user('admin', 'admin123')
        if user:
            print("✅ Admin authentication successful")
        else:
            print("❌ Admin authentication failed")
        
        # Test dashboard stats
        stats = db_service.get_dashboard_stats()
        print(f"✅ Dashboard stats: {stats['total_applications']} applications")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

if __name__ == "__main__":
    print("MS Access Database Setup for Flask Email Monitor")
    print("=" * 55)
    print(f"Target database: {Config.DATABASE_PATH}")
    print(f"Required driver: Microsoft Access Database Engine\n")
    
    # Create database
    success = create_access_database()
    
    if success:
        # Test database
        test_success = test_database()
        
        if test_success:
            print("\n🎯 Next steps:")
            print("1. Run the Flask application: python app.py")
            print("2. Open browser to: http://localhost:5000")
            print("3. Login with: admin / admin123")
            print("4. Initialize demo data if needed")
        else:
            print("\n⚠️  Database created but tests failed. Check configuration.")
    else:
        print("\n❌ Database setup failed. Please check requirements and try again.")
    
    input("\nPress Enter to exit...")