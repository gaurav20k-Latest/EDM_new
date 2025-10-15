from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from datetime import datetime, timedelta
import json
import os
from config import Config
from services.email_service import EmailService
from services.classification_service import ClassificationService
from services.scheduler_service import SchedulerService
from services.database_service import DatabaseService
import logging
from logging.handlers import RotatingFileHandler

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize Login Manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access the dashboard.'

# Initialize Services
db_service = DatabaseService()
email_service = EmailService()
classification_service = ClassificationService()
scheduler_service = SchedulerService(email_service, classification_service)

# User class for Flask-Login
class User(UserMixin):
    def __init__(self, user_id, username, role):
        self.id = user_id
        self.username = username
        self.role = role

@login_manager.user_loader
def load_user(user_id):
    user_data = db_service.get_user_by_id(user_id)
    if user_data:
        return User(user_data['user_id'], user_data['username'], user_data['role'])
    return None

# Configure Logging
if not app.debug:
    if not os.path.exists('logs'):
        os.mkdir('logs')
    file_handler = RotatingFileHandler('logs/email_monitor.log', maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
    app.logger.info('Email Monitor startup')

# Routes
@app.route('/')
@login_required
def dashboard():
    """Main dashboard route"""
    try:
        # Get dashboard statistics
        stats = db_service.get_dashboard_stats()
        applications = db_service.get_applications_summary()
        
        return render_template('dashboard.html', 
                             stats=stats, 
                             applications=applications,
                             current_user=current_user)
    except Exception as e:
        app.logger.error(f"Dashboard error: {str(e)}")
        flash('Error loading dashboard data', 'error')
        return render_template('dashboard.html', stats={}, applications=[])

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login route"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user_data = db_service.authenticate_user(username, password)
        if user_data:
            user = User(user_data['user_id'], user_data['username'], user_data['role'])
            login_user(user)
            session.permanent = True
            
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """Logout route"""
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

@app.route('/applications')
@login_required
def applications():
    """Applications listing page"""
    try:
        applications = db_service.get_applications_detailed()
        return render_template('applications.html', 
                             applications=applications,
                             current_user=current_user)
    except Exception as e:
        app.logger.error(f"Applications page error: {str(e)}")
        flash('Error loading applications data', 'error')
        return render_template('applications.html', applications=[])

@app.route('/application/<int:app_id>')
@login_required
def application_details(app_id):
    """Application details page"""
    try:
        application = db_service.get_application_by_id(app_id)
        emails = db_service.get_emails_by_application(app_id)
        
        if not application:
            flash('Application not found', 'error')
            return redirect(url_for('applications'))
            
        return render_template('application_details.html', 
                             application=application, 
                             emails=emails,
                             current_user=current_user)
    except Exception as e:
        app.logger.error(f"Application details error: {str(e)}")
        flash('Error loading application details', 'error')
        return redirect(url_for('applications'))

@app.route('/emails')
@login_required
def emails():
    """Email management page"""
    try:
        status_filter = request.args.get('status', 'all')
        priority_filter = request.args.get('priority', 'all')
        search_term = request.args.get('search', '')
        
        emails = db_service.get_emails_filtered(status_filter, priority_filter, search_term)
        
        return render_template('emails.html', 
                             emails=emails,
                             status_filter=status_filter,
                             priority_filter=priority_filter,
                             search_term=search_term,
                             current_user=current_user)
    except Exception as e:
        app.logger.error(f"Emails page error: {str(e)}")
        flash('Error loading emails data', 'error')
        return render_template('emails.html', emails=[])

@app.route('/users')
@login_required
def users():
    """User management page (Admin/Manager only)"""
    if current_user.role not in ['admin', 'manager']:
        flash('Access denied', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        users = db_service.get_all_users()
        return render_template('users.html', 
                             users=users,
                             current_user=current_user)
    except Exception as e:
        app.logger.error(f"Users page error: {str(e)}")
        flash('Error loading users data', 'error')
        return render_template('users.html', users=[])

# API Routes
@app.route('/api/refresh', methods=['POST'])
@login_required
def api_refresh():
    """Manually trigger data refresh"""
    try:
        # Trigger email fetch and classification
        result = scheduler_service.run_email_processing()
        
        if result['success']:
            return jsonify({
                'success': True, 
                'message': 'Data refreshed successfully',
                'emails_fetched': result.get('emails_fetched', 0),
                'emails_classified': result.get('emails_classified', 0)
            })
        else:
            return jsonify({
                'success': False, 
                'message': result.get('error', 'Refresh failed')
            }), 500
            
    except Exception as e:
        app.logger.error(f"Refresh API error: {str(e)}")
        return jsonify({
            'success': False, 
            'message': 'Internal server error'
        }), 500

@app.route('/api/email/<int:email_id>/details')
@login_required
def api_email_details(email_id):
    """Get detailed email information"""
    try:
        email = db_service.get_email_by_id(email_id)
        if email:
            return jsonify({
                'success': True,
                'email': email
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Email not found'
            }), 404
            
    except Exception as e:
        app.logger.error(f"Email details API error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Internal server error'
        }), 500

@app.route('/api/email/<int:email_id>/action', methods=['POST'])
@login_required
def api_email_action(email_id):
    """Mark email action as taken"""
    try:
        action = request.json.get('action')
        notes = request.json.get('notes', '')
        
        success = db_service.update_email_status(email_id, action, current_user.username, notes)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Email marked as {action}'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to update email status'
            }), 500
            
    except Exception as e:
        app.logger.error(f"Email action API error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Internal server error'
        }), 500

@app.route('/api/init-demo-data', methods=['POST'])
@login_required
def api_init_demo_data():
    """Initialize demo data (Admin only)"""
    if current_user.role != 'admin':
        return jsonify({
            'success': False,
            'message': 'Access denied'
        }), 403
    
    try:
        result = db_service.initialize_demo_data()
        return jsonify({
            'success': True,
            'message': 'Demo data initialized successfully',
            'applications_created': result.get('applications', 0),
            'emails_created': result.get('emails', 0)
        })
        
    except Exception as e:
        app.logger.error(f"Init demo data API error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to initialize demo data'
        }), 500

# Error Handlers
@app.errorhandler(404)
def not_found(error):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('errors/500.html'), 500

# Initialize database and start scheduler
if __name__ == '__main__':
    print("🚀 Starting Flask Email Monitor...")
    
    # Check if database file exists
    if not os.path.exists(Config.DATABASE_PATH):
        print(f"\n❌ Database file not found: {Config.DATABASE_PATH}")
        print(f"📖 Please create the .accdb file first using one of these methods:")
        print(f"   1. Run: create_database.bat")
        print(f"   2. Run: powershell create_empty_accdb.ps1")  
        print(f"   3. See: CREATE_ACCDB_MANUAL.md")
        input("\nPress Enter to exit...")
        exit(1)
    
    # Initialize database tables if they don't exist
    try:
        db_service.initialize_database()
        app.logger.info('Database initialized successfully')
        print("✅ Database connected and initialized")
    except Exception as e:
        app.logger.error(f"Database initialization error: {str(e)}")
        print(f"❌ Database error: {str(e)}")
        input("\nPress Enter to exit...")
        exit(1)
    
    # Start the scheduler
    try:
        scheduler_service.start()
        app.logger.info('Scheduler started successfully')
        print("✅ Scheduler started")
    except Exception as e:
        app.logger.error(f"Scheduler startup error: {str(e)}")
        print(f"⚠️ Scheduler warning: {str(e)}")
    
    print(f"🌐 Open browser to: http://localhost:5000")
    print(f"👤 Login: admin / admin123")
    print()
    
    # Run the Flask app
    try:
        app.run(debug=app.config['DEBUG'], host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n👋 Shutting down Flask Email Monitor...")
    except Exception as e:
        print(f"❌ Application error: {str(e)}")
        input("\nPress Enter to exit...")