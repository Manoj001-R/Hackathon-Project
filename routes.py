import os
import uuid
from datetime import datetime, date
from flask import render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import current_user
from werkzeug.utils import secure_filename
from sqlalchemy import and_, or_

from app import app, db
from replit_auth import require_login, require_admin, make_replit_blueprint
from models import User, PhotographerProfile, PortfolioItem, Booking, Review, Availability
from supabase_config import upload_file_to_storage, get_file_url, delete_file_from_storage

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
    
    if not profile.is_approved or not profile.is_active:
        flash('This photographer is not available for bookings.', 'error')
        return redirect(url_for('browse_photographers'))
    
    if request.method == 'POST':
        try:
            # Validate required fields
            required_fields = ['event_date', 'start_time', 'end_time', 'event_type', 'location']
            for field in required_fields:
                if not request.form.get(field):
                    flash(f'{field.replace("_", " ").title()} is required.', 'error')
                    return render_template('booking_form.html', profile=profile)
            
            # Validate date
            event_date = datetime.strptime(request.form.get('event_date'), '%Y-%m-%d').date()
            if event_date < date.today():
                flash('Event date cannot be in the past.', 'error')
                return render_template('booking_form.html', profile=profile)
            
            # Validate time
            start_time = datetime.strptime(request.form.get('start_time'), '%H:%M').time()
            end_time = datetime.strptime(request.form.get('end_time'), '%H:%M').time()
            if start_time >= end_time:
                flash('End time must be after start time.', 'error')
                return render_template('booking_form.html', profile=profile)
            
            # Check for conflicting bookings
            conflicting_booking = Booking.query.filter(
                and_(
                    Booking.photographer_id == profile.user_id,
                    Booking.event_date == event_date,
                    Booking.status.in_(['pending', 'approved']),
                    or_(
                        and_(Booking.start_time <= start_time, Booking.end_time > start_time),
                        and_(Booking.start_time < end_time, Booking.end_time >= end_time),
                        and_(Booking.start_time >= start_time, Booking.end_time <= end_time)
                    )
                )
            ).first()
            
            if conflicting_booking:
                flash('This time slot is not available. Please choose a different time.', 'error')
                return render_template('booking_form.html', profile=profile)
            
            booking = Booking(
                client_id=current_user.id,
                photographer_id=profile.user_id,
                event_date=event_date,
                start_time=start_time,
                end_time=end_time,
                event_type=request.form.get('event_type'),
                location=request.form.get('location'),
                description=request.form.get('description', '').strip(),
                special_requirements=request.form.get('special_requirements', '').strip(),
                estimated_cost=float(request.form.get('estimated_cost', 0))
            )
            
            db.session.add(booking)
            db.session.commit()
            
            flash('Booking request submitted successfully! You will be notified when it is reviewed.', 'success')
            return redirect(url_for('my_bookings'))
            
        except ValueError as e:
            flash('Please check your input and try again.', 'error')
            return render_template('booking_form.html', profile=profile)
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while creating your booking. Please try again.', 'error')
            return render_template('booking_form.html', profile=profile)
    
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
    try:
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
        
        # Validate rating
        rating = request.form.get('rating')
        if not rating or not rating.isdigit() or int(rating) < 1 or int(rating) > 5:
            flash('Please provide a valid rating between 1 and 5.', 'error')
            return redirect(url_for('my_bookings'))
        
        review = Review(
            booking_id=booking_id,
            client_id=current_user.id,
            photographer_id=booking.photographer_id,
            rating=int(rating),
            comment=request.form.get('comment', '').strip()
        )
        
        db.session.add(review)
        db.session.commit()
        
        flash('Review submitted successfully!', 'success')
        return redirect(url_for('my_bookings'))
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while submitting your review. Please try again.', 'error')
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

@app.route('/portfolio/add', methods=['POST'])
@require_login
def add_portfolio_item():
    if not current_user.photographer_profile:
        flash('You need to create a photographer profile first.', 'error')
        return redirect(url_for('dashboard'))
    
    if 'image' not in request.files:
        flash('No image file selected.', 'error')
        return redirect(url_for('dashboard'))
    
    file = request.files['image']
    if file.filename == '':
        flash('No image file selected.', 'error')
        return redirect(url_for('dashboard'))
    
    if file:
        # Generate unique filename
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        
        # Upload to Supabase storage
        bucket_name = app.config['SUPABASE_STORAGE_BUCKET']
        file_data = file.read()
        
        upload_result = upload_file_to_storage(
            bucket_name=bucket_name,
            file_path=unique_filename,
            file_data=file_data,
            content_type=file.content_type
        )
        
        if upload_result:
            # Get the public URL
            image_url = get_file_url(bucket_name, unique_filename)
            
            # Create portfolio item
            portfolio_item = PortfolioItem(
                profile_id=current_user.photographer_profile.id,
                title=request.form.get('title', 'Untitled'),
                description=request.form.get('description', ''),
                image_url=image_url,
                item_type=request.form.get('item_type', 'photo'),
                order_index=request.form.get('order_index', 0)
            )
            
            db.session.add(portfolio_item)
            db.session.commit()
            
            flash('Portfolio item added successfully!', 'success')
        else:
            flash('Failed to upload image. Please try again.', 'error')
    
    return redirect(url_for('dashboard'))

@app.route('/portfolio/delete/<int:item_id>', methods=['POST'])
@require_login
def delete_portfolio_item(item_id):
    portfolio_item = PortfolioItem.query.get_or_404(item_id)
    
    # Check if user owns this portfolio item
    if portfolio_item.profile.user_id != current_user.id:
        flash('You can only delete your own portfolio items.', 'error')
        return redirect(url_for('dashboard'))
    
    # Delete from Supabase storage
    if portfolio_item.image_url:
        # Extract filename from URL
        filename = portfolio_item.image_url.split('/')[-1]
        bucket_name = app.config['SUPABASE_STORAGE_BUCKET']
        delete_file_from_storage(bucket_name, filename)
    
    # Delete from database
    db.session.delete(portfolio_item)
    db.session.commit()
    
    flash('Portfolio item deleted successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/profile/edit', methods=['GET', 'POST'])
@require_login
def edit_profile():
    if not current_user.photographer_profile:
        flash('You need to create a photographer profile first.', 'error')
        return redirect(url_for('profile_setup'))
    
    if request.method == 'POST':
        profile = current_user.photographer_profile
        profile.business_name = request.form.get('business_name')
        profile.specialty = request.form.get('specialty')
        profile.bio = request.form.get('bio')
        profile.location = request.form.get('location')
        profile.experience_years = int(request.form.get('experience_years', 0))
        profile.hourly_rate = float(request.form.get('hourly_rate', 0))
        profile.daily_rate = float(request.form.get('daily_rate', 0))
        profile.equipment_description = request.form.get('equipment_description')
        profile.services_offered = request.form.get('services_offered')
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('edit_profile.html', profile=current_user.photographer_profile)

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return render_template('403.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('403.html'), 500
