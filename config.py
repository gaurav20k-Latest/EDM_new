import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here-change-in-production'
    
    # Database Configuration - MS Access Primary
    DATABASE_PATH = os.environ.get('DATABASE_PATH') or r'C:\email_monitor\email_monitor.accdb'
    USE_ACCESS_DB = True  # Always use MS Access by default
    
    # Email Configuration
    EMAIL_FETCH_INTERVAL = 15  # minutes
    EMAIL_RETENTION_DAYS = 7   # days
    
    # Scheduler Configuration
    SCHEDULER_API_ENABLED = True
    
    # Session Configuration
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    
    # Application Configuration
    DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    # Email Server Configuration (for fetching)
    EMAIL_SERVERS = {
        'outlook': {
            'imap_server': 'outlook.office365.com',
            'imap_port': 993,
            'use_ssl': True
        },
        'gmail': {
            'imap_server': 'imap.gmail.com',
            'imap_port': 993,
            'use_ssl': True
        },
        'exchange': {
            'imap_server': 'mail.company.com',
            'imap_port': 993,
            'use_ssl': True
        }
    }
    
    # AWS Bedrock Configuration (Future)
    AWS_REGION = 'us-east-1'
    BEDROCK_MODEL_ID = 'anthropic.claude-v2'
    
    # Logging Configuration
    LOG_LEVEL = 'INFO'
    LOG_FILE = 'logs/email_monitor.log'