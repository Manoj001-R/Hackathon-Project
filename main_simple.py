from app_simple import app

if __name__ == "__main__":
    print("🚀 Starting Creative Lens (Simple Version - No Database)...")
    print("📍 Application will be available at: http://localhost:5000")
    print("🛑 Press Ctrl+C to stop the server")
    print("📝 Data will be saved to JSON files in the 'data' folder")
    
    try:
        app.run(host="0.0.0.0", port=5000, debug=True)
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
