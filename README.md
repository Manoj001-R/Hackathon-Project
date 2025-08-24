# Creative Lens - Photography & Videography Booking Platform

A comprehensive web application for connecting clients with professional photographers and videographers. Built with Flask, Supabase, and modern web technologies.

## Features

### For Clients
- Browse photographer and videographer profiles
- View portfolios and reviews
- Send booking requests for specific dates
- Track booking status
- Rate and review completed sessions

### For Photographers/Videographers
- Create and manage professional profiles
- Upload portfolio items (photos/videos)
- Set pricing and availability
- Receive and manage booking requests
- Track earnings and reviews

### For Admins
- Approve/reject photographer profiles
- Manage booking approvals
- Monitor platform activity
- Full administrative control

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: Supabase (PostgreSQL)
- **Authentication**: Replit Auth (OAuth2)
- **File Storage**: Supabase Storage
- **Frontend**: Bootstrap 5, HTML5, CSS3, JavaScript
- **Deployment**: Replit

## Setup Instructions

### 1. Environment Variables

Create a `.env` file in the project root with the following variables:

```env
# Flask Configuration
SESSION_SECRET=your-super-secret-session-key-here
FLASK_ENV=development
FLASK_DEBUG=True

# Supabase Configuration
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your-supabase-anon-key-here

# Database Configuration (if using direct PostgreSQL connection)
DATABASE_URL=postgresql://postgres:your-password@db.your-project-id.supabase.co:5432/postgres

# Replit Configuration (for authentication)
REPL_ID=your-replit-id
ISSUER_URL=https://replit.com/oidc

# File Upload Configuration
MAX_CONTENT_LENGTH=16777216  # 16MB in bytes
UPLOAD_FOLDER=static/uploads
SUPABASE_STORAGE_BUCKET=portfolio-images
```

### 2. Supabase Setup

1. Create a new Supabase project at [supabase.com](https://supabase.com)
2. Get your project URL and anon key from the project settings
3. Create a storage bucket named `portfolio-images` with public access
4. Set up the following RLS (Row Level Security) policies:

#### Storage Policies
```sql
-- Allow authenticated users to upload files
CREATE POLICY "Allow authenticated uploads" ON storage.objects
FOR INSERT WITH CHECK (auth.role() = 'authenticated');

-- Allow public read access to portfolio images
CREATE POLICY "Allow public read access" ON storage.objects
FOR SELECT USING (bucket_id = 'portfolio-images');
```

### 3. Database Schema

The application uses SQLAlchemy models that will be automatically created. The main tables include:

- `users` - User accounts and authentication
- `photographer_profiles` - Photographer/videographer profiles
- `portfolio_items` - Portfolio images and videos
- `bookings` - Booking requests and status
- `reviews` - Client reviews and ratings
- `availability` - Photographer availability schedules

### 4. Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python main.py
```

The application will be available at `http://localhost:5000`

## Project Structure

```
ShutterBook/
├── app.py                 # Flask application configuration
├── main.py               # Application entry point
├── models.py             # SQLAlchemy database models
├── routes.py             # Flask routes and views
├── replit_auth.py        # Authentication system
├── supabase_config.py    # Supabase client configuration
├── pyproject.toml        # Project dependencies
├── templates/            # HTML templates
│   ├── base.html         # Base template
│   ├── index.html        # Landing page
│   ├── dashboard.html    # User dashboard
│   ├── browse_photographers.html
│   ├── photographer_detail.html
│   ├── booking_form.html
│   ├── my_bookings.html
│   ├── admin_dashboard.html
│   └── ...
├── static/               # Static files
│   ├── css/
│   │   └── style.css     # Custom styles
│   └── js/
│       └── main.js       # Custom JavaScript
└── README.md             # This file
```

## API Endpoints

### Public Routes
- `GET /` - Landing page
- `GET /browse` - Browse photographers
- `GET /photographer/<id>` - Photographer detail page
- `GET /auth/login` - Login page
- `GET /auth/logout` - Logout

### Protected Routes
- `GET /dashboard` - User dashboard
- `GET /my-bookings` - User's bookings
- `GET /profile/setup` - Profile setup (photographers)
- `GET /profile/edit` - Edit profile
- `POST /portfolio/add` - Add portfolio item
- `POST /portfolio/delete/<id>` - Delete portfolio item
- `POST /book/<id>` - Create booking
- `POST /booking/<id>/review` - Submit review

### Admin Routes
- `GET /admin` - Admin dashboard
- `GET /admin/approve-profile/<id>` - Approve profile
- `GET /admin/reject-profile/<id>` - Reject profile
- `GET /admin/booking/<id>/<action>` - Manage booking

## Security Features

- OAuth2 authentication via Replit
- Row Level Security (RLS) in Supabase
- File upload validation and sanitization
- CSRF protection
- Input validation and sanitization
- Secure file storage with Supabase

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions, please open an issue on the project repository.

