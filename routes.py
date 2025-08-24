import os
from datetime import datetime, date
from flask import render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import current_user
from werkzeug.utils import secure_filename
from sqlalchemy import and_, or_

from app import app, db
from replit_auth import require_login, require_admin, make_replit_blueprint
from models import User, PhotographerProfile, PortfolioItem, Booking, Review, Availability

app.register_blueprint(make_replit_blueprint(), url_prefix="/auth")

# Make session permanent
@app.before_request
def make_session_permanent():
    session.permanent = True

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    # Get featured photographers for landing page
    featured_photographers = db.session.query(PhotographerProfile).filter_by(
        is_approved=True, is_active=True
    ).limit(6).all()
    
    return render_template('index.html', featured_photographers=featured_photographers)

@app.route('/dashboard')
@require_login
def dashboard():
    if current_user.user_type == 'admin':
        return redirect(url_for('admin_dashboard'))
    
    # Check if photographer needs to complete profile
    if current_user.user_type in ['photographer', 'videographer'] and not current_user.photographer_profile:
        return redirect(url_for('profile_setup'))
    
    recent_bookings = []
    if current_user.user_type == 'client':
        recent_bookings = Booking.query.filter_by(client_id=current_user.id).order_by(Booking.created_at.desc()).limit(5).all()
    else:
        recent_bookings = Booking.query.filter_by(photographer_id=current_user.id).order_by(Booking.created_at.desc()).limit(5).all()
    
    return render_template('dashboard.html', recent_bookings=recent_bookings)

@app.route('/profile/setup', methods=['GET', 'POST'])
@require_login
def profile_setup():
    if current_user.user_type not in ['photographer', 'videographer']:
        flash('Access denied. This page is for photographers and videographers only.', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        profile = PhotographerProfile(
            user_id=current_user.id,
            business_name=request.form.get('business_name'),
            specialty=request.form.get('specialty'),
            bio=request.form.get('bio'),
            location=request.form.get('location'),
            experience_years=int(request.form.get('experience_years', 0)),
            hourly_rate=float(request.form.get('hourly_rate', 0)),
            daily_rate=float(request.form.get('daily_rate', 0)),
            equipment_description=request.form.get('equipment_description'),
            services_offered=request.form.get('services_offered')
        )
        
        db.session.add(profile)
        db.session.commit()
        
        flash('Profile created successfully! It will be reviewed by an admin before going live.', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('profile_setup.html')

@app.route('/browse')
def browse_photographers():
    specialty = request.args.get('specialty', 'all')
    location = request.args.get('location', '')
    
    query = db.session.query(PhotographerProfile).filter_by(is_approved=True, is_active=True)
    
    if specialty != 'all':
        query = query.filter(PhotographerProfile.specialty == specialty)
    
    if location:
        query = query.filter(PhotographerProfile.location.ilike(f'%{location}%'))
    
    photographers = query.all()
    return render_template('browse_photographers.html', photographers=photographers, 
                         current_specialty=specialty, current_location=location)

@app.route('/photographer/<int:profile_id>')
def photographer_detail(profile_id):
    profile = PhotographerProfile.query.get_or_404(profile_id)
    
    if not profile.is_approved or not profile.is_active:
        flash('This photographer profile is not available.', 'error')
        return redirect(url_for('browse_photographers'))
    
    # Get portfolio items
    portfolio_items = PortfolioItem.query.filter_by(profile_id=profile_id).order_by(PortfolioItem.order_index).all()
    
    # Get reviews
    reviews = Review.query.filter_by(photographer_id=profile.user_id).order_by(Review.created_at.desc()).all()
    
    # Calculate average rating
    avg_rating = 0
    if reviews:
        avg_rating = sum(review.rating for review in reviews) / len(reviews)
    
    return render_template('photographer_detail.html', profile=profile, 
                         portfolio_items=portfolio_items, reviews=reviews, avg_rating=avg_rating)

@app.route('/book/<int:profile_id>', methods=['GET', 'POST'])
@require_login
def booking_form(profile_id):
    if current_user.user_type != 'client':
        flash('Only clients can make bookings.', 'error')
        return redirect(url_for('photographer_detail', profile_id=profile_id))
    
    profile = PhotographerProfile.query.get_or_404(profile_id)
    
    if request.method == 'POST':
        booking = Booking(
            client_id=current_user.id,
            photographer_id=profile.user_id,
            event_date=datetime.strptime(request.form.get('event_date'), '%Y-%m-%d').date(),
            start_time=datetime.strptime(request.form.get('start_time'), '%H:%M').time(),
            end_time=datetime.strptime(request.form.get('end_time'), '%H:%M').time(),
            event_type=request.form.get('event_type'),
            location=request.form.get('location'),
            description=request.form.get('description'),
            special_requirements=request.form.get('special_requirements'),
            estimated_cost=float(request.form.get('estimated_cost', 0))
        )
        
        db.session.add(booking)
        db.session.commit()
        
        flash('Booking request submitted successfully! You will be notified when it is reviewed.', 'success')
        return redirect(url_for('my_bookings'))
    
    return render_template('booking_form.html', profile=profile)

@app.route('/my-bookings')
@require_login
def my_bookings():
    if current_user.user_type == 'client':
        bookings = Booking.query.filter_by(client_id=current_user.id).order_by(Booking.created_at.desc()).all()
    else:
        bookings = Booking.query.filter_by(photographer_id=current_user.id).order_by(Booking.created_at.desc()).all()
    
    return render_template('my_bookings.html', bookings=bookings)

@app.route('/booking/<int:booking_id>/review', methods=['POST'])
@require_login
def submit_review(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    
    # Check if user is the client and booking is completed
    if current_user.id != booking.client_id or booking.status != 'completed':
        flash('You can only review completed bookings.', 'error')
        return redirect(url_for('my_bookings'))
    
    # Check if review already exists
    existing_review = Review.query.filter_by(booking_id=booking_id).first()
    if existing_review:
        flash('You have already reviewed this booking.', 'error')
        return redirect(url_for('my_bookings'))
    
    review = Review(
        booking_id=booking_id,
        client_id=current_user.id,
        photographer_id=booking.photographer_id,
        rating=int(request.form.get('rating')),
        comment=request.form.get('comment')
    )
    
    db.session.add(review)
    db.session.commit()
    
    flash('Review submitted successfully!', 'success')
    return redirect(url_for('my_bookings'))

@app.route('/admin')
@require_admin
def admin_dashboard():
    # Get pending approvals
    pending_profiles = PhotographerProfile.query.filter_by(is_approved=False).all()
    pending_bookings = Booking.query.filter_by(status='pending').all()
    
    # Get statistics
    total_photographers = PhotographerProfile.query.filter_by(is_approved=True).count()
    total_bookings = Booking.query.count()
    completed_bookings = Booking.query.filter_by(status='completed').count()
    
    return render_template('admin_dashboard.html', 
                         pending_profiles=pending_profiles,
                         pending_bookings=pending_bookings,
                         total_photographers=total_photographers,
                         total_bookings=total_bookings,
                         completed_bookings=completed_bookings)

@app.route('/admin/approve-profile/<int:profile_id>')
@require_admin
def approve_profile(profile_id):
    profile = PhotographerProfile.query.get_or_404(profile_id)
    profile.is_approved = True
    db.session.commit()
    
    flash(f'Profile for {profile.business_name} has been approved.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/reject-profile/<int:profile_id>')
@require_admin
def reject_profile(profile_id):
    profile = PhotographerProfile.query.get_or_404(profile_id)
    db.session.delete(profile)
    db.session.commit()
    
    flash('Profile has been rejected and removed.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/booking/<int:booking_id>/<action>')
@require_admin
def manage_booking(booking_id, action):
    booking = Booking.query.get_or_404(booking_id)
    
    if action == 'approve':
        booking.status = 'approved'
        flash('Booking has been approved.', 'success')
    elif action == 'reject':
        booking.status = 'rejected'
        flash('Booking has been rejected.', 'success')
    elif action == 'complete':
        booking.status = 'completed'
        flash('Booking has been marked as completed.', 'success')
    
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/set-user-type', methods=['POST'])
@require_login
def set_user_type():
    user_type = request.form.get('user_type')
    if user_type in ['client', 'photographer', 'videographer']:
        current_user.user_type = user_type
        db.session.commit()
        flash(f'Account type set to {user_type}.', 'success')
    
    return redirect(url_for('dashboard'))

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return render_template('403.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('403.html'), 500
