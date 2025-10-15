#!/usr/bin/env python3
"""
Database Setup Helper
Initializes tables in an existing empty .accdb file
"""

import os
from services.database_service import DatabaseService
from config import Config

def setup_database():
    """Setup database tables in existing .accdb file"""
    
    print("🗄️ Flask Email Monitor - Database Setup")
    print("=" * 45)
    print(f"📍 Database path: {Config.DATABASE_PATH}")
    
    # Check if database file exists
    if not os.path.exists(Config.DATABASE_PATH):
        print(f"\n❌ Database file not found!")
        print(f"📁 Please create empty .accdb file first at: {Config.DATABASE_PATH}")
        print(f"📖 See CREATE_ACCDB_MANUAL.md for instructions")
        return False
    
    print(f"✅ Database file found ({os.path.getsize(Config.DATABASE_PATH)} bytes)")
    
    try:
        print("\n🔧 Initializing database tables...")
        db_service = DatabaseService()
        db_service.initialize_database()
        
        print("✅ Database setup completed successfully!")
        
        # Verify setup
        print("\n🔍 Verifying database...")
        conn = db_service.get_connection()
        cursor = conn.cursor()
        
        # Count tables
        cursor.execute("""
            SELECT COUNT(*) FROM MSysObjects 
            WHERE Type=1 AND Flags=0
        """)
        table_count = cursor.fetchone()[0]
        
        # Count users
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        
        # Count applications
        cursor.execute("SELECT COUNT(*) FROM applications")
        app_count = cursor.fetchone()[0]
        
        conn.close()
        
        print(f"📋 Tables created: {table_count}")
        print(f"👤 Users created: {user_count}")
        print(f"🏢 Applications: {app_count}")
        
        print(f"\n🎉 Ready to use!")
        print(f"🚀 Run: python app.py")
        print(f"🌐 Login: admin / admin123")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Database setup failed: {str(e)}")
        
        if "driver" in str(e).lower():
            print("\n💡 Microsoft Access Database Engine required!")
            print("   Download: https://www.microsoft.com/en-us/download/details.aspx?id=54920")
        
        return False

if __name__ == "__main__":
    success = setup_database()
    
    if not success:
        print(f"\n📖 For help creating the .accdb file, see:")
        print(f"   CREATE_ACCDB_MANUAL.md")
    
    input("\nPress Enter to exit...")