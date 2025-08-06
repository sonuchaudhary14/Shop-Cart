#!/usr/bin/env python
"""
Setup script for ShopCart Django project.
This script automates the initial setup process.
"""

import os
import sys
import subprocess
import django
from pathlib import Path

def run_command(command, description):
    """Run a shell command and handle errors."""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error during {description}: {e}")
        print(f"Error output: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True

def setup_django():
    """Setup Django environment."""
    # Add the project directory to Python path
    project_dir = Path(__file__).parent
    sys.path.insert(0, str(project_dir))
    
    # Set Django settings
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shopcart.settings')
    
    # Configure Django
    django.setup()

def create_directories():
    """Create necessary directories."""
    directories = [
        'media',
        'media/products',
        'media/categories',
        'static/images',
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")

def main():
    """Main setup function."""
    print("🚀 Welcome to ShopCart Setup!")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Install dependencies
    if not run_command("pip install -r requirements.txt", "Installing dependencies"):
        print("❌ Failed to install dependencies. Please check your Python environment.")
        sys.exit(1)
    
    # Setup Django
    setup_django()
    
    # Run Django migrations
    if not run_command("python manage.py makemigrations", "Creating database migrations"):
        print("❌ Failed to create migrations.")
        sys.exit(1)
    
    if not run_command("python manage.py migrate", "Applying database migrations"):
        print("❌ Failed to apply migrations.")
        sys.exit(1)
    
    # Create superuser (optional)
    print("\n👤 Create a superuser account (optional)")
    print("You can skip this step and create one later with: python manage.py createsuperuser")
    create_superuser = input("Create superuser now? (y/n): ").lower().strip()
    
    if create_superuser == 'y':
        run_command("python manage.py createsuperuser", "Creating superuser")
    
    # Populate sample data
    print("\n📦 Populate database with sample data (optional)")
    populate_data = input("Add sample products and categories? (y/n): ").lower().strip()
    
    if populate_data == 'y':
        run_command("python manage.py populate_data", "Populating sample data")
    
    print("\n" + "=" * 50)
    print("🎉 ShopCart setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Start the development server: python manage.py runserver")
    print("2. Open your browser and go to: http://127.0.0.1:8000")
    print("3. Access admin panel at: http://127.0.0.1:8000/admin")
    print("\n📚 For more information, check the README.md file")
    print("=" * 50)

if __name__ == "__main__":
    main() 