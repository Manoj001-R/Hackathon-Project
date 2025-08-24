#!/usr/bin/env python3
"""
Deployment script for Creative Lens Photography Platform
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 11):
        print("❌ Python 3.11 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def install_dependencies():
    """Install project dependencies"""
    print("📦 Installing dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        sys.exit(1)

def check_environment_variables():
    """Check if required environment variables are set"""
    print("🔍 Checking environment variables...")
    
    required_vars = [
        "SUPABASE_URL",
        "SUPABASE_KEY",
        "SESSION_SECRET"
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.environ.get(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("\nPlease set the following environment variables:")
        for var in missing_vars:
            print(f"  - {var}")
        return False
    
    print("✅ All required environment variables are set")
    return True

def create_upload_directories():
    """Create necessary upload directories"""
    print("📁 Creating upload directories...")
    
    directories = [
        "static/uploads",
        "static/uploads/portfolio",
        "static/uploads/temp"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    print("✅ Upload directories created")

def test_database_connection():
    """Test database connection"""
    print("🔗 Testing database connection...")
    
    try:
        from app import app, db
        with app.app_context():
            # Try to connect to the database
            db.engine.execute("SELECT 1")
        print("✅ Database connection successful")
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def test_supabase_connection():
    """Test Supabase connection"""
    print("🔗 Testing Supabase connection...")
    
    try:
        from supabase_config import get_supabase_client
        client = get_supabase_client()
        
        # Try to access the storage bucket
        response = client.storage.list_buckets()
        print("✅ Supabase connection successful")
        return True
    except Exception as e:
        print(f"❌ Supabase connection failed: {e}")
        return False

def run_migrations():
    """Run database migrations"""
    print("🗄️ Running database migrations...")
    
    try:
        from app import app, db
        from models import User, PhotographerProfile, PortfolioItem, Booking, Review, Availability
        
        with app.app_context():
            db.create_all()
        print("✅ Database migrations completed")
        return True
    except Exception as e:
        print(f"❌ Database migrations failed: {e}")
        return False

def create_admin_user():
    """Create an admin user if needed"""
    print("👤 Checking for admin user...")
    
    try:
        from app import app, db
        from models import User
        
        with app.app_context():
            # Check if admin user exists
            admin_user = User.query.filter_by(user_type='admin').first()
            if not admin_user:
                print("⚠️ No admin user found. You'll need to create one manually.")
                print("   Set the user_type to 'admin' in the database for your user account.")
            else:
                print(f"✅ Admin user found: {admin_user.first_name} {admin_user.last_name}")
    except Exception as e:
        print(f"❌ Error checking admin user: {e}")

def main():
    """Main deployment function"""
    print("🚀 Creative Lens Deployment Script")
    print("=" * 40)
    
    # Check Python version
    check_python_version()
    
    # Install dependencies
    install_dependencies()
    
    # Check environment variables
    if not check_environment_variables():
        print("\n📝 Please set the required environment variables and run the script again.")
        sys.exit(1)
    
    # Create upload directories
    create_upload_directories()
    
    # Test connections
    db_ok = test_database_connection()
    supabase_ok = test_supabase_connection()
    
    if not db_ok or not supabase_ok:
        print("\n❌ Connection tests failed. Please check your configuration.")
        sys.exit(1)
    
    # Run migrations
    if not run_migrations():
        print("\n❌ Database setup failed.")
        sys.exit(1)
    
    # Check admin user
    create_admin_user()
    
    print("\n🎉 Deployment completed successfully!")
    print("\nNext steps:")
    print("1. Start the application: python main.py")
    print("2. Access the application at: http://localhost:5000")
    print("3. Create an admin user if needed")
    print("4. Set up your Supabase storage bucket policies")

if __name__ == "__main__":
    main()

