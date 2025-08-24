#!/usr/bin/env python3
"""
Debug script to check environment variables
"""

import os
from pathlib import Path

print("🔍 Debug Environment Variables")
print("=" * 40)

# Check current working directory
print(f"Current working directory: {os.getcwd()}")

# Check if .env file exists
env_file = Path(".env")
print(f".env file exists: {env_file.exists()}")
print(f".env file path: {env_file.absolute()}")

# List all files in current directory
print("\nFiles in current directory:")
for file in os.listdir("."):
    if file.startswith("."):
        print(f"  {file}")

# Try to load .env file manually
try:
    from dotenv import load_dotenv
    print("\nTrying to load .env file...")
    load_dotenv()
    print("✅ dotenv loaded successfully")
except ImportError:
    print("❌ python-dotenv not installed")
    print("Run: pip install python-dotenv")
except Exception as e:
    print(f"❌ Error loading .env: {e}")

# Check environment variables
print("\nEnvironment variables:")
supabase_url = os.environ.get("SUPABASE_URL")
supabase_key = os.environ.get("SUPABASE_KEY")

print(f"SUPABASE_URL: {'✅ Set' if supabase_url else '❌ Not set'}")
if supabase_url:
    print(f"  Value: {supabase_url[:30]}...")

print(f"SUPABASE_KEY: {'✅ Set' if supabase_key else '❌ Not set'}")
if supabase_key:
    print(f"  Value: {supabase_key[:30]}...")

# Try to read .env file directly
print("\nReading .env file directly:")
try:
    with open(".env", "r") as f:
        content = f.read()
        print("✅ .env file content:")
        for line in content.split('\n'):
            if line.strip() and not line.startswith('#'):
                if 'KEY' in line or 'URL' in line:
                    # Hide sensitive parts
                    if '=' in line:
                        key, value = line.split('=', 1)
                        if len(value) > 20:
                            print(f"  {key}={value[:20]}...")
                        else:
                            print(f"  {key}={value}")
                else:
                    print(f"  {line}")
except FileNotFoundError:
    print("❌ .env file not found")
except Exception as e:
    print(f"❌ Error reading .env: {e}")

print("\n" + "=" * 40)
print("Debug complete!")
