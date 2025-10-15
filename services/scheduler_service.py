from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
import logging
from datetime import datetime
import atexit

class SchedulerService:
    """Service for scheduling automated email fetching and classification"""
    
    def __init__(self, email_service, classification_service):
        self.email_service = email_service
        self.classification_service = classification_service
        self.scheduler = BackgroundScheduler()
        self.logger = logging.getLogger(__name__)
        self.is_running = False
    
    def start(self):
        """Start the scheduler"""
        try:
            if not self.is_running:
                # Add job to run every 15 minutes
                self.scheduler.add_job(
                    func=self.run_email_processing,
                    trigger=IntervalTrigger(minutes=15),
                    id='email_processing_job',
                    name='Email Fetching and Classification',
                    replace_existing=True
                )
                
                # Add job to run initial processing after 30 seconds (for demo)
                self.scheduler.add_job(
                    func=self.run_email_processing,
                    trigger='date',
                    run_date=datetime.now().replace(second=datetime.now().second + 30),
                    id='initial_email_processing',
                    name='Initial Email Processing'
                )
                
                self.scheduler.start()
                self.is_running = True
                
                # Shut down scheduler when app exits
                atexit.register(lambda: self.shutdown())
                
                self.logger.info("Scheduler started successfully. Email processing will run every 15 minutes.")
            else:
                self.logger.warning("Scheduler is already running")
                
        except Exception as e:
            self.logger.error(f"Failed to start scheduler: {str(e)}")
            raise
    
    def shutdown(self):
        """Shutdown the scheduler"""
        try:
            if self.is_running and self.scheduler.running:
                self.scheduler.shutdown()
                self.is_running = False
                self.logger.info("Scheduler shut down successfully")
        except Exception as e:
            self.logger.error(f"Error shutting down scheduler: {str(e)}")
    
    def run_email_processing(self):
        """Run the complete email processing workflow"""
        try:
            self.logger.info("Starting scheduled email processing workflow")
            
            # Step 1: Fetch emails from configured mailboxes
            self.logger.info("Step 1: Fetching emails from configured mailboxes")
            fetch_result = self.email_service.fetch_emails_from_all_configs()
            
            if fetch_result['success']:
                self.logger.info(f"Successfully fetched {fetch_result['total_fetched']} emails")
            else:
                self.logger.warning(f"Email fetch completed with errors: {fetch_result['errors']}")
            
            # Step 2: Classify unclassified emails
            self.logger.info("Step 2: Classifying unclassified emails")
            classification_result = self.classification_service.classify_unclassified_emails()
            
            if classification_result['success']:
                self.logger.info(f"Successfully classified {classification_result['classified_count']} emails")
            else:
                self.logger.warning(f"Email classification completed with errors: {classification_result['errors']}")
            
            # Compile results
            result = {
                'success': fetch_result['success'] and classification_result['success'],
                'emails_fetched': fetch_result['total_fetched'],
                'emails_classified': classification_result['classified_count'],
                'errors': fetch_result['errors'] + classification_result['errors'],
                'timestamp': datetime.now(),
                'processing_time': 'N/A'  # Could add timing here
            }
            
            # Log summary
            if result['success']:
                self.logger.info(f"Email processing completed successfully. Fetched: {result['emails_fetched']}, Classified: {result['emails_classified']}")
            else:
                self.logger.error(f"Email processing completed with errors: {result['errors']}")
            
            return result
            
        except Exception as e:
            error_msg = f"Email processing workflow failed: {str(e)}"
            self.logger.error(error_msg)
            
            return {
                'success': False,
                'emails_fetched': 0,
                'emails_classified': 0,
                'errors': [error_msg],
                'timestamp': datetime.now()
            }
    
    def get_scheduler_status(self):
        """Get current scheduler status"""
        try:
            jobs = []
            
            if self.is_running and self.scheduler.running:
                for job in self.scheduler.get_jobs():
                    jobs.append({
                        'id': job.id,
                        'name': job.name,
                        'next_run_time': job.next_run_time,
                        'trigger': str(job.trigger)
                    })
            
            return {
                'running': self.is_running and self.scheduler.running,
                'job_count': len(jobs),
                'jobs': jobs
            }
            
        except Exception as e:
            self.logger.error(f"Get scheduler status error: {str(e)}")
            return {
                'running': False,
                'job_count': 0,
                'jobs': [],
                'error': str(e)
            }
    
    def trigger_manual_processing(self):
        """Manually trigger email processing (outside of schedule)"""
        try:
            self.logger.info("Manual email processing triggered")
            result = self.run_email_processing()
            
            # Add manual trigger info
            result['manual_trigger'] = True
            result['triggered_by'] = 'user_request'
            
            return result
            
        except Exception as e:
            self.logger.error(f"Manual processing trigger error: {str(e)}")
            return {
                'success': False,
                'emails_fetched': 0,
                'emails_classified': 0,
                'errors': [str(e)],
                'manual_trigger': True,
                'triggered_by': 'user_request',
                'timestamp': datetime.now()
            }
    
    def add_custom_job(self, job_func, trigger_kwargs, job_id, job_name):
        """Add a custom scheduled job"""
        try:
            if not self.is_running:
                raise Exception("Scheduler is not running")
            
            self.scheduler.add_job(
                func=job_func,
                trigger=IntervalTrigger(**trigger_kwargs),
                id=job_id,
                name=job_name,
                replace_existing=True
            )
            
            self.logger.info(f"Added custom job: {job_name} (ID: {job_id})")
            return True
            
        except Exception as e:
            self.logger.error(f"Add custom job error: {str(e)}")
            return False
    
    def remove_job(self, job_id):
        """Remove a scheduled job"""
        try:
            if not self.is_running:
                raise Exception("Scheduler is not running")
            
            self.scheduler.remove_job(job_id)
            self.logger.info(f"Removed job: {job_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Remove job error: {str(e)}")
            return False
    
    def pause_job(self, job_id):
        """Pause a scheduled job"""
        try:
            if not self.is_running:
                raise Exception("Scheduler is not running")
            
            self.scheduler.pause_job(job_id)
            self.logger.info(f"Paused job: {job_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Pause job error: {str(e)}")
            return False
    
    def resume_job(self, job_id):
        """Resume a paused job"""
        try:
            if not self.is_running:
                raise Exception("Scheduler is not running")
            
            self.scheduler.resume_job(job_id)
            self.logger.info(f"Resumed job: {job_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Resume job error: {str(e)}")
            return False
    
    def get_job_history(self, limit=10):
        """Get history of job executions (would need to implement logging to database)"""
        # This is a placeholder - in a production system you'd want to log
        # job executions to the database and retrieve them here
        try:
            # For now, return mock data
            return {
                'history': [
                    {
                        'job_id': 'email_processing_job',
                        'execution_time': datetime.now(),
                        'status': 'success',
                        'emails_processed': 15,
                        'duration': '2.3 seconds'
                    }
                ],
                'total_executions': 1
            }
            
        except Exception as e:
            self.logger.error(f"Get job history error: {str(e)}")
            return {
                'history': [],
                'total_executions': 0,
                'error': str(e)
            }