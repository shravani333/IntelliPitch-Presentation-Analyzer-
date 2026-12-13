"""
Setup script to create all necessary directories and __init__.py files
Run this before starting the application
"""
import os

def create_directory_structure():
    """Create all necessary directories and __init__.py files"""
    
    # Define the structure
    directories = [
        'app',
        'app/models',
        'app/routes',
        'app/services',
        'app/schemas',
        'app/utils',
        'uploads',
        'reports',
    ]
    
    # Create directories
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
    # Create __init__.py files
    init_files = {
        'app/__init__.py': '"""\nPresentation Analyzer Application\n"""',
        
        'app/models/__init__.py': '''"""
Database Models
"""
from .user import User
from .analysis import Analysis

__all__ = ['User', 'Analysis']
''',
        
        'app/routes/__init__.py': '''"""
API Routes
"""
from . import auth, analysis

__all__ = ['auth', 'analysis']
''',
        
        'app/services/__init__.py': '''"""
Business Logic Services
"""
from .whisper_service import WhisperService
from .ppt_service import PPTService
from .analysis_service import AnalysisService
from .pdf_service import PDFService

__all__ = ['WhisperService', 'PPTService', 'AnalysisService', 'PDFService']
''',
        
        'app/schemas/__init__.py': '''"""
Pydantic Schemas
"""
from .user import User, UserCreate, UserLogin, Token, TokenData
from .analysis import AnalysisCreate, AnalysisResponse, AnalysisSummary, SlideAnalysis

__all__ = [
    'User', 'UserCreate', 'UserLogin', 'Token', 'TokenData',
    'AnalysisCreate', 'AnalysisResponse', 'AnalysisSummary', 'SlideAnalysis'
]
''',
        
        'app/utils/__init__.py': '''"""
Utility Functions
"""
from .auth import (
    verify_password,
    get_password_hash,
    create_access_token,
    get_current_user,
    get_current_active_user
)

__all__ = [
    'verify_password',
    'get_password_hash',
    'create_access_token',
    'get_current_user',
    'get_current_active_user'
]
'''
    }
    
    # Create __init__.py files
    for filepath, content in init_files.items():
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"✅ Created file: {filepath}")
    
    print("\n✨ Directory structure created successfully!")
    print("\nNext steps:")
    print("1. Make sure all model, route, service, and schema files are in place")
    print("2. Run: python init_db.py")
    print("3. Run: python run.py")

if __name__ == "__main__":
    create_directory_structure()