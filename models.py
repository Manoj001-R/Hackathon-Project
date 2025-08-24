from datetime import datetime
from app import db
from flask_dance.consumer.storage.sqla import OAuthConsumerMixin
from flask_login import UserMixin
from sqlalchemy import UniqueConstraint

# (IMPORTANT) This table is mandatory for Replit Auth, don't drop it.
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.String, primary_key=True)
    email = db.Column(db.String, unique=True, nullable=True)
    first_name = db.Column(db.String, nullable=True)
    last_name = db.Column(db.String, nullable=True)
    profile_image_url = db.Column(db.String, nullable=True)
    user_type = db.Column(db.String, default='client')  # 'client', 'photographer', 'admin'
    
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Relationships
    photographer_profile = db.relationship('PhotographerProfile', back_populates='user', uselist=False)
    bookings_made = db.relationship('Booking', foreign_keys='Booking.client_id', back_populates='client')
    bookings_received = db.relationship('Booking', foreign_keys='Booking.photographer_id', back_populates='photographer')
    reviews_given = db.relationship('Review', foreign_keys='Review.client_id', back_populates='client')
    reviews_received = db.relationship('Review', foreign_keys='Review.photographer_id', back_populates='photographer')

# (IMPORTANT) This table is mandatory for Replit Auth, don't drop it.
class OAuth(OAuthConsumerMixin, db.Model):
    user_id = db.Column(db.String, db.ForeignKey(User.id))
    browser_session_key = db.Column(db.String, nullable=False)
    user = db.relationship(User)

    __table_args__ = (UniqueConstraint(
        'user_id',
        'browser_session_key',
        'provider',
        name='uq_user_browser_session_key_provider',
    ),)

class PhotographerProfile(db.Model):
    __tablename__ = 'photographer_profiles'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String, db.ForeignKey('users.id'), nullable=False)
    business_name = db.Column(db.String(200), nullable=False)
    specialty = db.Column(db.String(100), nullable=False)  # 'photographer', 'videographer', 'both'
    bio = db.Column(db.Text)
    location = db.Column(db.String(200))
    experience_years = db.Column(db.Integer)
    hourly_rate = db.Column(db.Float)
    daily_rate = db.Column(db.Float)
    equipment_description = db.Column(db.Text)
    services_offered = db.Column(db.Text)
    is_approved = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Relationships
    user = db.relationship('User', back_populates='photographer_profile')
    portfolio_items = db.relationship('PortfolioItem', back_populates='profile', cascade='all, delete-orphan')
    availability = db.relationship('Availability', back_populates='profile', cascade='all, delete-orphan')

class PortfolioItem(db.Model):
    __tablename__ = 'portfolio_items'
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey('photographer_profiles.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    image_url = db.Column(db.String(500), nullable=False)
    item_type = db.Column(db.String(50), nullable=False)  # 'photo', 'video'
    order_index = db.Column(db.Integer, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # Relationships
    profile = db.relationship('PhotographerProfile', back_populates='portfolio_items')

class Availability(db.Model):
    __tablename__ = 'availability'
    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey('photographer_profiles.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    is_available = db.Column(db.Boolean, default=True)
    
    # Relationships
    profile = db.relationship('PhotographerProfile', back_populates='availability')

class Booking(db.Model):
    __tablename__ = 'bookings'
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.String, db.ForeignKey('users.id'), nullable=False)
    photographer_id = db.Column(db.String, db.ForeignKey('users.id'), nullable=False)
    event_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    event_type = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(300), nullable=False)
    description = db.Column(db.Text)
    special_requirements = db.Column(db.Text)
    estimated_cost = db.Column(db.Float)
    status = db.Column(db.String(50), default='pending')  # 'pending', 'approved', 'rejected', 'completed', 'cancelled'
    admin_notes = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Relationships
    client = db.relationship('User', foreign_keys=[client_id], back_populates='bookings_made')
    photographer = db.relationship('User', foreign_keys=[photographer_id], back_populates='bookings_received')
    review = db.relationship('Review', back_populates='booking', uselist=False)

class Review(db.Model):
    __tablename__ = 'reviews'
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    client_id = db.Column(db.String, db.ForeignKey('users.id'), nullable=False)
    photographer_id = db.Column(db.String, db.ForeignKey('users.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1-5 stars
    comment = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # Relationships
    booking = db.relationship('Booking', back_populates='review')
    client = db.relationship('User', foreign_keys=[client_id], back_populates='reviews_given')
    photographer = db.relationship('User', foreign_keys=[photographer_id], back_populates='reviews_received')
