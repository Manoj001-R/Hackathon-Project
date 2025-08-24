# Creative Lens Photography Platform

## Overview

Creative Lens is a photography and videography booking platform that connects clients with professional photographers and videographers. The platform allows clients to browse photographer profiles, view portfolios, submit booking requests, and manage their sessions. Photographers can create professional profiles, showcase their work, and manage incoming booking requests. The system includes an admin dashboard for managing photographer approvals and platform oversight.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Architecture
- **Framework**: Flask web application with SQLAlchemy ORM for database operations
- **Authentication**: Replit Auth integration with OAuth2 flow and Flask-Login for session management
- **Database Design**: Relational database with user accounts, photographer profiles, bookings, reviews, and portfolio management
- **File Handling**: Support for image uploads with size limits (16MB) stored in static/uploads directory

### Frontend Architecture
- **Template Engine**: Jinja2 templating with Bootstrap dark theme for responsive UI
- **Styling**: Bootstrap CSS framework with custom CSS overrides and Font Awesome icons
- **JavaScript**: Vanilla JavaScript for interactive features including form validation, image galleries, and search functionality

### Data Storage Solutions
- **Primary Database**: SQLAlchemy with environment-configurable database URL
- **File Storage**: Local file system for uploaded images and portfolio items
- **Session Storage**: Flask sessions with permanent session configuration

### Authentication and Authorization
- **OAuth Provider**: Replit Auth integration with custom OAuth storage implementation
- **User Management**: Flask-Login for session handling with role-based access control (client, photographer, admin)
- **Security**: Role-based route protection with decorators for admin and login requirements

### Core Data Models
- **User System**: Base user model with profile information and user type classification
- **Photographer Profiles**: Business information, specialties, rates, and approval status
- **Booking System**: Event-based booking requests with status tracking and client-photographer relationships
- **Portfolio Management**: Image showcase capabilities for photographer profiles
- **Review System**: Client feedback and rating system for photographers

## External Dependencies

### Required Services
- **Database**: PostgreSQL or compatible SQL database (configured via DATABASE_URL environment variable)
- **Authentication**: Replit Auth service for OAuth2 authentication flow
- **Session Management**: Requires SESSION_SECRET environment variable for secure session handling

### Third-Party Libraries
- **Flask Ecosystem**: Flask-SQLAlchemy, Flask-Login, Flask-Dance for OAuth integration
- **UI Framework**: Bootstrap CSS framework with dark theme variant
- **Icons**: Font Awesome icon library for UI elements
- **Security**: Werkzeug ProxyFix middleware for HTTPS URL generation

### Environment Configuration
- **DATABASE_URL**: Database connection string for SQLAlchemy
- **SESSION_SECRET**: Secret key for Flask session encryption
- **File Upload Settings**: Configurable upload directory and size limits

### Frontend Assets
- **CDN Dependencies**: Bootstrap CSS, Font Awesome icons served from external CDNs
- **Custom Assets**: Local CSS and JavaScript files for platform-specific functionality