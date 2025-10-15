# MS Access Database Setup Guide

This Flask Email Monitor is designed to work with **MS Access (.accdb)** database. Here's how to set it up properly:

## 🗄️ Database Requirements

### Primary: MS Access (.accdb)
- **File Extension**: `.accdb` (Access 2007+ format)
- **Location**: `C:\email_monitor\email_monitor.accdb`
- **Driver**: Microsoft Access Driver (*.mdb, *.accdb)

### Fallback: SQLite (.db)
- Used automatically if MS Access is not available
- File Extension: `.db`
- No additional drivers needed

## 💻 Windows Setup (Recommended)

### Step 1: Install Microsoft Access Database Engine
Download and install the **Microsoft Access Database Engine Redistributable**:
- [64-bit version](https://www.microsoft.com/en-us/download/details.aspx?id=54920)
- [32-bit version](https://www.microsoft.com/en-us/download/details.aspx?id=13255)

**Note**: Choose the version that matches your Python installation (32-bit or 64-bit).

### Step 2: Install Python ODBC Driver
```bash
pip install pyodbc
```

### Step 3: Create Database Directory
```bash
mkdir C:\email_monitor
```

### Step 4: Configure Environment Variables
Create a `.env` file in your project root:
```env
DATABASE_PATH=C:\email_monitor\email_monitor.accdb
USE_ACCESS_DB=True
SECRET_KEY=your-secret-key-here
DEBUG=True
```

## 📁 Database Structure

The application will automatically create these tables in your Access database:

### Core Tables:
- **`users`** - User management (Admin/Manager/Operator roles)
- **`applications`** - Application monitoring list
- **`email_fetch_config`** - Email server configurations
- **`email_rules`** - Classification rules
- **`extracted_emails`** - Raw email data
- **`email_classified`** - Classified emails with actions
- **`email_actions`** - Action audit trail

## 🔧 PyCharm Configuration

### Method 1: Environment Variables
1. **Run → Edit Configurations**
2. **Environment variables** section
3. Add:
   ```
   DATABASE_PATH=C:\email_monitor\email_monitor.accdb
   USE_ACCESS_DB=True
   ```

### Method 2: Update config.py
```python
class Config:
    # Database Configuration  
    DATABASE_PATH = r'C:\email_monitor\email_monitor.accdb'
    USE_ACCESS_DB = True  # Set to True for Access, False for SQLite
```

## 🐧 Linux/Mac Alternative

If you're on Linux/Mac and need Access compatibility:

### Option 1: Use MDB Tools (Linux)
```bash
sudo apt-get install mdb-tools unixodbc-dev
pip install pypyodbc
```

### Option 2: Use SQLite (Recommended for cross-platform)
Set in `.env` or `config.py`:
```python
USE_ACCESS_DB = False  # This will use SQLite with same table structure
```

## 🧪 Testing Database Connection

Create a test script `test_db.py`:
```python
from services.database_service import DatabaseService

# Test database connection
db = DatabaseService()
try:
    conn = db.get_connection()
    print(f"✅ Database connected successfully!")
    print(f"   Database type: {'MS Access' if not db.use_sqlite else 'SQLite'}")
    print(f"   Connection string: {db.connection_string}")
    conn.close()
except Exception as e:
    print(f"❌ Database connection failed: {e}")
```

Run with: `python test_db.py`

## 📊 Access Database Management

### Viewing Data in MS Access:
1. Open `C:\email_monitor\email_monitor.accdb` in Microsoft Access
2. View tables and data directly
3. Create queries and reports as needed

### Backup Strategy:
```bash
# PowerShell backup script
Copy-Item "C:\email_monitor\email_monitor.accdb" "C:\email_monitor\backups\email_monitor_$(Get-Date -Format 'yyyyMMdd_HHmmss').accdb"
```

## 🔍 Troubleshooting

### Common Issues:

1. **"Driver not found" error**:
   - Install Microsoft Access Database Engine
   - Ensure 32/64-bit compatibility

2. **"Database locked" error**:
   - Close Microsoft Access if it's open
   - Check for `.ldb` lock files

3. **Permission denied**:
   - Run as Administrator
   - Check folder permissions on `C:\email_monitor\`

4. **Python architecture mismatch**:
   - Ensure Python (32/64-bit) matches Access driver

### Quick Switch to SQLite:
If Access setup fails, you can quickly switch:
```python
# In config.py
USE_ACCESS_DB = False
```

## 🚀 Production Deployment

For production on Windows Server:
1. Install Access Database Engine on server
2. Set proper file permissions
3. Consider using SQL Server for better performance
4. Implement proper backup procedures

## 📋 File Checklist

- [ ] Microsoft Access Database Engine installed
- [ ] `pyodbc` Python package installed  
- [ ] `C:\email_monitor\` directory created
- [ ] Environment variables configured
- [ ] Database connection tested
- [ ] Application running successfully

The application will automatically create the `.accdb` file and all necessary tables on first run!