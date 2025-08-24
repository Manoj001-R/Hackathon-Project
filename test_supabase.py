#!/usr/bin/env python3
"""
Test script to verify Supabase connection and configuration
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_environment_variables():
    """Test if required environment variables are set"""
    print("🔍 Testing environment variables...")
    
    required_vars = ['SUPABASE_URL', 'SUPABASE_KEY']
    missing_vars = []
    
    for var in required_vars:
        value = os.environ.get(var)
        if not value:
            missing_vars.append(var)
        else:
            print(f"✅ {var}: {value[:20]}..." if len(value) > 20 else f"✅ {var}: {value}")
    
    if missing_vars:
        print(f"❌ Missing variables: {', '.join(missing_vars)}")
        return False
    
    return True

def test_supabase_connection():
    """Test Supabase client connection"""
    print("\n🔗 Testing Supabase connection...")
    
    try:
        from supabase import create_client, Client
        
        url = os.environ.get("SUPABASE_URL")
        key = os.environ.get("SUPABASE_KEY")
        
        if not url or not key:
            print("❌ Missing Supabase credentials")
            return False
        
        # Create client
        supabase: Client = create_client(url, key)
        print("✅ Supabase client created successfully")
        
        # Test connection by listing buckets
        try:
            buckets = supabase.storage.list_buckets()
            print(f"✅ Found {len(buckets)} storage buckets")
            
            # Check if portfolio-images bucket exists
            bucket_names = [bucket['name'] for bucket in buckets]
            if 'portfolio-images' in bucket_names:
                print("✅ portfolio-images bucket found")
            else:
                print("⚠️ portfolio-images bucket not found - you may need to create it")
                
        except Exception as e:
            print(f"⚠️ Could not list buckets: {e}")
        
        return True
        
    except ImportError:
        print("❌ Supabase Python client not installed")
        print("   Run: pip install supabase")
        return False
    except Exception as e:
        print(f"❌ Supabase connection failed: {e}")
        return False

def test_database_connection():
    """Test database connection through Flask app"""
    print("\n🗄️ Testing database connection...")
    
    try:
        from app import app, db
        
        with app.app_context():
            # Test basic connection
            result = db.session.execute("SELECT 1 as test")
            print("✅ Database connection successful")
            
            # Test if tables exist
            try:
                from models import User
                user_count = User.query.count()
                print(f"✅ Database tables exist (Users: {user_count})")
            except Exception as e:
                print(f"⚠️ Tables may not exist yet: {e}")
                print("   Run the application to create tables automatically")
        
        return True
        
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def main():
    """Main test function"""
    print("🧪 Creative Lens - Supabase Connection Test")
    print("=" * 50)
    
    # Test environment variables
    env_ok = test_environment_variables()
    
    if not env_ok:
        print("\n❌ Environment variables not properly configured")
        print("Please check your .env file and ensure all required variables are set")
        sys.exit(1)
    
    # Test Supabase connection
    supabase_ok = test_supabase_connection()
    
    # Test database connection
    db_ok = test_database_connection()
    
    print("\n" + "=" * 50)
    if env_ok and supabase_ok and db_ok:
        print("🎉 All tests passed! Your Supabase connection is working correctly.")
        print("\nNext steps:")
        print("1. Run the application: python main.py")
        print("2. Access the app at: http://localhost:5000")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        if not supabase_ok:
            print("\nSupabase issues:")
            print("- Verify your SUPABASE_URL and SUPABASE_KEY in .env")
            print("- Check if your Supabase project is active")
            print("- Ensure you have the correct permissions")
        if not db_ok:
            print("\nDatabase issues:")
            print("- Check your DATABASE_URL if using direct connection")
            print("- Verify your Supabase database is accessible")

if __name__ == "__main__":
    main()

