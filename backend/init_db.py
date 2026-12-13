"""
Database initialization script
Run this to create the database and tables
"""
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def init_database():
    """Initialize database with all tables"""
    try:
        print("🔧 Initializing database...")
        
        # Import after adding to path
        from app.database import create_tables
        from app.models.user import User
        from app.models.analysis import Analysis
        
        print("📊 Creating database tables...")
        create_tables()
        
        print("\n✅ Database initialized successfully!")
        print("\n📋 Tables created:")
        print("  ✓ users")
        print("  ✓ analyses")
        print("\n💾 Database file: presentation_analyzer.db")
        print("\n🚀 You can now start the application with: python run.py")
        
    except ImportError as e:
        print(f"\n❌ Import Error: {e}")
        print("\nTroubleshooting steps:")
        print("1. Make sure you're in the 'backend' directory")
        print("2. Run: python setup_structure.py")
        print("3. Check that all model files exist in app/models/")
        print("4. Ensure virtual environment is activated")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    init_database()