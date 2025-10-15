# 🚀 Flask Email Monitor - Complete Setup Guide

## 📋 Prerequisites

### Windows (Recommended)
1. **Python 3.8+** installed
2. **Microsoft Access Database Engine** (required for .accdb support)
   - Download: https://www.microsoft.com/en-us/download/details.aspx?id=54920
   - Install the version matching your Python (32-bit or 64-bit)
3. **Git** (optional, for version control)

### Linux/Mac
- Python 3.8+
- The project will create SQLite fallback if Access drivers unavailable

## 🔧 Installation Steps

### 1. Download Project
```bash
# Option A: Clone from GitHub (if available)
git clone https://github.com/yourusername/flask-email-monitor.git
cd flask-email-monitor

# Option B: Extract downloaded ZIP file
unzip flask-email-monitor.zip
cd flask-email-monitor
```

### 2. Create Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Create MS Access Database
```bash
# Run database creation script
python create_access_db.py
```

**Expected output:**
```
🗄️ MS Access Database Setup
📁 Creating database directory: C:\email_monitor
🔧 Creating new MS Access database: C:\email_monitor\email_monitor.accdb
✅ Database tables created successfully
👤 Admin user created (username: admin, password: admin123)
🎉 MS Access database setup completed successfully!
```

### 5. Test Database Connection
```bash
python test_db.py
```

### 6. Run Application
```bash
# Option A: Use main app
python app.py

# Option B: Use runner script
python run.py
```

### 7. Access Dashboard
- **URL**: http://localhost:5000
- **Username**: admin
- **Password**: admin123

## 🗄️ Database Configuration

### MS Access Database Structure
The application creates `C:\email_monitor\email_monitor.accdb` with these tables:

| Table Name | Purpose |
|------------|---------|
| `users` | User authentication and roles |
| `applications` | Applications being monitored |
| `email_fetch_config` | Email server configurations |
| `email_rules` | Classification rules |
| `extracted_emails` | Raw email data |
| `email_classified` | Processed emails |
| `email_actions` | Action audit trail |

### Database Location
- **Default**: `C:\email_monitor\email_monitor.accdb`
- **Customize**: Edit `config.py` or set environment variable:
  ```bash
  set DATABASE_PATH=D:\MyProject\email_monitor.accdb
  ```

## 🎯 Initial Setup & Demo Data

### 1. Login to Dashboard
- Navigate to http://localhost:5000
- Login with admin/admin123

### 2. Initialize Demo Data
- Click "Initialize Demo Data" button on empty dashboard
- Creates 15 sample applications with mock email data

### 3. Explore Features
- **Dashboard**: Overview of all applications
- **Applications**: Detailed application list
- **Email Management**: Email processing interface
- **User Management**: Create and manage users (Admin only)

## ⚙️ Configuration Options

### Environment Variables
Create `.env` file in project root:
```env
DATABASE_PATH=C:\email_monitor\email_monitor.accdb
SECRET_KEY=your-secure-secret-key-here
DEBUG=True
EMAIL_FETCH_INTERVAL=15
EMAIL_RETENTION_DAYS=7
```

### Email Server Configuration
Edit `config.py` to add your email servers:
```python
EMAIL_SERVERS = {
    'your_server': {
        'imap_server': 'mail.yourcompany.com',
        'imap_port': 993,
        'use_ssl': True
    }
}
```

## 👥 User Management

### Default Roles
- **Admin**: Full access to all features
- **Manager**: Can manage emails and view users
- **Operator**: Can view dashboard and emails

### Creating Users
1. Login as admin
2. Navigate to "User Management"
3. Click "Create User"
4. Assign appropriate role

## 📊 Email Processing

### Automatic Processing
- Runs every 15 minutes (configurable)
- Fetches emails from configured mailboxes
- Classifies as Actionable/Non-Actionable
- Updates dashboard statistics

### Manual Processing
- Click "Refresh" button on dashboard
- Triggers immediate email fetch and classification

### Email Classification Rules
Rules are configured in the database. Default rules include:
- **Critical Keywords**: error, failure, critical
- **High Memory**: memory usage > 90%
- **Performance**: slow, timeout, degradation
- **Time-based**: status "in progress" > 70 minutes

## 🔧 Development Setup

### PyCharm Configuration
1. **Open Project**: File → Open → Select project folder
2. **Interpreter**: File → Settings → Project → Python Interpreter
3. **Add Interpreter**: Virtual Environment → Existing → Select `venv\Scripts\python.exe`
4. **Run Configuration**: 
   - Script path: `app.py`
   - Working directory: project root
   - Environment variables: `DEBUG=True`

### VS Code Configuration
1. **Open Folder**: File → Open Folder
2. **Python Interpreter**: Ctrl+Shift+P → "Python: Select Interpreter"
3. **Select**: `.\venv\Scripts\python.exe`
4. **Debug Configuration**: Create `.vscode/launch.json`:
   ```json
   {
       "version": "0.2.0",
       "configurations": [
           {
               "name": "Flask Email Monitor",
               "type": "python",
               "request": "launch",
               "program": "app.py",
               "env": {"DEBUG": "True"},
               "console": "integratedTerminal"
           }
       ]
   }
   ```

## 🐛 Troubleshooting

### Common Issues

**1. "Driver not found" error**
```
Solution: Install Microsoft Access Database Engine
Download: https://www.microsoft.com/en-us/download/details.aspx?id=54920
```

**2. "Database locked" error**
```
Solution: Close Microsoft Access if open, delete .ldb files
```

**3. "Permission denied" creating database**
```
Solution: Run as Administrator, or change database path:
set DATABASE_PATH=C:\Users\%USERNAME%\email_monitor.accdb
```

**4. pyodbc import error**
```
Solution: Install pyodbc
pip install pyodbc
```

**5. Port 5000 already in use**
```
Solution: Change port in app.py:
app.run(host='0.0.0.0', port=8080)
```

### Debug Mode
Set `DEBUG=True` in config for detailed error messages and auto-reload.

### Database Issues
1. **Test connection**: Run `python test_db.py`
2. **Recreate database**: Run `python create_access_db.py`
3. **Check logs**: Look for error messages in console output

## 📈 Production Deployment

### Requirements
- **Windows Server** with IIS or Apache
- **MS Access Database Engine** installed on server
- **Python 3.8+** with virtual environment
- **Reverse proxy** (nginx/Apache) for security

### Deployment Steps
1. **Install dependencies** on server
2. **Create production database** in secure location
3. **Configure environment variables** with production values
4. **Set up WSGI server** (gunicorn for Linux, waitress for Windows)
5. **Configure reverse proxy** with SSL

### Security Considerations
- Change default admin password
- Use strong SECRET_KEY
- Enable HTTPS
- Regular database backups
- Monitor log files

## 📚 Additional Resources

- **MS Access Setup**: See `MS_ACCESS_SETUP.md`
- **GitHub Setup**: See `GITHUB_SETUP.md`
- **Database Schema**: Run `python test_db.py` for table list
- **API Documentation**: Available at `/api/` endpoints

## 🆘 Support

If you encounter issues:
1. Check this guide first
2. Run diagnostic scripts (`test_db.py`, `create_access_db.py`)
3. Review error logs
4. Check database permissions
5. Verify Access Database Engine installation

**Happy monitoring!** 📊✨