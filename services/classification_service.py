import logging
import re
from datetime import datetime, timedelta
from services.database_service import DatabaseService

class ClassificationService:
    """Service for classifying emails as Actionable or Non-Actionable using rules"""
    
    def __init__(self):
        self.db_service = DatabaseService()
        self.logger = logging.getLogger(__name__)
    
    def classify_unclassified_emails(self):
        """Classify all unclassified emails using rules"""
        try:
            # Get unclassified emails
            unclassified_emails = self._get_unclassified_emails()
            
            # Get classification rules
            rules = self._get_classification_rules()
            
            classified_count = 0
            errors = []
            
            for email in unclassified_emails:
                try:
                    classification = self._classify_email(email, rules)
                    
                    # Save classification result
                    success = self._save_classification(email['email_id'], classification)
                    
                    if success:
                        classified_count += 1
                    
                except Exception as e:
                    error_msg = f"Error classifying email {email['email_id']}: {str(e)}"
                    self.logger.error(error_msg)
                    errors.append(error_msg)
            
            return {
                'success': len(errors) == 0,
                'classified_count': classified_count,
                'errors': errors
            }
            
        except Exception as e:
            self.logger.error(f"Classification process error: {str(e)}")
            return {
                'success': False,
                'classified_count': 0,
                'errors': [str(e)]
            }
    
    def _get_unclassified_emails(self):
        """Get emails that haven't been classified yet"""
        try:
            conn = self.db_service.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT ee.email_id, ee.sender, ee.subject, ee.body, ee.received_time, ee.app_id
                FROM extracted_emails ee
                LEFT JOIN email_classified ec ON ee.email_id = ec.email_id
                WHERE ec.email_id IS NULL
                ORDER BY ee.received_time DESC
                LIMIT 100
            """)
            
            emails = []
            for row in cursor.fetchall():
                if self.db_service.use_sqlite:
                    emails.append({
                        'email_id': row[0],
                        'sender': row[1],
                        'subject': row[2],
                        'body': row[3],
                        'received_time': row[4],
                        'app_id': row[5]
                    })
                else:
                    emails.append({
                        'email_id': row[0],
                        'sender': row[1],
                        'subject': row[2],
                        'body': row[3],
                        'received_time': row[4],
                        'app_id': row[5]
                    })
            
            conn.close()
            return emails
            
        except Exception as e:
            self.logger.error(f"Get unclassified emails error: {str(e)}")
            return []
    
    def _get_classification_rules(self):
        """Get active classification rules from database"""
        try:
            conn = self.db_service.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT rule_id, rule_name, keyword_pattern, rule_logic, 
                       actionable_criteria, priority_level, app_id
                FROM email_rules 
                WHERE is_active = 1
                ORDER BY priority_level DESC
            """)
            
            rules = []
            for row in cursor.fetchall():
                if self.db_service.use_sqlite:
                    rules.append({
                        'rule_id': row[0],
                        'rule_name': row[1],
                        'keyword_pattern': row[2],
                        'rule_logic': row[3],
                        'actionable_criteria': row[4],
                        'priority_level': row[5],
                        'app_id': row[6]
                    })
                else:
                    rules.append({
                        'rule_id': row.rule_id,
                        'rule_name': row.rule_name,
                        'keyword_pattern': row.keyword_pattern,
                        'rule_logic': row.rule_logic,
                        'actionable_criteria': row.actionable_criteria,
                        'priority_level': row.priority_level,
                        'app_id': row.app_id
                    })
            
            conn.close()
            
            # If no rules exist, create default rules
            if not rules:
                rules = self._get_default_classification_rules()
            
            return rules
            
        except Exception as e:
            self.logger.error(f"Get classification rules error: {str(e)}")
            return self._get_default_classification_rules()
    
    def _get_default_classification_rules(self):
        """Get default classification rules for demo purposes"""
        return [
            {
                'rule_id': 1,
                'rule_name': 'Critical Error Keywords',
                'keyword_pattern': 'critical|error|failure|down|unavailable',
                'rule_logic': 'keyword_match',
                'actionable_criteria': 'contains_keywords',
                'priority_level': 'critical',
                'app_id': None  # Apply to all applications
            },
            {
                'rule_id': 2,
                'rule_name': 'High Memory Usage',
                'keyword_pattern': 'memory|RAM|usage.*9[0-9]%|usage.*100%',
                'rule_logic': 'keyword_match',
                'actionable_criteria': 'contains_keywords',
                'priority_level': 'high',
                'app_id': None
            },
            {
                'rule_id': 3,
                'rule_name': 'Performance Alerts',
                'keyword_pattern': 'performance|slow|degradation|timeout',
                'rule_logic': 'keyword_match',
                'actionable_criteria': 'contains_keywords',
                'priority_level': 'medium',
                'app_id': None
            },
            {
                'rule_id': 4,
                'rule_name': 'Status In Progress Long Duration',
                'keyword_pattern': 'in progress|processing|pending',
                'rule_logic': 'time_based',
                'actionable_criteria': 'status_duration_exceeded',
                'priority_level': 'medium',
                'app_id': None
            },
            {
                'rule_id': 5,
                'rule_name': 'Info Messages',
                'keyword_pattern': 'info|information|completed|success',
                'rule_logic': 'keyword_match',
                'actionable_criteria': 'non_actionable',
                'priority_level': 'low',
                'app_id': None
            }
        ]
    
    def _classify_email(self, email, rules):
        """Classify a single email using the provided rules"""
        classification = {
            'is_actionable': 0,  # Default to non-actionable
            'priority': 'low',
            'rule_id': None,
            'classification_reason': 'No matching rules found'
        }
        
        # Combine subject and body for analysis
        email_content = f"{email['subject']} {email['body']}".lower()
        
        # Apply rules in order of priority
        for rule in rules:
            try:
                # Check if rule applies to this application
                if rule['app_id'] and rule['app_id'] != email['app_id']:
                    continue
                
                # Apply rule logic
                if rule['rule_logic'] == 'keyword_match':
                    match_result = self._apply_keyword_rule(email_content, rule)
                elif rule['rule_logic'] == 'time_based':
                    match_result = self._apply_time_based_rule(email, rule)
                else:
                    match_result = self._apply_custom_rule(email, rule)
                
                if match_result['matches']:
                    # Determine if actionable
                    if rule['actionable_criteria'] in ['contains_keywords', 'status_duration_exceeded']:
                        classification['is_actionable'] = 1
                    else:
                        classification['is_actionable'] = 0
                    
                    classification['priority'] = rule['priority_level']
                    classification['rule_id'] = rule['rule_id']
                    classification['classification_reason'] = match_result['reason']
                    
                    # Stop at first matching rule (highest priority)
                    break
            
            except Exception as e:
                self.logger.error(f"Error applying rule {rule['rule_id']}: {str(e)}")
                continue
        
        return classification
    
    def _apply_keyword_rule(self, email_content, rule):
        """Apply keyword-based classification rule"""
        try:
            pattern = rule['keyword_pattern']
            
            # Use regex to find matches
            matches = re.findall(pattern, email_content, re.IGNORECASE)
            
            if matches:
                return {
                    'matches': True,
                    'reason': f"Matched keywords: {', '.join(set(matches))} (Rule: {rule['rule_name']})"
                }
            else:
                return {
                    'matches': False,
                    'reason': 'No keyword matches'
                }
        
        except Exception as e:
            self.logger.error(f"Keyword rule error: {str(e)}")
            return {
                'matches': False,
                'reason': f"Rule application error: {str(e)}"
            }
    
    def _apply_time_based_rule(self, email, rule):
        """Apply time-based classification rule (e.g., status in progress too long)"""
        try:
            # Check if email contains status keywords
            email_content = f"{email['subject']} {email['body']}".lower()
            status_keywords = re.findall(rule['keyword_pattern'], email_content, re.IGNORECASE)
            
            if not status_keywords:
                return {
                    'matches': False,
                    'reason': 'No status keywords found'
                }
            
            # Check how long ago the email was received
            if isinstance(email['received_time'], str):
                received_time = datetime.fromisoformat(email['received_time'].replace('Z', '+00:00'))
            else:
                received_time = email['received_time']
            
            time_diff = datetime.now() - received_time
            
            # If status has been in progress for more than 70 minutes, it's actionable
            if time_diff > timedelta(minutes=70):
                return {
                    'matches': True,
                    'reason': f"Status '{', '.join(status_keywords)}' exceeded 70 minute threshold ({time_diff})"
                }
            else:
                return {
                    'matches': False,
                    'reason': f"Status duration ({time_diff}) within acceptable range"
                }
        
        except Exception as e:
            self.logger.error(f"Time-based rule error: {str(e)}")
            return {
                'matches': False,
                'reason': f"Time-based rule error: {str(e)}"
            }
    
    def _apply_custom_rule(self, email, rule):
        """Apply custom classification rule (placeholder for future AWS Bedrock integration)"""
        try:
            # Placeholder for AWS Bedrock integration
            # This would send email content to AWS Bedrock for AI-powered classification
            
            self.logger.info(f"Custom rule {rule['rule_name']} would use AWS Bedrock for classification")
            
            # For now, return non-actionable as default for custom rules
            return {
                'matches': False,
                'reason': 'Custom rule - AWS Bedrock integration pending'
            }
        
        except Exception as e:
            self.logger.error(f"Custom rule error: {str(e)}")
            return {
                'matches': False,
                'reason': f"Custom rule error: {str(e)}"
            }
    
    def _save_classification(self, email_id, classification):
        """Save classification result to database"""
        try:
            conn = self.db_service.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO email_classified 
                (email_id, is_actionable, priority, classification_reason, rule_id, status)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                email_id,
                classification['is_actionable'],
                classification['priority'],
                classification['classification_reason'],
                classification['rule_id'],
                'pending'
            ))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Save classification error: {str(e)}")
            return False
    
    def classify_single_email(self, email_id):
        """Classify a single email by ID"""
        try:
            # Get the email
            email = self.db_service.get_email_by_id(email_id)
            if not email:
                return {
                    'success': False,
                    'error': 'Email not found'
                }
            
            # Get classification rules
            rules = self._get_classification_rules()
            
            # Classify the email
            classification = self._classify_email(email, rules)
            
            # Save classification
            success = self._save_classification(email_id, classification)
            
            if success:
                return {
                    'success': True,
                    'classification': classification
                }
            else:
                return {
                    'success': False,
                    'error': 'Failed to save classification'
                }
        
        except Exception as e:
            self.logger.error(f"Single email classification error: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_classification_statistics(self):
        """Get statistics about email classifications"""
        try:
            conn = self.db_service.get_connection()
            cursor = conn.cursor()
            
            # Total classified emails
            cursor.execute("SELECT COUNT(*) FROM email_classified")
            total_classified = cursor.fetchone()[0]
            
            # Actionable emails
            cursor.execute("SELECT COUNT(*) FROM email_classified WHERE is_actionable = 1")
            actionable_count = cursor.fetchone()[0]
            
            # Non-actionable emails
            cursor.execute("SELECT COUNT(*) FROM email_classified WHERE is_actionable = 0")
            non_actionable_count = cursor.fetchone()[0]
            
            # Classifications by priority
            cursor.execute("""
                SELECT priority, COUNT(*) 
                FROM email_classified 
                GROUP BY priority
            """)
            
            priority_stats = {}
            for row in cursor.fetchall():
                if self.db_service.use_sqlite:
                    priority_stats[row[0]] = row[1]
                else:
                    priority_stats[row[0]] = row[1]
            
            conn.close()
            
            return {
                'total_classified': total_classified,
                'actionable_count': actionable_count,
                'non_actionable_count': non_actionable_count,
                'priority_breakdown': priority_stats
            }
            
        except Exception as e:
            self.logger.error(f"Get classification statistics error: {str(e)}")
            return {
                'total_classified': 0,
                'actionable_count': 0,
                'non_actionable_count': 0,
                'priority_breakdown': {}
            }
    
    # Placeholder for future AWS Bedrock integration
    def classify_with_bedrock(self, email_content):
        """
        Placeholder for AWS Bedrock integration
        This method would send email content to AWS Bedrock for AI-powered classification
        """
        # TODO: Implement AWS Bedrock integration
        # This would involve:
        # 1. Setting up AWS Bedrock client
        # 2. Formatting email content for the AI model
        # 3. Sending request to Bedrock
        # 4. Processing the response
        # 5. Returning structured classification result
        
        pass