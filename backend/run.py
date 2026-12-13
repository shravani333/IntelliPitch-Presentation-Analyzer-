"""
Simple script to run the application
Usage: python run.py
"""
import uvicorn
import os
import sys

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_setup():
    """Check if the application is properly set up"""
    issues = []
    
    # Check if database exists
    if not os.path.exists('presentation_analyzer.db'):
        issues.append("Database not initialized. Run: python init_db.py")
    
    # Check if necessary directories exist
    if not os.path.exists('uploads'):
        os.makedirs('uploads', exist_ok=True)
        print("✅ Created uploads directory")
    
    if not os.path.exists('reports'):
        os.makedirs('reports', exist_ok=True)
        print("✅ Created reports directory")
    
    # Check if app directory exists
    if not os.path.exists('app'):
        issues.append("App directory not found. Make sure you're in the backend folder")
    
    return issues

def main():
    print("=" * 60)
    print("🎯 Presentation Analyzer API")
    print("=" * 60)
    
    # Check setup
    issues = check_setup()
    if issues:
        print("\n⚠️  Setup Issues Found:")
        for issue in issues:
            print(f"  - {issue}")
        print("\nPlease fix these issues before starting the application.")
        sys.exit(1)
    
    try:
        # Try importing to verify everything is set up
        from app.config import get_settings
        settings = get_settings()
        
        print(f"📍 Running on: http://localhost:8000")
        print(f"📚 API Docs: http://localhost:8000/docs")
        print(f"💾 Database: SQLite (presentation_analyzer.db)")
        print(f"📁 Upload Dir: {settings.UPLOAD_DIR}")
        print(f"📄 Reports Dir: {settings.REPORTS_DIR}")
        print("=" * 60)
        print()
        
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except ImportError as e:
        print(f"\n❌ Import Error: {e}")
        print("\nTroubleshooting steps:")
        print("1. Run: python setup_structure.py")
        print("2. Run: python init_db.py")
        print("3. Make sure all required files are in place")
        print("4. Check that virtual environment is activated")
        print("5. Run: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()