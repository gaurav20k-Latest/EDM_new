import pyodbc
import hashlib
import logging
from datetime import datetime, timedelta
from config import Config
import os

class DatabaseService:
    """Service for database operations using MS Access"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.use_sqlite = False  # Always use MS Access
        self.connection_string = self._get_connection_string()
        
        # Ensure database directory exists
        self._ensure_database_directory()
    
    def _ensure_database_directory(self):
        """Create database directory if it doesn't exist"""
        db_dir = os.path.dirname(Config.DATABASE_PATH)
        if not os.path.exists(db_dir):
            try:
                os.makedirs(db_dir, exist_ok=True)
                self.logger.info(f"Created database directory: {db_dir}")
            except Exception as e:
                self.logger.error(f"Failed to create directory {db_dir}: {e}")
    
    def _get_connection_string(self):
        """Generate MS Access connection string"""
        return f"DRIVER={{Microsoft Access Driver (*.mdb, *.accdb)}};DBQ={Config.DATABASE_PATH};"
    
    def get_connection(self):
        """Get MS Access database connection"""
        try:
            return pyodbc.connect(self.connection_string)
        except Exception as e:
            self.logger.error(f"MS Access connection error: {str(e)}")
            error_msg = f"Failed to connect to MS Access database: {str(e)}"
            
            if "driver" in str(e).lower():
                error_msg += "\n\nPlease install Microsoft Access Database Engine:"
                error_msg += "\n- Download: https://www.microsoft.com/en-us/download/details.aspx?id=54920"
                error_msg += "\n- Install the version matching your Python (32-bit or 64-bit)"
                
            raise ConnectionError(error_msg)
    
    def initialize_database(self):
        """Initialize database tables"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Create tables
            self._create_tables(cursor)
            
            # Insert initial admin user
            self._create_admin_user(cursor)
            
            # Insert demo data if no applications exist
            self._create_initial_data(cursor)
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            self.logger.error(f"Database initialization error: {str(e)}")
            raise
    
    def _create_tables(self, cursor):
        """Create all required tables for MS Access"""
        
        # Check if tables exist first
        existing_tables = self._get_existing_tables(cursor)
        
        # Users table
        if 'users' not in existing_tables:
            cursor.execute('''
                CREATE TABLE users (
                    user_id AUTOINCREMENT PRIMARY KEY,
                    username TEXT(50) NOT NULL,
                    password TEXT(255) NOT NULL,
                    role TEXT(20) NOT NULL,
                    email TEXT(100),
                    created_at DATETIME DEFAULT Now(),
                    is_active YESNO DEFAULT True
                )
            ''')
            
            # Create unique index for username
            try:
                cursor.execute('CREATE UNIQUE INDEX idx_username ON users (username)')
            except:
                pass  # Index might already exist
        
        # Applications table
        if 'applications' not in existing_tables:
            cursor.execute('''
                CREATE TABLE applications (
                    app_id AUTOINCREMENT PRIMARY KEY,
                    app_name TEXT(100) NOT NULL,
                    description TEXT(255),
                    status TEXT(20) DEFAULT 'active',
                    created_at DATETIME DEFAULT Now()
                )
            ''')
        
        # Email fetch configuration table
        if 'email_fetch_config' not in existing_tables:
            cursor.execute('''
                CREATE TABLE email_fetch_config (
                    config_id AUTOINCREMENT PRIMARY KEY,
                    sender_email TEXT(100) NOT NULL,
                    subject_pattern TEXT(255),
                    rule_type TEXT(50),
                    app_id LONG,
                    server_type TEXT(50) DEFAULT 'outlook',
                    username TEXT(100),
                    password TEXT(255),
                    is_active YESNO DEFAULT True,
                    created_at DATETIME DEFAULT Now()
                )
            ''')
        
        # Email rules table
        if 'email_rules' not in existing_tables:
            cursor.execute('''
                CREATE TABLE email_rules (
                    rule_id AUTOINCREMENT PRIMARY KEY,
                    rule_name TEXT(100) NOT NULL,
                    keyword_pattern TEXT(500),
                    rule_logic TEXT(100),
                    actionable_criteria TEXT(255),
                    priority_level TEXT(20) DEFAULT 'medium',
                    app_id LONG,
                    is_active YESNO DEFAULT True,
                    created_at DATETIME DEFAULT Now()
                )
            ''')
        
        # Extracted emails table
        if 'extracted_emails' not in existing_tables:
            cursor.execute('''
                CREATE TABLE extracted_emails (
                    email_id AUTOINCREMENT PRIMARY KEY,
                    sender TEXT(100) NOT NULL,
                    recipient TEXT(100),
                    subject TEXT(255),
                    body MEMO,
                    received_time DATETIME,
                    extracted_at DATETIME DEFAULT Now(),
                    app_id LONG,
                    config_id LONG,
                    message_id TEXT(255)
                )
            ''')
            
            # Create index for message_id
            try:
                cursor.execute('CREATE UNIQUE INDEX idx_message_id ON extracted_emails (message_id)')
            except:
                pass
        
        # Classified emails table
        if 'email_classified' not in existing_tables:
            cursor.execute('''
                CREATE TABLE email_classified (
                    classified_id AUTOINCREMENT PRIMARY KEY,
                    email_id LONG NOT NULL,
                    is_actionable YESNO NOT NULL,
                    priority TEXT(20) DEFAULT 'medium',
                    classification_reason TEXT(500),
                    rule_id LONG,
                    status TEXT(20) DEFAULT 'pending',
                    assigned_to TEXT(50),
                    action_taken TEXT(100),
                    action_notes MEMO,
                    action_timestamp DATETIME,
                    classified_at DATETIME DEFAULT Now()
                )
            ''')
        
        # Email actions log table
        if 'email_actions' not in existing_tables:
            cursor.execute('''
                CREATE TABLE email_actions (
                    action_id AUTOINCREMENT PRIMARY KEY,
                    email_id LONG NOT NULL,
                    action_type TEXT(50) NOT NULL,
                    performed_by TEXT(50) NOT NULL,
                    notes MEMO,
                    performed_at DATETIME DEFAULT Now()
                )
            ''')
    
    def _get_existing_tables(self, cursor):
        """Get list of existing tables in MS Access database"""
        try:
            cursor.execute("""
                SELECT MSysObjects.Name 
                FROM MSysObjects 
                WHERE MSysObjects.Type=1 AND MSysObjects.Flags=0
            """)
            tables = [row[0] for row in cursor.fetchall()]
            return tables
        except:
            # If we can't query system tables, assume no tables exist
            return []
    
    def _create_admin_user(self, cursor):
        """Create default admin user"""
        try:
            # Check if admin user already exists
            cursor.execute("SELECT COUNT(*) FROM users WHERE username = ?", ('admin',))
            if cursor.fetchone()[0] > 0:
                return  # Admin user already exists
            
            password_hash = hashlib.sha256('admin123'.encode()).hexdigest()
            
            cursor.execute("""
                INSERT INTO users (username, password, role, email, is_active)
                VALUES (?, ?, ?, ?, ?)
            """, ('admin', password_hash, 'admin', 'admin@emailmonitor.com', True))
            
            self.logger.info("Admin user created successfully")
        except Exception as e:
            self.logger.error(f"Failed to create admin user: {e}")
            # Don't raise exception, let the app continue
    
    def _create_initial_data(self, cursor):
        """Create initial demo applications"""
        applications = [
            ('SystemOne', 'Core system monitoring'),
            ('Billing Center', 'Billing system alerts'),
            ('EDM', 'Electronic Document Management'),
            ('ABLE', 'Application Business Logic Engine'),
            ('ARDIS', 'Advanced Reporting Data Intelligence System')
        ]
        
        for app_name, description in applications:
            try:
                # Check if application already exists
                cursor.execute("SELECT COUNT(*) FROM applications WHERE app_name = ?", (app_name,))
                if cursor.fetchone()[0] == 0:
                    cursor.execute("""
                        INSERT INTO applications (app_name, description)
                        VALUES (?, ?)
                    """, (app_name, description))
            except Exception as e:
                self.logger.error(f"Failed to create application {app_name}: {e}")
                continue
    
    def authenticate_user(self, username, password):
        """Authenticate user login"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            
            if self.use_sqlite:
                cursor.execute("""
                    SELECT user_id, username, role, email
                    FROM users 
                    WHERE username = ? AND password = ? AND is_active = 1
                """, (username, password_hash))
                row = cursor.fetchone()
                conn.close()
                
                if row:
                    return {
                        'user_id': row[0],
                        'username': row[1],
                        'role': row[2],
                        'email': row[3]
                    }
            else:
                cursor.execute("""
                    SELECT user_id, username, role, email
                    FROM users 
                    WHERE username = ? AND password = ? AND is_active = 1
                """, (username, password_hash))
                row = cursor.fetchone()
                conn.close()
                
                if row:
                    return {
                        'user_id': row.user_id,
                        'username': row.username,
                        'role': row.role,
                        'email': row.email
                    }
            
            return None
            
        except Exception as e:
            self.logger.error(f"Authentication error: {str(e)}")
            return None
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT user_id, username, role, email
                FROM users 
                WHERE user_id = ? AND is_active = 1
            """, (user_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                if self.use_sqlite:
                    return {
                        'user_id': row[0],
                        'username': row[1],
                        'role': row[2],
                        'email': row[3]
                    }
                else:
                    return {
                        'user_id': row.user_id,
                        'username': row.username,
                        'role': row.role,
                        'email': row.email
                    }
            return None
            
        except Exception as e:
            self.logger.error(f"Get user error: {str(e)}")
            return None
    
    def get_dashboard_stats(self):
        """Get dashboard statistics"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Get total applications
            cursor.execute("SELECT COUNT(*) FROM applications WHERE status = 'active'")
            total_apps = cursor.fetchone()[0]
            
            # Get actionable emails count
            cursor.execute("""
                SELECT COUNT(*) FROM email_classified 
                WHERE is_actionable = 1 AND status IN ('pending', 'in_progress')
            """)
            actionable_emails = cursor.fetchone()[0]
            
            # Get non-actionable emails count
            cursor.execute("""
                SELECT COUNT(*) FROM email_classified 
                WHERE is_actionable = 0
            """)
            non_actionable_emails = cursor.fetchone()[0]
            
            # Mock application errors for now
            app_errors = 3
            
            conn.close()
            
            return {
                'total_applications': total_apps,
                'total_actionable_emails': actionable_emails,
                'total_non_actionable_emails': non_actionable_emails,
                'application_errors': app_errors,
                'last_refresh': datetime.now()
            }
            
        except Exception as e:
            self.logger.error(f"Dashboard stats error: {str(e)}")
            return {
                'total_applications': 0,
                'total_actionable_emails': 0,
                'total_non_actionable_emails': 0,
                'application_errors': 0,
                'last_refresh': datetime.now()
            }
    
    def get_applications_summary(self):
        """Get applications with email counts"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT 
                    a.app_id,
                    a.app_name,
                    a.description,
                    COUNT(CASE WHEN ec.is_actionable = 1 THEN 1 END) as actionable_count,
                    COUNT(CASE WHEN ec.is_actionable = 0 THEN 1 END) as non_actionable_count,
                    CASE 
                        WHEN COUNT(CASE WHEN ec.is_actionable = 1 THEN 1 END) > 20 THEN 'red'
                        WHEN COUNT(CASE WHEN ec.is_actionable = 1 THEN 1 END) > 10 THEN 'yellow'
                        ELSE 'green'
                    END as status
                FROM applications a
                LEFT JOIN extracted_emails ee ON a.app_id = ee.app_id
                LEFT JOIN email_classified ec ON ee.email_id = ec.email_id
                WHERE a.status = 'active'
                GROUP BY a.app_id, a.app_name, a.description
                ORDER BY a.app_name
            """)
            
            applications = []
            for row in cursor.fetchall():
                if self.use_sqlite:
                    applications.append({
                        'app_id': row[0],
                        'app_name': row[1],
                        'description': row[2],
                        'actionable_count': row[3] or 0,
                        'non_actionable_count': row[4] or 0,
                        'status': row[5]
                    })
                else:
                    applications.append({
                        'app_id': row.app_id,
                        'app_name': row.app_name,
                        'description': row.description,
                        'actionable_count': row.actionable_count or 0,
                        'non_actionable_count': row.non_actionable_count or 0,
                        'status': row.status
                    })
            
            conn.close()
            return applications
            
        except Exception as e:
            self.logger.error(f"Applications summary error: {str(e)}")
            return []
    
    def initialize_demo_data(self):
        """Initialize comprehensive demo data"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Add more applications
            applications_data = [
                ('SystemOne', 'Core system monitoring'),
                ('Billing Center', 'Billing system alerts'),
                ('EDM', 'Electronic Document Management'),
                ('ABLE', 'Application Business Logic Engine'),
                ('ARDIS', 'Advanced Reporting Data Intelligence System'),
                ('BIRST', 'Business Intelligence Reporting System Tool'),
                ('Converge', 'Data convergence platform'),
                ('DOCSNET', 'Document network system'),
                ('LAMS', 'Legal Asset Management System'),
                ('Report Manager', 'Central reporting hub'),
                ('MLP', 'Multi-Layer Platform'),
                ('STARS', 'Strategic Technology and Reporting System'),
                ('EDP', 'Enterprise Data Platform'),
                ('Customer Support', 'Customer support ticketing'),
                ('Admin Dashboard', 'Administrative dashboard')
            ]
            
            app_count = 0
            for app_name, description in applications_data:
                cursor.execute("""
                    INSERT OR IGNORE INTO applications (app_name, description)
                    VALUES (?, ?)
                """, (app_name, description))
                if cursor.rowcount > 0:
                    app_count += 1
            
            # Generate demo emails and classifications
            import random
            email_count = 0
            
            for i, (app_name, _) in enumerate(applications_data, 1):
                for j in range(random.randint(5, 25)):
                    # Insert demo email
                    cursor.execute("""
                        INSERT INTO extracted_emails 
                        (sender, subject, body, received_time, app_id, message_id)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        f"alerts@{app_name.lower().replace(' ', '')}.com",
                        f"Alert: {app_name} System Status",
                        f"Sample email body for {app_name} monitoring alert #{j+1}",
                        datetime.now() - timedelta(hours=random.randint(1, 168)),  # Last 7 days
                        i,
                        f"msg_{i}_{j}_{random.randint(1000, 9999)}"
                    ))
                    
                    email_id = cursor.lastrowid
                    
                    # Classify the email
                    is_actionable = random.choice([0, 0, 1]) if random.random() > 0.4 else 0  # 60% actionable
                    priority = random.choice(['low', 'medium', 'high', 'critical']) if is_actionable else 'low'
                    
                    cursor.execute("""
                        INSERT INTO email_classified 
                        (email_id, is_actionable, priority, classification_reason, status)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        email_id,
                        is_actionable,
                        priority,
                        f"Classified based on {app_name} monitoring rules",
                        random.choice(['pending', 'in_progress', 'resolved'])
                    ))
                    
                    email_count += 1
            
            conn.commit()
            conn.close()
            
            return {
                'applications': app_count,
                'emails': email_count
            }
            
        except Exception as e:
            self.logger.error(f"Demo data initialization error: {str(e)}")
            raise
    
    def get_applications_detailed(self):
        """Get detailed applications list"""
        return self.get_applications_summary()
    
    def get_application_by_id(self, app_id):
        """Get application by ID"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT app_id, app_name, description, status, created_at
                FROM applications 
                WHERE app_id = ?
            """, (app_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                if self.use_sqlite:
                    return {
                        'app_id': row[0],
                        'app_name': row[1],
                        'description': row[2],
                        'status': row[3],
                        'created_at': row[4]
                    }
                else:
                    return {
                        'app_id': row.app_id,
                        'app_name': row.app_name,
                        'description': row.description,
                        'status': row.status,
                        'created_at': row.created_at
                    }
            return None
            
        except Exception as e:
            self.logger.error(f"Get application error: {str(e)}")
            return None
    
    def get_emails_by_application(self, app_id):
        """Get emails for specific application"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT 
                    ee.email_id, ee.sender, ee.subject, ee.body, ee.received_time,
                    ec.is_actionable, ec.priority, ec.status, ec.classification_reason
                FROM extracted_emails ee
                LEFT JOIN email_classified ec ON ee.email_id = ec.email_id
                WHERE ee.app_id = ?
                ORDER BY ee.received_time DESC
                LIMIT 50
            """, (app_id,))
            
            emails = []
            for row in cursor.fetchall():
                if self.use_sqlite:
                    emails.append({
                        'email_id': row[0],
                        'sender': row[1],
                        'subject': row[2],
                        'body': row[3],
                        'received_time': row[4],
                        'is_actionable': row[5],
                        'priority': row[6] or 'medium',
                        'status': row[7] or 'pending',
                        'classification_reason': row[8]
                    })
                else:
                    emails.append({
                        'email_id': row[0],
                        'sender': row[1],
                        'subject': row[2],
                        'body': row[3],
                        'received_time': row[4],
                        'is_actionable': row[5],
                        'priority': row[6] or 'medium',
                        'status': row[7] or 'pending',
                        'classification_reason': row[8]
                    })
            
            conn.close()
            return emails
            
        except Exception as e:
            self.logger.error(f"Get emails by application error: {str(e)}")
            return []
    
    def get_emails_filtered(self, status_filter='all', priority_filter='all', search_term=''):
        """Get filtered emails"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            query = """
                SELECT 
                    ee.email_id, ee.sender, ee.subject, ee.body, ee.received_time,
                    ec.is_actionable, ec.priority, ec.status, ec.classification_reason,
                    a.app_name
                FROM extracted_emails ee
                LEFT JOIN email_classified ec ON ee.email_id = ec.email_id
                LEFT JOIN applications a ON ee.app_id = a.app_id
                WHERE 1=1
            """
            
            params = []
            
            if status_filter == 'actionable':
                query += " AND ec.is_actionable = 1"
            elif status_filter == 'non-actionable':
                query += " AND ec.is_actionable = 0"
            elif status_filter in ['pending', 'in_progress', 'resolved']:
                query += " AND ec.status = ?"
                params.append(status_filter)
            
            if priority_filter != 'all':
                query += " AND ec.priority = ?"
                params.append(priority_filter)
            
            if search_term:
                query += " AND (ee.subject LIKE ? OR ee.sender LIKE ? OR a.app_name LIKE ?)"
                search_pattern = f"%{search_term}%"
                params.extend([search_pattern, search_pattern, search_pattern])
            
            query += " ORDER BY ee.received_time DESC LIMIT 100"
            
            cursor.execute(query, params)
            
            emails = []
            for row in cursor.fetchall():
                if self.use_sqlite:
                    emails.append({
                        'email_id': row[0],
                        'sender': row[1],
                        'subject': row[2],
                        'body': row[3],
                        'received_time': row[4],
                        'is_actionable': row[5],
                        'priority': row[6] or 'medium',
                        'status': row[7] or 'pending',
                        'classification_reason': row[8],
                        'app_name': row[9]
                    })
                else:
                    emails.append({
                        'email_id': row[0],
                        'sender': row[1],
                        'subject': row[2],
                        'body': row[3],
                        'received_time': row[4],
                        'is_actionable': row[5],
                        'priority': row[6] or 'medium',
                        'status': row[7] or 'pending',
                        'classification_reason': row[8],
                        'app_name': row[9]
                    })
            
            conn.close()
            return emails
            
        except Exception as e:
            self.logger.error(f"Get filtered emails error: {str(e)}")
            return []
    
    def get_email_by_id(self, email_id):
        """Get email by ID"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT 
                    ee.email_id, ee.sender, ee.subject, ee.body, ee.received_time,
                    ec.is_actionable, ec.priority, ec.status, ec.classification_reason,
                    a.app_name
                FROM extracted_emails ee
                LEFT JOIN email_classified ec ON ee.email_id = ec.email_id
                LEFT JOIN applications a ON ee.app_id = a.app_id
                WHERE ee.email_id = ?
            """, (email_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                if self.use_sqlite:
                    return {
                        'email_id': row[0],
                        'sender': row[1],
                        'subject': row[2],
                        'body': row[3],
                        'received_time': row[4],
                        'is_actionable': row[5],
                        'priority': row[6] or 'medium',
                        'status': row[7] or 'pending',
                        'classification_reason': row[8],
                        'app_name': row[9]
                    }
                else:
                    return {
                        'email_id': row[0],
                        'sender': row[1],
                        'subject': row[2],
                        'body': row[3],
                        'received_time': row[4],
                        'is_actionable': row[5],
                        'priority': row[6] or 'medium',
                        'status': row[7] or 'pending',
                        'classification_reason': row[8],
                        'app_name': row[9]
                    }
            return None
            
        except Exception as e:
            self.logger.error(f"Get email by ID error: {str(e)}")
            return None
    
    def update_email_status(self, email_id, action, username, notes=''):
        """Update email status with action"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Update email classification status
            cursor.execute("""
                UPDATE email_classified 
                SET status = ?, assigned_to = ?, action_taken = ?, action_notes = ?, action_timestamp = ?
                WHERE email_id = ?
            """, (action, username, action, notes, datetime.now(), email_id))
            
            # Log the action
            cursor.execute("""
                INSERT INTO email_actions (email_id, action_type, performed_by, notes)
                VALUES (?, ?, ?, ?)
            """, (email_id, action, username, notes))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Update email status error: {str(e)}")
            return False
    
    def get_all_users(self):
        """Get all users"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT user_id, username, role, email, created_at, is_active
                FROM users 
                ORDER BY created_at DESC
            """)
            
            users = []
            for row in cursor.fetchall():
                if self.use_sqlite:
                    users.append({
                        'user_id': row[0],
                        'username': row[1],
                        'role': row[2],
                        'email': row[3],
                        'created_at': row[4],
                        'is_active': row[5]
                    })
                else:
                    users.append({
                        'user_id': row.user_id,
                        'username': row.username,
                        'role': row.role,
                        'email': row.email,
                        'created_at': row.created_at,
                        'is_active': row.is_active
                    })
            
            conn.close()
            return users
            
        except Exception as e:
            self.logger.error(f"Get all users error: {str(e)}")
            return []