# Flask Email Monitoring Dashboard

A comprehensive email monitoring system built with Flask, designed to fetch, classify, and manage emails from multiple mailboxes with rule-based automation.

## 🎯 Features

- **Email Fetching**: Automated email collection from multiple mailboxes every 15 minutes
- **Smart Classification**: Rule-based email classification (Actionable/Non-Actionable) 
- **Dashboard**: Professional AdminLTE-style interface with real-time statistics
- **Multi-Database Support**: MS Access (.accdb) primary, SQLite (.db) fallback
- **User Management**: 3-tier authentication (Admin/Manager/Operator)
- **Scheduler**: Background email processing with APScheduler
- **Responsive Design**: TailwindCSS + FontAwesome for modern UI

## 🏗️ Architecture

```
Flask Email Monitor/
├── app.py                    # Main Flask application
├── config.py                 # Configuration settings
├── requirements.txt          # Python dependencies
├── services/                 # Business logic layer
│   ├── database_service.py   # Database operations
│   ├── email_service.py      # Email fetching (IMAP)
│   ├── classification_service.py  # Email classification
│   └── scheduler_service.py  # Background scheduler
└── templates/                # Jinja2 HTML templates
    ├── base.html            # Base template
    ├── login.html           # Login page
    └── dashboard.html       # Main dashboard
```

## 🚀 Quick Start

### 1. Clone/Download Project
Download the project files to your local machine.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Database Setup

**Option A: MS Access (Windows - Recommended)**
```bash
# Install ODBC driver
pip install pyodbc

# Create database directory
mkdir C:\email_monitor

# Set environment variables
set DATABASE_PATH=C:\email_monitor\email_monitor.accdb
set USE_ACCESS_DB=True
```

**Option B: SQLite (Cross-platform)**
```bash
# Set environment variables  
set USE_ACCESS_DB=False
```

### 4. Test Database Connection
```bash
python test_db.py
```

### 5. Run Application
```bash
python app.py
```

### 6. Access Dashboard
- URL: http://localhost:5000
- Login: `admin` / `admin123`

## 🗄️ Database Schema

The application creates these tables automatically:

- **`users`** - User management and authentication
- **`applications`** - Applications being monitored
- **`email_fetch_config`** - Email server configurations
- **`email_rules`** - Classification rules and logic
- **`extracted_emails`** - Raw email data storage
- **`email_classified`** - Processed emails with classifications
- **`email_actions`** - Action audit trail

## ⚙️ Configuration

### Environment Variables
```env
DATABASE_PATH=C:\email_monitor\email_monitor.accdb
USE_ACCESS_DB=True
SECRET_KEY=your-secret-key-here
DEBUG=True
EMAIL_FETCH_INTERVAL=15
EMAIL_RETENTION_DAYS=7
```

### Email Servers Supported
- Microsoft Outlook/Exchange
- Gmail (IMAP)
- Custom IMAP servers

## 🔧 Development Setup

### PyCharm Setup
1. Open project in PyCharm
2. Create virtual environment
3. Install requirements: `pip install -r requirements.txt`
4. Configure run configuration for `app.py`
5. Set environment variables in run config

### VS Code Setup  
1. Open project folder
2. Install Python extension
3. Create virtual environment: `python -m venv venv`
4. Activate: `venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Linux/Mac)
5. Install requirements: `pip install -r requirements.txt`

## 📊 Usage

### Dashboard Features
- **Application Cards**: Real-time status of monitored applications
- **Email Statistics**: Actionable vs non-actionable email counts
- **Manual Refresh**: Trigger immediate email processing
- **User Management**: Create and manage user accounts (Admin only)

### Email Processing Workflow
1. **Fetch**: Scheduler fetches emails every 15 minutes
2. **Classify**: Rule engine processes emails for actionability  
3. **Store**: Results saved to database with metadata
4. **Display**: Dashboard shows real-time statistics
5. **Action**: Users can mark emails as resolved/escalated

## 🔒 Security

- **Authentication**: Flask-Login with role-based access
- **Password Hashing**: SHA256 (can be upgraded to bcrypt)
- **Session Management**: Secure session handling
- **Input Validation**: Form validation and sanitization

## 📈 Scalability

### Production Deployment
- Use **Gunicorn** or **uWSGI** for WSGI server
- **Nginx** for reverse proxy and static files
- **SQL Server** or **PostgreSQL** for production database
- **Redis** for session storage and caching

### Performance Optimization
- Database indexing on frequently queried fields
- Email processing batch optimization
- Background task queuing with Celery
- Caching for dashboard statistics

## 🛠️ Customization

### Adding New Email Rules
Modify `services/classification_service.py`:
```python
def _get_default_classification_rules(self):
    return [
        {
            'rule_name': 'Custom Rule',
            'keyword_pattern': 'urgent|critical',
            'rule_logic': 'keyword_match',
            'actionable_criteria': 'contains_keywords',
            'priority_level': 'high'
        }
    ]
```

### Adding New Email Servers
Update `config.py`:
```python
EMAIL_SERVERS = {
    'custom_server': {
        'imap_server': 'mail.yourcompany.com',
        'imap_port': 993,
        'use_ssl': True
    }
}
```

## 🔍 Troubleshooting

### Common Issues
1. **Database connection failed**: Check MS Access driver installation
2. **IMAP connection timeout**: Verify email server settings
3. **Permission denied**: Run as administrator (Windows)
4. **Port 5000 in use**: Change port in `app.py`

### Debug Mode
Set `DEBUG=True` in config for detailed error messages.

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Add tests
5. Submit pull request

## 📞 Support

For issues and questions:
- Check `MS_ACCESS_SETUP.md` for database setup
- Run `test_db.py` to diagnose connection issues
- Review Flask logs for error details

---

**Built with Flask, TailwindCSS, and ❤️**