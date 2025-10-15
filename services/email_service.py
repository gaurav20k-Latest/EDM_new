import imaplib
import email
from email.header import decode_header
from datetime import datetime, timedelta
import logging
from config import Config
from services.database_service import DatabaseService
import time

class EmailService:
    """Service for fetching emails from configured mailboxes"""
    
    def __init__(self):
        self.db_service = DatabaseService()
        self.logger = logging.getLogger(__name__)
    
    def fetch_emails_from_all_configs(self):
        """Fetch emails from all configured mailboxes"""
        try:
            # Get email fetch configurations from database
            configs = self._get_email_configs()
            
            total_fetched = 0
            errors = []
            
            for config in configs:
                try:
                    fetched_count = self._fetch_emails_from_config(config)
                    total_fetched += fetched_count
                    self.logger.info(f"Fetched {fetched_count} emails from {config['sender_email']}")
                    
                except Exception as e:
                    error_msg = f"Error fetching from {config['sender_email']}: {str(e)}"
                    self.logger.error(error_msg)
                    errors.append(error_msg)
            
            return {
                'success': len(errors) == 0,
                'total_fetched': total_fetched,
                'errors': errors
            }
            
        except Exception as e:
            self.logger.error(f"Email fetch process error: {str(e)}")
            return {
                'success': False,
                'total_fetched': 0,
                'errors': [str(e)]
            }
    
    def _get_email_configs(self):
        """Get active email fetch configurations from database"""
        try:
            conn = self.db_service.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT config_id, sender_email, subject_pattern, app_id, 
                       server_type, username, password
                FROM email_fetch_config 
                WHERE is_active = 1
            """)
            
            configs = []
            for row in cursor.fetchall():
                if self.db_service.use_sqlite:
                    configs.append({
                        'config_id': row[0],
                        'sender_email': row[1],
                        'subject_pattern': row[2],
                        'app_id': row[3],
                        'server_type': row[4] or 'outlook',
                        'username': row[5],
                        'password': row[6]
                    })
                else:
                    configs.append({
                        'config_id': row.config_id,
                        'sender_email': row.sender_email,
                        'subject_pattern': row.subject_pattern,
                        'app_id': row.app_id,
                        'server_type': row.server_type or 'outlook',
                        'username': row.username,
                        'password': row.password
                    })
            
            conn.close()
            
            # If no configurations exist, create mock configurations for demo
            if not configs:
                configs = self._create_demo_email_configs()
            
            return configs
            
        except Exception as e:
            self.logger.error(f"Get email configs error: {str(e)}")
            # Return demo configurations for testing
            return self._create_demo_email_configs()
    
    def _create_demo_email_configs(self):
        """Create demo email configurations for testing"""
        return [
            {
                'config_id': 1,
                'sender_email': 'alerts@systemone.com',
                'subject_pattern': 'Alert:*',
                'app_id': 1,
                'server_type': 'outlook',
                'username': 'monitor@company.com',
                'password': 'demo_password'
            },
            {
                'config_id': 2,
                'sender_email': 'notifications@billing.com',
                'subject_pattern': 'Billing*',
                'app_id': 2,
                'server_type': 'outlook',
                'username': 'monitor@company.com',
                'password': 'demo_password'
            }
        ]
    
    def _fetch_emails_from_config(self, config):
        """Fetch emails from a specific configuration"""
        # For demo purposes, we'll generate mock emails instead of actual IMAP connection
        # In production, this would connect to the actual email server
        
        if self._is_demo_mode():
            return self._generate_mock_emails(config)
        else:
            return self._fetch_real_emails(config)
    
    def _is_demo_mode(self):
        """Check if we're in demo mode (no real email credentials)"""
        # For now, always use demo mode
        # In production, you would check for real email credentials
        return True
    
    def _generate_mock_emails(self, config):
        """Generate mock emails for demo purposes"""
        try:
            import random
            
            # Generate 1-5 mock emails per fetch
            email_count = random.randint(1, 5)
            fetched_count = 0
            
            conn = self.db_service.get_connection()
            cursor = conn.cursor()
            
            for i in range(email_count):
                # Generate mock email data
                mock_email = self._create_mock_email_data(config, i)
                
                # Check if email already exists (by message_id)
                cursor.execute("""
                    SELECT COUNT(*) FROM extracted_emails WHERE message_id = ?
                """, (mock_email['message_id'],))
                
                if cursor.fetchone()[0] == 0:  # Email doesn't exist
                    # Insert new email
                    cursor.execute("""
                        INSERT INTO extracted_emails 
                        (sender, recipient, subject, body, received_time, app_id, config_id, message_id)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        mock_email['sender'],
                        mock_email['recipient'],
                        mock_email['subject'],
                        mock_email['body'],
                        mock_email['received_time'],
                        config['app_id'],
                        config['config_id'],
                        mock_email['message_id']
                    ))
                    
                    fetched_count += 1
            
            conn.commit()
            conn.close()
            
            return fetched_count
            
        except Exception as e:
            self.logger.error(f"Mock email generation error: {str(e)}")
            return 0
    
    def _create_mock_email_data(self, config, index):
        """Create mock email data"""
        import random
        
        subjects = [
            f"System Alert: {config['sender_email']} - High Memory Usage",
            f"Warning: Database Connection Pool at 85%",
            f"Info: Daily Health Check Completed",
            f"Critical: Service Restart Required",
            f"Alert: Performance Degradation Detected",
            f"Notice: Maintenance Window Scheduled",
            f"Error: Authentication Failure Detected",
            f"Update: Backup Process Completed"
        ]
        
        bodies = [
            "This is an automated alert from the monitoring system. Memory usage has exceeded the threshold.",
            "Database connection pool is approaching maximum capacity. Please investigate.",
            "Daily system health check completed successfully. All services operational.",
            "A critical service requires immediate restart. Please take action.",
            "Performance metrics indicate system degradation. Investigation required.",
            "Scheduled maintenance window begins in 2 hours. Please prepare accordingly.",
            "Multiple authentication failures detected from suspicious IP addresses.",
            "Automated backup process completed successfully. All data secured."
        ]
        
        # Generate email received in last 7 days
        days_ago = random.randint(0, 7)
        hours_ago = random.randint(0, 23)
        minutes_ago = random.randint(0, 59)
        received_time = datetime.now() - timedelta(days=days_ago, hours=hours_ago, minutes=minutes_ago)
        
        return {
            'sender': config['sender_email'],
            'recipient': 'monitor@company.com',
            'subject': random.choice(subjects),
            'body': random.choice(bodies),
            'received_time': received_time,
            'message_id': f"mock_{config['config_id']}_{index}_{int(time.time())}"
        }
    
    def _fetch_real_emails(self, config):
        """Fetch emails from real IMAP server (production implementation)"""
        try:
            # Get server configuration
            server_config = Config.EMAIL_SERVERS.get(config['server_type'], Config.EMAIL_SERVERS['outlook'])
            
            # Connect to IMAP server
            if server_config['use_ssl']:
                imap = imaplib.IMAP4_SSL(server_config['imap_server'], server_config['imap_port'])
            else:
                imap = imaplib.IMAP4(server_config['imap_server'], server_config['imap_port'])
            
            # Login
            imap.login(config['username'], config['password'])
            
            # Select mailbox
            imap.select('INBOX')
            
            # Search for emails from the last 7 days
            since_date = (datetime.now() - timedelta(days=Config.EMAIL_RETENTION_DAYS)).strftime('%d-%b-%Y')
            
            # Build search criteria
            search_criteria = f'(SINCE {since_date})'
            if config['sender_email']:
                search_criteria += f' (FROM "{config["sender_email"]}")'
            
            # Search for emails
            status, message_ids = imap.search(None, search_criteria)
            
            if status != 'OK':
                raise Exception(f"IMAP search failed: {status}")
            
            message_ids = message_ids[0].split()
            fetched_count = 0
            
            conn = self.db_service.get_connection()
            cursor = conn.cursor()
            
            for msg_id in message_ids[-50:]:  # Process last 50 emails
                try:
                    # Fetch email
                    status, msg_data = imap.fetch(msg_id, '(RFC822)')
                    
                    if status != 'OK':
                        continue
                    
                    # Parse email
                    email_message = email.message_from_bytes(msg_data[0][1])
                    
                    # Extract email data
                    email_data = self._parse_email_message(email_message)
                    
                    # Check if email already exists
                    cursor.execute("""
                        SELECT COUNT(*) FROM extracted_emails WHERE message_id = ?
                    """, (email_data['message_id'],))
                    
                    if cursor.fetchone()[0] == 0:  # Email doesn't exist
                        # Insert new email
                        cursor.execute("""
                            INSERT INTO extracted_emails 
                            (sender, recipient, subject, body, received_time, app_id, config_id, message_id)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            email_data['sender'],
                            email_data['recipient'],
                            email_data['subject'],
                            email_data['body'],
                            email_data['received_time'],
                            config['app_id'],
                            config['config_id'],
                            email_data['message_id']
                        ))
                        
                        fetched_count += 1
                
                except Exception as e:
                    self.logger.error(f"Error processing email {msg_id}: {str(e)}")
                    continue
            
            conn.commit()
            conn.close()
            
            # Close IMAP connection
            imap.close()
            imap.logout()
            
            return fetched_count
            
        except Exception as e:
            self.logger.error(f"Real email fetch error: {str(e)}")
            return 0
    
    def _parse_email_message(self, email_message):
        """Parse email message to extract relevant data"""
        # Get subject
        subject = email_message.get('Subject', '')
        if subject:
            decoded_subject = decode_header(subject)
            if decoded_subject[0][1]:
                subject = decoded_subject[0][0].decode(decoded_subject[0][1])
            else:
                subject = str(decoded_subject[0][0])
        
        # Get sender
        sender = email_message.get('From', '')
        
        # Get recipient
        recipient = email_message.get('To', '')
        
        # Get date
        date_str = email_message.get('Date', '')
        received_time = datetime.now()  # Fallback
        if date_str:
            try:
                received_time = email.utils.parsedate_to_datetime(date_str)
            except:
                pass
        
        # Get message ID
        message_id = email_message.get('Message-ID', f"unknown_{int(time.time())}")
        
        # Get body
        body = ""
        if email_message.is_multipart():
            for part in email_message.walk():
                content_type = part.get_content_type()
                if content_type == "text/plain":
                    try:
                        body = part.get_payload(decode=True).decode()
                        break
                    except:
                        pass
        else:
            try:
                body = email_message.get_payload(decode=True).decode()
            except:
                body = str(email_message.get_payload())
        
        return {
            'sender': sender,
            'recipient': recipient,
            'subject': subject,
            'body': body,
            'received_time': received_time,
            'message_id': message_id
        }
    
    def get_recent_fetch_statistics(self):
        """Get statistics about recent email fetches"""
        try:
            conn = self.db_service.get_connection()
            cursor = conn.cursor()
            
            # Emails fetched in last 24 hours
            cursor.execute("""
                SELECT COUNT(*) FROM extracted_emails 
                WHERE extracted_at >= ?
            """, (datetime.now() - timedelta(hours=24),))
            
            recent_count = cursor.fetchone()[0]
            
            # Total emails in database
            cursor.execute("SELECT COUNT(*) FROM extracted_emails")
            total_count = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'recent_24h': recent_count,
                'total_emails': total_count,
                'last_fetch': datetime.now()  # This would be actual last fetch time in production
            }
            
        except Exception as e:
            self.logger.error(f"Get fetch statistics error: {str(e)}")
            return {
                'recent_24h': 0,
                'total_emails': 0,
                'last_fetch': None
            }