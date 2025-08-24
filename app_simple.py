import os
import json
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.utils import secure_filename
from werkzeug.middleware.proxy_fix import ProxyFix
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "your-secret-key-here")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# File upload configuration
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['DATA_FOLDER'] = 'data'

# Create necessary directories
Path(app.config['UPLOAD_FOLDER']).mkdir(parents=True, exist_ok=True)
Path(app.config['DATA_FOLDER']).mkdir(parents=True, exist_ok=True)

# In-memory data storage (for demo purposes)
users = {}
photographer_profiles = {}
portfolio_items = {}
bookings = {}
reviews = {}

# Load data from files if they exist
def load_data():
    global users, photographer_profiles, portfolio_items, bookings, reviews
    
    data_files = {
        'users.json': users,
        'photographer_profiles.json': photographer_profiles,
        'portfolio_items.json': portfolio_items,
        'bookings.json': bookings,
        'reviews.json': reviews
    }
    
    for filename, data_dict in data_files.items():
        filepath = os.path.join(app.config['DATA_FOLDER'], filename)
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r') as f:
                    data_dict.update(json.load(f))
            except Exception as e:
                logging.error(f"Error loading {filename}: {e}")

# Save data to files
def save_data():
    data_files = {
        'users.json': users,
        'photographer_profiles.json': photographer_profiles,
        'portfolio_items.json': portfolio_items,
        'bookings.json': bookings,
        'reviews.json': reviews
    }
    
    for filename, data_dict in data_files.items():
        filepath = os.path.join(app.config['DATA_FOLDER'], filename)
        try:
            with open(filepath, 'w') as f:
                json.dump(data_dict, f, indent=2, default=str)
        except Exception as e:
            logging.error(f"Error saving {filename}: {e}")

# Load data on startup
load_data()

# Context processor to make current_user available in all templates
@app.context_processor
def inject_current_user():
    current_user = None
    if 'user_id' in session:
        current_user = users.get(session['user_id'])
    return dict(current_user=current_user)

# Helper function for date formatting
def format_date(date_string, format_type='short'):
    if not date_string:
        return ''
    try:
        from datetime import datetime
        dt = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        if format_type == 'short':
            return dt.strftime('%b %d, %Y')
        elif format_type == 'long':
            return dt.strftime('%A, %B %d, %Y')
        elif format_type == 'time':
            return dt.strftime('%I:%M %p')
        elif format_type == 'month_year':
            return dt.strftime('%B %Y')
        else:
            return dt.strftime('%B %d, %Y at %I:%M %p')
    except:
        return date_string

# Add format_date to template context
@app.context_processor
def inject_helpers():
    return dict(format_date=format_date)

# Simple authentication decorator
def require_login(f):
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

def require_admin(f):
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('login'))
        
        user_id = session['user_id']
        if user_id not in users or users[user_id].get('user_type') != 'admin':
            flash('Access denied. Admin privileges required.', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

# Routes
@app.route('/')
def index():
    # Get featured photographers for landing page
    featured_photographers = [
        profile for profile in photographer_profiles.values()
        if profile.get('is_approved', False) and profile.get('is_active', True)
    ][:6]
    
    return render_template('index.html', featured_photographers=featured_photographers)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        # Simple demo login - in real app, you'd check passwords
        for user_id, user in users.items():
            if user.get('email') == email:
                session['user_id'] = user_id
                session['user_type'] = user.get('user_type', 'client')
                flash(f'Welcome back, {user.get("first_name", "User")}!', 'success')
                return redirect(url_for('dashboard'))
        
        flash('Invalid email or password.', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        user_id = str(len(users) + 1)
        user = {
            'id': user_id,
            'email': request.form.get('email'),
            'first_name': request.form.get('first_name'),
            'last_name': request.form.get('last_name'),
            'user_type': request.form.get('user_type', 'client'),
            'created_at': datetime.now().isoformat()
        }
        
        users[user_id] = user
        save_data()
        
        session['user_id'] = user_id
        session['user_type'] = user['user_type']
        flash('Registration successful!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@require_login
def dashboard():
    user_id = session['user_id']
    user = users.get(user_id)
    
    if user.get('user_type') == 'admin':
        return redirect(url_for('admin_dashboard'))
    
    # Check if photographer needs to complete profile
    if user.get('user_type') in ['photographer', 'videographer']:
        profile_exists = any(
            profile.get('user_id') == user_id 
            for profile in photographer_profiles.values()
        )
        if not profile_exists:
            return redirect(url_for('profile_setup'))
    
    # Get recent bookings
    recent_bookings = []
    if user.get('user_type') == 'client':
        recent_bookings = [
            booking for booking in bookings.values()
            if booking.get('client_id') == user_id
        ][:5]
    else:
        recent_bookings = [
            booking for booking in bookings.values()
            if booking.get('photographer_id') == user_id
        ][:5]
    
    return render_template('dashboard.html', recent_bookings=recent_bookings, user=user)

@app.route('/profile/setup', methods=['GET', 'POST'])
@require_login
def profile_setup():
    user_id = session['user_id']
    user = users.get(user_id)
    
    if user.get('user_type') not in ['photographer', 'videographer']:
        flash('Access denied. This page is for photographers and videographers only.', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        profile_id = str(len(photographer_profiles) + 1)
        profile = {
            'id': profile_id,
            'user_id': user_id,
            'business_name': request.form.get('business_name'),
            'specialty': request.form.get('specialty'),
            'bio': request.form.get('bio'),
            'location': request.form.get('location'),
            'experience_years': int(request.form.get('experience_years', 0)),
            'hourly_rate': float(request.form.get('hourly_rate', 0)),
            'daily_rate': float(request.form.get('daily_rate', 0)),
            'equipment_description': request.form.get('equipment_description'),
            'services_offered': request.form.get('services_offered'),
            'is_approved': False,
            'is_active': True,
            'created_at': datetime.now().isoformat()
        }
        
        photographer_profiles[profile_id] = profile
        save_data()
        
        flash('Profile created successfully! It will be reviewed by an admin before going live.', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('profile_setup.html')

@app.route('/browse')
def browse_photographers():
    specialty = request.args.get('specialty', 'all')
    location = request.args.get('location', '')
    
    filtered_profiles = [
        profile for profile in photographer_profiles.values()
        if profile.get('is_approved', False) and profile.get('is_active', True)
    ]
    
    if specialty != 'all':
        filtered_profiles = [p for p in filtered_profiles if p.get('specialty') == specialty]
    
    if location:
        filtered_profiles = [p for p in filtered_profiles if location.lower() in p.get('location', '').lower()]
    
    return render_template('browse_photographers.html', 
                         photographers=filtered_profiles,
                         current_specialty=specialty, 
                         current_location=location)

@app.route('/photographer/<profile_id>')
def photographer_detail(profile_id):
    profile = photographer_profiles.get(profile_id)
    
    if not profile or not profile.get('is_approved') or not profile.get('is_active'):
        flash('This photographer profile is not available.', 'error')
        return redirect(url_for('browse_photographers'))
    
    # Get portfolio items
    portfolio_items_list = [
        item for item in portfolio_items.values()
        if item.get('profile_id') == profile_id
    ]
    
    # Get reviews
    reviews_list = [
        review for review in reviews.values()
        if review.get('photographer_id') == profile.get('user_id')
    ]
    
    # Calculate average rating
    avg_rating = 0
    if reviews_list:
        avg_rating = sum(review.get('rating', 0) for review in reviews_list) / len(reviews_list)
    
    return render_template('photographer_detail.html', 
                         profile=profile,
                         portfolio_items=portfolio_items_list, 
                         reviews=reviews_list, 
                         avg_rating=avg_rating)

@app.route('/book/<profile_id>', methods=['GET', 'POST'])
@require_login
def booking_form(profile_id):
    user_id = session['user_id']
    user = users.get(user_id)
    
    if user.get('user_type') != 'client':
        flash('Only clients can make bookings.', 'error')
        return redirect(url_for('photographer_detail', profile_id=profile_id))
    
    profile = photographer_profiles.get(profile_id)
    
    if not profile or not profile.get('is_approved') or not profile.get('is_active'):
        flash('This photographer is not available for bookings.', 'error')
        return redirect(url_for('browse_photographers'))
    
    if request.method == 'POST':
        booking_id = str(len(bookings) + 1)
        booking = {
            'id': booking_id,
            'client_id': user_id,
            'photographer_id': profile.get('user_id'),
            'event_date': request.form.get('event_date'),
            'start_time': request.form.get('start_time'),
            'end_time': request.form.get('end_time'),
            'event_type': request.form.get('event_type'),
            'location': request.form.get('location'),
            'description': request.form.get('description'),
            'special_requirements': request.form.get('special_requirements'),
            'estimated_cost': float(request.form.get('estimated_cost', 0)),
            'status': 'pending',
            'created_at': datetime.now().isoformat()
        }
        
        bookings[booking_id] = booking
        save_data()
        
        flash('Booking request submitted successfully! You will be notified when it is reviewed.', 'success')
        return redirect(url_for('my_bookings'))
    
    return render_template('booking_form.html', profile=profile)

@app.route('/my-bookings')
@require_login
def my_bookings():
    user_id = session['user_id']
    user = users.get(user_id)
    
    if user.get('user_type') == 'client':
        user_bookings = [
            booking for booking in bookings.values()
            if booking.get('client_id') == user_id
        ]
    else:
        user_bookings = [
            booking for booking in bookings.values()
            if booking.get('photographer_id') == user_id
        ]
    
    return render_template('my_bookings.html', bookings=user_bookings)

@app.route('/admin')
@require_admin
def admin_dashboard():
    # Get pending approvals
    pending_profiles = [
        profile for profile in photographer_profiles.values()
        if not profile.get('is_approved', False)
    ]
    
    pending_bookings = [
        booking for booking in bookings.values()
        if booking.get('status') == 'pending'
    ]
    
    # Get statistics
    total_photographers = len([
        profile for profile in photographer_profiles.values()
        if profile.get('is_approved', False)
    ])
    total_bookings = len(bookings)
    completed_bookings = len([
        booking for booking in bookings.values()
        if booking.get('status') == 'completed'
    ])
    
    return render_template('admin_dashboard.html',
                         pending_profiles=pending_profiles,
                         pending_bookings=pending_bookings,
                         total_photographers=total_photographers,
                         total_bookings=total_bookings,
                         completed_bookings=completed_bookings)

@app.route('/admin/approve-profile/<profile_id>')
@require_admin
def approve_profile(profile_id):
    if profile_id in photographer_profiles:
        photographer_profiles[profile_id]['is_approved'] = True
        save_data()
        flash(f'Profile has been approved.', 'success')
    else:
        flash('Profile not found.', 'error')
    
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/booking/<booking_id>/<action>')
@require_admin
def manage_booking(booking_id, action):
    if booking_id in bookings:
        if action == 'approve':
            bookings[booking_id]['status'] = 'approved'
            flash('Booking has been approved.', 'success')
        elif action == 'reject':
            bookings[booking_id]['status'] = 'rejected'
            flash('Booking has been rejected.', 'success')
        elif action == 'complete':
            bookings[booking_id]['status'] = 'completed'
            flash('Booking has been marked as completed.', 'success')
        
        save_data()
    else:
        flash('Booking not found.', 'error')
    
    return redirect(url_for('admin_dashboard'))

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return render_template('403.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('403.html'), 500

if __name__ == "__main__":
    print("🚀 Starting Creative Lens (Simple Version)...")
    print("📍 Application will be available at: http://localhost:5000")
    print("🛑 Press Ctrl+C to stop the server")
    
    try:
        app.run(host="0.0.0.0", port=5000, debug=True)
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
