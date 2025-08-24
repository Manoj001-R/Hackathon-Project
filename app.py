import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.DEBUG)

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "your-secret-key-here")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)  # needed for url_for to generate with https

# Configure Supabase database
database_url = os.environ.get("DATABASE_URL")

# If DATABASE_URL is not set, try to construct it from Supabase credentials
if not database_url:
    supabase_url = os.environ.get("SUPABASE_URL")
    supabase_key = os.environ.get("SUPABASE_KEY")
    
    if supabase_url and supabase_key:
        # Extract project reference from Supabase URL
        # Example: https://abcdefghijklmnop.supabase.co -> abcdefghijklmnop
        project_ref = supabase_url.split('//')[1].split('.')[0]
        
        # For development, you can use the anon key as password
        # In production, use the actual database password
        database_url = f"postgresql://postgres:{supabase_key}@db.{project_ref}.supabase.co:5432/postgres"
        print(f"Constructed database URL: postgresql://postgres:***@db.{project_ref}.supabase.co:5432/postgres")
    else:
        print("Warning: No DATABASE_URL or Supabase credentials found")
        # Fallback to SQLite for development
        database_url = "sqlite:///creative_lens.db"
        print("Using SQLite fallback database")

if not database_url:
    raise RuntimeError("No database configuration found. Please set DATABASE_URL or Supabase credentials.")

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# File upload configuration
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# Supabase storage configuration
app.config['SUPABASE_STORAGE_BUCKET'] = 'portfolio-images'

# initialize the app with the extension, flask-sqlalchemy >= 3.0.x
db.init_app(app)

with app.app_context():
    # Make sure to import the models here or their tables won't be created
    import models  # noqa: F401
    try:
        db.create_all()
        logging.info("Database tables created successfully")
    except Exception as e:
        logging.error(f"Error creating database tables: {e}")
        # Continue without creating tables if there's an error
