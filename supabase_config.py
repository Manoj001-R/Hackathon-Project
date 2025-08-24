import os
from supabase import create_client, Client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Supabase configuration
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("SUPABASE_URL and SUPABASE_KEY environment variables must be set")

# Initialize Supabase client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def get_supabase_client() -> Client:
    """Get the Supabase client instance."""
    return supabase

def upload_file_to_storage(bucket_name: str, file_path: str, file_data: bytes, content_type: str = None):
    """Upload a file to Supabase storage."""
    try:
        response = supabase.storage.from_(bucket_name).upload(
            path=file_path,
            file=file_data,
            file_options={"content-type": content_type} if content_type else None
        )
        return response
    except Exception as e:
        print(f"Error uploading file: {e}")
        return None

def get_file_url(bucket_name: str, file_path: str) -> str:
    """Get the public URL for a file in Supabase storage."""
    try:
        response = supabase.storage.from_(bucket_name).get_public_url(file_path)
        return response
    except Exception as e:
        print(f"Error getting file URL: {e}")
        return None

def delete_file_from_storage(bucket_name: str, file_path: str):
    """Delete a file from Supabase storage."""
    try:
        response = supabase.storage.from_(bucket_name).remove([file_path])
        return response
    except Exception as e:
        print(f"Error deleting file: {e}")
        return None

