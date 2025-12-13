from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session, send_file
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import json
import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from datetime import datetime
import base64
from io import BytesIO
import pdfkit
from jinja2 import Template

app = Flask(__name__)
app.config['SECRET_KEY'] = 'barangay-system-secret-key-2024'

# IMPORTANT: Disable session cookie persistence
app.config['SESSION_COOKIE_SECURE'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['REMEMBER_COOKIE_DURATION'] = 0  # Don't remember login
app.config['REMEMBER_COOKIE_REFRESH_EACH_REQUEST'] = False

# Setup Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'error'

# User model
class User(UserMixin):
    def __init__(self, id, username, email, role='resident', password=None):
        self.id = id
        self.username = username
        self.email = email
        self.role = role
        self.password = password
    
    @staticmethod
    def get(user_id):
        users = load_users()
        for user_data in users:
            if str(user_data['id']) == str(user_id):
                return User(
                    user_data['id'],
                    user_data['username'],
                    user_data['email'],
                    user_data['role'],
                    user_data.get('password')
                )
        return None

# Data storage functions
def load_users():
    try:
        with open('data/users.json', 'r') as f:
            return json.load(f)
    except:
        return []

def save_users(users):
    with open('data/users.json', 'w') as f:
        json.dump(users, f, indent=2)

def load_requests():
    try:
        with open('data/requests.json', 'r') as f:
            return json.load(f)
    except:
        return []

def save_requests(requests):
    with open('data/requests.json', 'w') as f:
        json.dump(requests, f, indent=2)

def load_reports():
    try:
        with open('data/reports.json', 'r') as f:
            return json.load(f)
    except:
        return []

def save_reports(reports):
    with open('data/reports.json', 'w') as f:
        json.dump(reports, f, indent=2)

def load_announcements():
    try:
        with open('data/announcements.json', 'r') as f:
            return json.load(f)
    except:
        return []

def save_announcements(announcements):
    with open('data/announcements.json', 'w') as f:
        json.dump(announcements, f, indent=2)

def load_officials():
    try:
        with open('data/officials.json', 'r') as f:
            return json.load(f)
    except:
        return []

@login_manager.user_loader
def load_user(user_id):
    users = load_users()
    for user in users:
        if str(user['id']) == str(user_id):
            return User(user['id'], user['username'], user['email'], user['role'])
    return None

# Helper function to check admin access
def check_admin():
    if not current_user.is_authenticated or current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return False
    return True

# Routes
@app.route('/')
def index():
    # Check if user is authenticated
    if current_user.is_authenticated:
        # If admin, redirect to admin dashboard
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        # If regular user, show homepage with announcements
        announcements = load_announcements()
        recent_announcements = announcements[-3:] if len(announcements) > 3 else announcements
        return render_template('index.html', announcements=recent_announcements)
    else:
        # Not logged in, redirect to login
        return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    # If already logged in, redirect appropriately
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        users = load_users()
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username or not password:
            flash('Username and password are required!', 'error')
            return render_template('login.html')
        
        for user in users:
            if user['username'] == username and user['password'] == password:
                user_obj = User(user['id'], user['username'], user['email'], user['role'])
                login_user(user_obj, remember=False)  # IMPORTANT: remember=False
                flash('Login successful!', 'success')
                
                if user['role'] == 'admin':
                    return redirect(url_for('admin_dashboard'))
                return redirect(url_for('index'))
        
        flash('Invalid username or password', 'error')
        return render_template('login.html')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        users = load_users()
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        
        # Validation
        if not username or not email or not password or not confirm_password:
            flash('All fields are required!', 'error')
            return render_template('signup.html')
        
        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return render_template('signup.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long!', 'error')
            return render_template('signup.html')
        
        # Check if username already exists
        for user in users:
            if user['username'] == username:
                flash('Username already exists!', 'error')
                return render_template('signup.html')
        
        # Check if email already exists
        for user in users:
            if user['email'] == email:
                flash('Email already registered!', 'error')
                return render_template('signup.html')
        
        # Create new user
        new_user = {
            'id': len(users) + 1,
            'username': username,
            'email': email,
            'password': password,
            'role': 'resident',
            'full_name': request.form.get('full_name', '').strip(),
            'phone': request.form.get('phone', '').strip(),
            'address': request.form.get('address', '').strip(),
            'created_at': datetime.now().isoformat()
        }
        
        users.append(new_user)
        save_users(users)
        
        flash('Account created successfully! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('signup.html')

# FIXED LOGOUT ROUTE - WORKING VERSION
@app.route('/logout')
@login_required
def logout():
    try:
        username = current_user.username
        print(f"DEBUG: Logging out user: {username}")
        
        # Force logout by clearing everything
        logout_user()
        
        # Clear Flask session
        session.clear()
        
        # Create response to clear cookies
        response = redirect(url_for('login'))
        
        # Clear session cookie
        response.delete_cookie('session')
        response.delete_cookie('remember_token')
        
        flash('Logged out successfully!', 'success')
        print(f"DEBUG: User {username} logged out successfully")
        return response
        
    except Exception as e:
        print(f"ERROR during logout: {str(e)}")
        flash('Error during logout', 'error')
        return redirect(url_for('login'))

# Announcements Routes
@app.route('/announcements')
def announcements():
    announcements_list = load_announcements()
    # Sort announcements by date (newest first)
    announcements_list.sort(key=lambda x: x.get('date', ''), reverse=True)
    return render_template('services/announcements.html', announcements=announcements_list)

@app.route('/add_announcement', methods=['POST'])
@login_required
def add_announcement():
    if current_user.role != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        # Get data from form or JSON
        if request.is_json:
            data = request.json
        else:
            data = request.form.to_dict()
        
        # Validate required fields
        if not data.get('title') or not data.get('content'):
            return jsonify({
                'success': False, 
                'message': 'Title and content are required'
            }), 400
        
        announcements = load_announcements()
        new_announcement = {
            'id': len(announcements) + 1,
            'title': data['title'],
            'content': data['content'],
            'type': data.get('type', 'general'),
            'author': current_user.username,
            'date': datetime.now().isoformat(),
            'priority': data.get('priority', 'normal')
        }
        announcements.append(new_announcement)
        save_announcements(announcements)
        
        return jsonify({
            'success': True, 
            'message': 'Announcement added',
            'announcement_id': new_announcement['id']
        })
        
    except Exception as e:
        print(f"Error adding announcement: {str(e)}")
        return jsonify({
            'success': False, 
            'message': f'Error adding announcement: {str(e)}'
        }), 500

# Services Routes
@app.route('/services')
@login_required
def services():
    return render_template('services/services.html')

@app.route('/submit_request', methods=['POST'])
@login_required
def submit_request():
    try:
        # Get data from form or JSON
        if request.is_json:
            data = request.json
        else:
            data = request.form.to_dict()
        
        requests = load_requests()
        new_request = {
            'id': len(requests) + 1,
            'user_id': current_user.id,
            'username': current_user.username,
            'service_type': data.get('service_type', ''),
            'details': data.get('details', data.get('purpose', '')),
            'status': 'pending',
            'date': datetime.now().isoformat(),
            'urgency': data.get('urgency', 'normal'),
            'preferred_date': data.get('preferred_date'),
            'request_type': 'service'
        }
        
        # Handle file attachment if present
        if 'attachment' in request.files:
            file = request.files['attachment']
            if file and file.filename:
                # Convert file to base64 for storage
                file_data = file.read()
                new_request['attachment'] = {
                    'filename': file.filename,
                    'data': base64.b64encode(file_data).decode('utf-8'),
                    'content_type': file.content_type
                }
        elif data.get('attachment'):
            new_request['attachment'] = data.get('attachment')
        
        requests.append(new_request)
        save_requests(requests)
        
        return jsonify({
            'success': True, 
            'message': 'Request submitted successfully',
            'request_id': new_request['id']
        })
        
    except Exception as e:
        print(f"Error submitting request: {str(e)}")
        return jsonify({
            'success': False, 
            'message': f'Error submitting request: {str(e)}'
        }), 500

@app.route('/user_requests')
@login_required
def user_requests():
    services = load_requests()
    reports = load_reports()
    
    # Get user's services
    user_services = []
    for req in services:
        if req.get('user_id') == current_user.id:
            req_copy = req.copy()
            req_copy['type'] = 'service'
            req_copy['display_type'] = req_copy.get('service_type', 'Service Request').replace('_', ' ').title()
            req_copy['details'] = req_copy.get('details', '')
            user_services.append(req_copy)
    
    # Get user's reports
    user_reports = []
    for rep in reports:
        if rep.get('user_id') == current_user.id:
            rep_copy = rep.copy()
            rep_copy['type'] = 'report'
            rep_copy['display_type'] = rep_copy.get('type', 'Incident Report').replace('_', ' ').title()
            rep_copy['details'] = rep_copy.get('description', '')
            user_reports.append(rep_copy)
    
    # Combine and sort by date (newest first)
    all_requests = user_services + user_reports
    all_requests.sort(key=lambda x: x.get('date', ''), reverse=True)
    
    return jsonify(all_requests)

# Reports Routes
@app.route('/reports')
@login_required
def reports_page():
    return render_template('services/reports.html')

@app.route('/submit_report', methods=['POST'])
@login_required
def submit_report():
    try:
        # Get data from form or JSON
        if request.is_json:
            data = request.json
        else:
            data = request.form.to_dict()
        
        reports = load_reports()
        new_report = {
            'id': len(reports) + 1,
            'user_id': current_user.id,
            'username': current_user.username,
            'type': data.get('type', ''),
            'description': data.get('description', ''),
            'location': data.get('location', ''),
            'status': 'pending',
            'date': datetime.now().isoformat(),
            'urgency': data.get('urgency', 'medium'),
            'contact': data.get('contact'),
            'incident_datetime': data.get('incident_datetime'),
            'request_type': 'report'
        }
        
        # Handle media files if present
        media_files = []
        if 'media' in request.files:
            files = request.files.getlist('media')
            for file in files:
                if file and file.filename:
                    file_data = file.read()
                    media_files.append({
                        'filename': file.filename,
                        'data': base64.b64encode(file_data).decode('utf-8'),
                        'content_type': file.content_type
                    })
        elif data.get('media'):
            media_files = data.get('media')
        
        new_report['media'] = media_files
        reports.append(new_report)
        save_reports(reports)
        
        return jsonify({
            'success': True, 
            'message': 'Report submitted successfully',
            'report_id': new_report['id']
        })
        
    except Exception as e:
        print(f"Error submitting report: {str(e)}")
        return jsonify({
            'success': False, 
            'message': f'Error submitting report: {str(e)}'
        }), 500

# Directory Routes
@app.route('/directory')
def directory():
    officials = load_officials()
    return render_template('services/directory.html', officials=officials)

# Programs Routes
@app.route('/programs')
def programs():
    programs_data = [
        {
            'name': 'Health Programs',
            'icon': 'fas fa-heartbeat',
            'items': ['Vaccination Drive', 'Medical Check-ups', 'Feeding Program']
        },
        {
            'name': 'Youth Programs',
            'icon': 'fas fa-users',
            'items': ['Sports Activities', 'Skills Training', 'Scholarships']
        },
        {
            'name': 'Senior Citizens',
            'icon': 'fas fa-wheelchair',
            'items': ['Monthly Pension', 'Medical Assistance', 'Social Activities']
        }
    ]
    return render_template('services/programs.html', programs=programs_data)

# Profile Routes
@app.route('/profile')
@login_required
def profile():
    users = load_users()
    user_data = next((u for u in users if u['id'] == current_user.id), None)
    return render_template('profile.html', user=user_data)

# ============================================
# ADMIN ROUTES
# ============================================

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if not check_admin():
        return redirect(url_for('index'))
    
    requests = load_requests()
    reports = load_reports()
    users = load_users()
    announcements = load_announcements()
    
    stats = {
        'total_requests': len(requests),
        'pending_requests': len([r for r in requests if r['status'] == 'pending']),
        'total_reports': len(reports),
        'pending_reports': len([r for r in reports if r['status'] == 'pending']),
        'total_users': len(users),
        'total_residents': len([u for u in users if u['role'] == 'resident']),
        'total_announcements': len(announcements)
    }
    
    return render_template('admin/dashboard.html', stats=stats)

@app.route('/admin/requests')
@login_required
def admin_requests():
    if not check_admin():
        return redirect(url_for('index'))
    
    requests = load_requests()
    return render_template('admin/requests.html', requests=requests)

@app.route('/admin/analytics')
@login_required
def admin_analytics():
    if not check_admin():
        return redirect(url_for('index'))
    
    requests = load_requests()
    reports = load_reports()
    users = load_users()
    
    # Convert to pandas DataFrame
    df_requests = pd.DataFrame(requests)
    df_reports = pd.DataFrame(reports)
    
    # Create charts
    plt.figure(figsize=(12, 10))
    
    # Service types distribution
    plt.subplot(2, 2, 1)
    if not df_requests.empty and 'service_type' in df_requests.columns:
        service_counts = df_requests['service_type'].value_counts()
        plt.pie(service_counts.values, labels=service_counts.index, autopct='%1.1f%%')
        plt.title('Service Requests Distribution')
    else:
        plt.text(0.5, 0.5, 'No data available', ha='center', va='center')
        plt.title('Service Requests Distribution')
    
    # Status distribution
    plt.subplot(2, 2, 2)
    if not df_requests.empty and 'status' in df_requests.columns:
        status_counts = df_requests['status'].value_counts()
        plt.bar(status_counts.index, status_counts.values, color=['#FFA500', '#4CAF50', '#F44336'])
        plt.title('Request Status Distribution')
        plt.xticks(rotation=45)
    else:
        plt.text(0.5, 0.5, 'No data available', ha='center', va='center')
        plt.title('Request Status Distribution')
    
    # Report types
    plt.subplot(2, 2, 3)
    if not df_reports.empty and 'type' in df_reports.columns:
        report_counts = df_reports['type'].value_counts()
        plt.barh(list(report_counts.index), list(report_counts.values))
        plt.title('Report Types')
    else:
        plt.text(0.5, 0.5, 'No data available', ha='center', va='center')
        plt.title('Report Types')
    
    # Daily requests trend
    plt.subplot(2, 2, 4)
    if not df_requests.empty and 'date' in df_requests.columns:
        try:
            df_requests['date'] = pd.to_datetime(df_requests['date'])
            daily_requests = df_requests.groupby(df_requests['date'].dt.date).size()
            plt.plot(daily_requests.index, daily_requests.values)
            plt.title('Daily Requests Trend')
            plt.xticks(rotation=45)
        except:
            plt.text(0.5, 0.5, 'Error processing dates', ha='center', va='center')
            plt.title('Daily Requests Trend')
    else:
        plt.text(0.5, 0.5, 'No data available', ha='center', va='center')
        plt.title('Daily Requests Trend')
    
    plt.tight_layout()
    
    # Save chart to base64
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100)
    buffer.seek(0)
    image_png = buffer.getvalue()
    buffer.close()
    
    graphic = base64.b64encode(image_png).decode('utf-8')
    
    # Calculate statistics
    stats = {
        'total_requests': len(requests),
        'pending': len([r for r in requests if r['status'] == 'pending']),
        'approved': len([r for r in requests if r['status'] == 'approved']),
        'rejected': len([r for r in requests if r['status'] == 'rejected']),
        'total_reports': len(reports),
        'total_users': len(users)
    }
    
    # Get recent activity
    recent_requests = sorted(requests, key=lambda x: x.get('date', ''), reverse=True)[:10]
    
    return render_template('admin/analytics.html', 
                         chart=graphic, 
                         stats=stats,
                         recent_requests=recent_requests)

@app.route('/admin/update_request/<int:request_id>', methods=['POST'])
@login_required
def update_request(request_id):
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    requests = load_requests()
    data = request.json
    
    for req in requests:
        if req['id'] == request_id:
            req['status'] = data['status']
            req['admin_notes'] = data.get('notes', '')
            req['processed_by'] = current_user.username
            req['processed_at'] = datetime.now().isoformat()
            
            # If approved, generate document ID
            if data['status'] == 'approved' and 'document_id' not in req:
                from datetime import datetime, timedelta
                doc_id = f"DOC-{datetime.now().strftime('%Y%m%d')}-{request_id:03d}"
                req['document_id'] = doc_id
                req['issuance_date'] = datetime.now().isoformat()
                req['expiry_date'] = (datetime.now() + timedelta(days=180)).isoformat()
            
            break
    
    save_requests(requests)
    return jsonify({'success': True, 'message': f'Request {data["status"]} successfully'})

@app.route('/admin/reports')
@login_required
def admin_reports():
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    reports = load_reports()
    return render_template('admin/reports.html', reports=reports)

@app.route('/admin/users')
@login_required
def admin_users():
    if not check_admin():
        return redirect(url_for('index'))
    
    users = load_users()
    return render_template('admin/users.html', users=users)

@app.route('/admin/announcements')
@login_required
def admin_announcements():
    if not check_admin():
        return redirect(url_for('index'))
    
    announcements = load_announcements()
    # Sort announcements by date (newest first)
    announcements.sort(key=lambda x: x.get('date', ''), reverse=True)
    # Use the same template as user announcements
    return render_template('services/announcements.html', announcements=announcements)

# ============================================
# ADMIN API ROUTES
# ============================================

@app.route('/admin/get_request/<int:request_id>')
@login_required
def get_request(request_id):
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    requests = load_requests()
    request_data = next((r for r in requests if r['id'] == request_id), None)
    
    if request_data:
        return jsonify(request_data)
    return jsonify({'error': 'Request not found'}), 404

@app.route('/admin/get_user/<int:user_id>')
@login_required
def get_user(user_id):
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    users = load_users()
    user = next((u for u in users if u['id'] == user_id), None)
    
    if user:
        # Don't return password
        user_copy = user.copy()
        if 'password' in user_copy:
            del user_copy['password']
        return jsonify(user_copy)
    return jsonify({'error': 'User not found'}), 404

@app.route('/admin/update_user/<int:user_id>', methods=['POST'])
@login_required
def update_user(user_id):
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    users = load_users()
    data = request.json
    
    for user in users:
        if user['id'] == user_id:
            if data.get('full_name'):
                user['full_name'] = data['full_name']
            if data.get('email'):
                user['email'] = data['email']
            if data.get('phone'):
                user['phone'] = data['phone']
            if data.get('address'):
                user['address'] = data['address']
            if data.get('role'):
                user['role'] = data['role']
            if data.get('reset_password') and data.get('new_password'):
                user['password'] = data['new_password']
            break
    
    save_users(users)
    return jsonify({'success': True, 'message': 'User updated successfully'})

@app.route('/admin/get_report/<int:report_id>')
@login_required
def get_report(report_id):
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    reports = load_reports()
    report = next((r for r in reports if r['id'] == report_id), None)
    
    if report:
        return jsonify(report)
    return jsonify({'error': 'Report not found'}), 404

@app.route('/admin/update_report/<int:report_id>', methods=['POST'])
@login_required
def update_report_status(report_id):
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    reports = load_reports()
    data = request.json
    
    for report in reports:
        if report['id'] == report_id:
            report['status'] = data.get('status', report['status'])
            report['investigator'] = data.get('investigator', report.get('investigator', ''))
            report['investigation_notes'] = data.get('investigation_notes', report.get('investigation_notes', ''))
            report['resolution_details'] = data.get('resolution_details', report.get('resolution_details', ''))
            report['resolved_at'] = datetime.now().isoformat() if data.get('status') == 'resolved' else report.get('resolved_at')
            break
    
    save_reports(reports)
    return jsonify({'success': True, 'message': 'Report updated successfully'})

@app.route('/admin/delete_user/<int:user_id>', methods=['POST'])
@login_required
def delete_user(user_id):
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    users = load_users()
    
    # Don't allow deleting admin users
    user_to_delete = next((u for u in users if u['id'] == user_id), None)
    if user_to_delete and user_to_delete['role'] == 'admin':
        return jsonify({'error': 'Cannot delete admin users'}), 400
    
    users = [u for u in users if u['id'] != user_id]
    save_users(users)
    
    return jsonify({'success': True, 'message': 'User deleted successfully'})

# ============================================
# ANNOUNCEMENT MANAGEMENT ROUTES
# ============================================

@app.route('/admin/get_announcement/<int:announcement_id>')
@login_required
def get_announcement(announcement_id):
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    announcements = load_announcements()
    announcement = next((a for a in announcements if a['id'] == announcement_id), None)
    
    if announcement:
        return jsonify(announcement)
    return jsonify({'error': 'Announcement not found'}), 404

@app.route('/admin/update_announcement/<int:announcement_id>', methods=['POST'])
@login_required
def update_announcement(announcement_id):
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.json
        announcements = load_announcements()
        
        for announcement in announcements:
            if announcement['id'] == announcement_id:
                if data.get('title'):
                    announcement['title'] = data['title']
                if data.get('content'):
                    announcement['content'] = data['content']
                if data.get('type'):
                    announcement['type'] = data['type']
                if data.get('priority'):
                    announcement['priority'] = data['priority']
                announcement['updated_at'] = datetime.now().isoformat()
                announcement['updated_by'] = current_user.username
                break
        
        save_announcements(announcements)
        return jsonify({'success': True, 'message': 'Announcement updated successfully'})
        
    except Exception as e:
        print(f"Error updating announcement: {str(e)}")
        return jsonify({'success': False, 'message': f'Error updating announcement: {str(e)}'}), 500

@app.route('/admin/delete_announcement/<int:announcement_id>', methods=['POST'])
@login_required
def delete_announcement(announcement_id):
    if not check_admin():
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        announcements = load_announcements()
        announcement = next((a for a in announcements if a['id'] == announcement_id), None)
        
        if not announcement:
            return jsonify({'success': False, 'message': 'Announcement not found'}), 404
        
        # Remove the announcement
        announcements = [a for a in announcements if a['id'] != announcement_id]
        save_announcements(announcements)
        
        return jsonify({'success': True, 'message': 'Announcement deleted successfully'})
        
    except Exception as e:
        print(f"Error deleting announcement: {str(e)}")
        return jsonify({'success': False, 'message': f'Error deleting announcement: {str(e)}'}), 500

# ============================================
# DOCUMENT PRINTING & DOWNLOAD ROUTES
# ============================================

@app.route('/documents')
@login_required
def documents():
    """User's documents page"""
    requests = load_requests()
    user_documents = []
    
    for req in requests:
        if req.get('user_id') == current_user.id and req.get('status') == 'approved':
            # Format dates nicely
            req_copy = req.copy()
            
            # Convert dates to readable format
            if 'date' in req_copy:
                req_copy['formatted_date'] = format_date(req_copy['date'])
            if 'processed_at' in req_copy:
                req_copy['formatted_processed'] = format_date(req_copy['processed_at'])
            if 'issuance_date' in req_copy:
                req_copy['formatted_issuance'] = format_date(req_copy['issuance_date'])
            if 'expiry_date' in req_copy:
                req_copy['formatted_expiry'] = format_date(req_copy['expiry_date'])
            
            user_documents.append(req_copy)
    
    # Sort by date (newest first)
    user_documents.sort(key=lambda x: x.get('date', ''), reverse=True)
    
    return render_template('services/documents.html', documents=user_documents)

@app.route('/view_document/<int:request_id>')
@login_required
def view_document(request_id):
    """View document template"""
    requests = load_requests()
    request_data = next((r for r in requests if r['id'] == request_id), None)
    
    if not request_data:
        flash('Document not found', 'error')
        return redirect(url_for('documents'))
    
    # Check if user owns this document or is admin
    if request_data.get('user_id') != current_user.id and current_user.role != 'admin':
        flash('Access denied', 'error')
        return redirect(url_for('documents'))
    
    # Check if document is approved
    if request_data.get('status') != 'approved':
        flash('Document not approved yet', 'error')
        return redirect(url_for('documents'))
    
    # Get user info
    users = load_users()
    user_info = next((u for u in users if u['id'] == request_data['user_id']), {})
    
    # Format dates
    from datetime import datetime
    today = datetime.now().strftime("%B %d, %Y")
    
    # Prepare document data
    document_data = {
        'document_id': request_data.get('document_id', f"DOC-{request_id:03d}"),
        'service_type': request_data.get('service_type', '').replace('_', ' ').title(),
        'user_name': user_info.get('full_name', request_data.get('username', '')),
        'user_address': user_info.get('address', 'Not specified'),
        'purpose': request_data.get('details', ''),
        'issuance_date': format_date(request_data.get('issuance_date', '')),
        'expiry_date': format_date(request_data.get('expiry_date', '')),
        'today_date': today,
        'barangay_name': 'BARANGAY SAN JOSE',
        'barangay_captain': 'JUAN DELA CRUZ',
        'processed_by': request_data.get('processed_by', 'Barangay Official')
    }
    
    return render_template('services/document_template.html', **document_data)  # FIXED PATH

@app.route('/print_document/<int:request_id>')
@login_required
def print_document(request_id):
    """Print document directly"""
    requests = load_requests()
    request_data = next((r for r in requests if r['id'] == request_id), None)
    
    if not request_data:
        flash('Document not found', 'error')
        return redirect(url_for('documents'))
    
    # Check if user owns this document or is admin
    if request_data.get('user_id') != current_user.id and current_user.role != 'admin':
        flash('Access denied', 'error')
        return redirect(url_for('documents'))
    
    # Check if document is approved
    if request_data.get('status') != 'approved':
        flash('Document not approved yet', 'error')
        return redirect(url_for('documents'))
    
    # Get user info
    users = load_users()
    user_info = next((u for u in users if u['id'] == request_data['user_id']), {})
    
    # Format dates
    from datetime import datetime
    today = datetime.now().strftime("%B %d, %Y")
    
    # Prepare document data
    document_data = {
        'document_id': request_data.get('document_id', f"DOC-{request_id:03d}"),
        'service_type': request_data.get('service_type', '').replace('_', ' ').title(),
        'user_name': user_info.get('full_name', request_data.get('username', '')),
        'user_address': user_info.get('address', 'Not specified'),
        'purpose': request_data.get('details', ''),
        'issuance_date': format_date(request_data.get('issuance_date', '')),
        'expiry_date': format_date(request_data.get('expiry_date', '')),
        'today_date': today,
        'barangay_name': 'BARANGAY SAN JOSE',
        'barangay_captain': 'JUAN DELA CRUZ',
        'processed_by': request_data.get('processed_by', 'Barangay Official')
    }
    
    return render_template('services/print_template.html', **document_data)  # FIXED PATH

@app.route('/download_document/<int:request_id>')
@login_required
def download_document(request_id):
    """Download document as PDF (placeholder)"""
    # For now, redirect to print page
    # In a real implementation, you would generate PDF using pdfkit or similar
    flash('PDF download feature will be available soon. Please use print function.', 'info')
    return redirect(url_for('print_document', request_id=request_id))

def format_date(date_string):
    """Format ISO date string to readable format"""
    if not date_string:
        return "Not specified"
    
    try:
        from datetime import datetime
        dt = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        return dt.strftime("%B %d, %Y")
    except:
        return date_string

if __name__ == '__main__':
    # Create directories if they don't exist
    os.makedirs('data', exist_ok=True)
    os.makedirs('templates/admin', exist_ok=True)
    os.makedirs('templates/services', exist_ok=True)
    # REMOVED: os.makedirs('templates/documents', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    
    # Initialize data files if they don't exist
    if not os.path.exists('data/users.json'):
        with open('data/users.json', 'w') as f:
            json.dump([
                {
                    "id": 1,
                    "username": "admin",
                    "email": "admin@barangay.com",
                    "password": "admin123",
                    "role": "admin",
                    "full_name": "Barangay Administrator",
                    "address": "Barangay Hall",
                    "phone": "09123456789",
                    "created_at": "2024-01-01T00:00:00"
                }
            ], f, indent=2)
    
    if not os.path.exists('data/requests.json'):
        with open('data/requests.json', 'w') as f:
            json.dump([], f, indent=2)
    
    if not os.path.exists('data/reports.json'):
        with open('data/reports.json', 'w') as f:
            json.dump([], f, indent=2)
    
    if not os.path.exists('data/announcements.json'):
        with open('data/announcements.json', 'w') as f:
            json.dump([
                {
                    "id": 1,
                    "title": "Welcome to Barangay System",
                    "content": "This is the official barangay management system. Please register to access services.",
                    "type": "welcome",
                    "author": "admin",
                    "date": "2024-01-01T10:00:00",
                    "priority": "high"
                },
                {
                    "id": 2,
                    "title": "Community Clean-up Drive",
                    "content": "Join us this Saturday for our monthly community clean-up drive. Meet at the barangay hall at 7:00 AM. Bring your own gloves and water.",
                    "type": "event",
                    "author": "admin",
                    "date": "2024-01-10T09:00:00",
                    "priority": "normal"
                },
                {
                    "id": 3,
                    "title": "Water Interruption Notice",
                    "content": "There will be a water service interruption on January 15, 2024 from 8:00 AM to 5:00 PM for pipeline maintenance. Please store water beforehand.",
                    "type": "maintenance",
                    "author": "admin",
                    "date": "2024-01-05T14:00:00",
                    "priority": "high"
                }
            ], f, indent=2)
    
    if not os.path.exists('data/officials.json'):
        with open('data/officials.json', 'w') as f:
            json.dump([
                {
                    "name": "Juan Dela Cruz",
                    "position": "Barangay Captain",
                    "phone": "09123456789",
                    "email": "captain@barangay.com",
                    "office_hours": "Mon-Fri, 8AM-5PM",
                    "photo": ""
                },
                {
                    "name": "Maria Santos",
                    "position": "Barangay Secretary",
                    "phone": "09123456788",
                    "email": "secretary@barangay.com",
                    "office_hours": "Mon-Fri, 9AM-4PM",
                    "photo": ""
                }
            ], f, indent=2)
    
    print("=" * 60)
    print("BARANGAY SYSTEM STARTED")
    print("=" * 60)
    print("Login URL: http://127.0.0.1:5000/login")
    print("Admin login: username='admin', password='admin123'")
    print("=" * 60)
    print("Admin Dashboard: http://127.0.0.1:5000/admin/dashboard")
    print("Documents Page: http://127.0.0.1:5000/documents")
    print("=" * 60)
    
    app.run(debug=True, port=5000)