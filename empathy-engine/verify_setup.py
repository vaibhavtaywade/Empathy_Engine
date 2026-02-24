#!/usr/bin/env python3
"""
The Empathy Engine - Setup Verification Script
Validates installation and core functionality
"""

import sys
import os
from pathlib import Path

def check_python_version():
    """Check Python version."""
    print("┌─ Checking Python Version...")
    version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    if sys.version_info >= (3, 8):
        print(f"✓ Python {version} (OK)")
        return True
    else:
        print(f"✗ Python {version} (requires 3.8+)")
        return False

def check_dependencies():
    """Check required Python packages."""
    print("\n┌─ Checking Dependencies...")
    
    required_packages = [
        ('flask', 'Flask'),
        ('transformers', 'Transformers'),
        ('torch', 'PyTorch'),
        ('pyttsx3', 'pyttsx3'),
        ('numpy', 'NumPy'),
    ]
    
    all_installed = True
    for import_name, display_name in required_packages:
        try:
            __import__(import_name)
            print(f"  ✓ {display_name}")
        except ImportError:
            print(f"  ✗ {display_name} (not installed)")
            all_installed = False
    
    return all_installed

def check_project_structure():
    """Check if all project directories and files exist."""
    print("\n┌─ Checking Project Structure...")
    
    base_dir = Path(__file__).parent
    required_items = {
        'directories': [
            'app',
            'app/templates',
            'app/static',
            'outputs',
        ],
        'files': [
            'app/__init__.py',
            'app/emotion_detector.py',
            'app/voice_modulator.py',
            'app/templates/index.html',
            'app/templates/about.html',
            'app/static/style.css',
            'app/static/script.js',
            'main.py',
            'run_server.py',
            'requirements.txt',
            'README.md',
        ]
    }
    
    all_exist = True
    
    # Check directories
    for dir_name in required_items['directories']:
        dir_path = base_dir / dir_name
        if dir_path.exists() and dir_path.is_dir():
            print(f"  ✓ {dir_name}/")
        else:
            print(f"  ✗ {dir_name}/ (missing)")
            all_exist = False
    
    # Check files
    for file_name in required_items['files']:
        file_path = base_dir / file_name
        if file_path.exists() and file_path.is_file():
            size_kb = file_path.stat().st_size / 1024
            print(f"  ✓ {file_name} ({size_kb:.1f}KB)")
        else:
            print(f"  ✗ {file_name} (missing)")
            all_exist = False
    
    return all_exist

def check_module_imports():
    """Test importing the core modules."""
    print("\n┌─ Checking Module Imports...")
    
    try:
        print("  Testing: from app.emotion_detector import EmotionDetector")
        from app.emotion_detector import EmotionDetector
        print("  ✓ EmotionDetector imported")
    except Exception as e:
        print(f"  ✗ Failed to import EmotionDetector: {e}")
        return False
    
    try:
        print("  Testing: from app.voice_modulator import TextToSpeechService")
        from app.voice_modulator import TextToSpeechService
        print("  ✓ TextToSpeechService imported")
    except Exception as e:
        print(f"  ✗ Failed to import TextToSpeechService: {e}")
        return False
    
    return True

def print_summary(results):
    """Print verification summary."""
    print("\n" + "=" * 50)
    print("VERIFICATION SUMMARY")
    print("=" * 50)
    
    if all(results.values()):
        print("✓ All checks passed!")
        print("\nYou can now run:")
        print("  • python main.py --cli      (Interactive CLI)")
        print("  • python main.py --server   (Web server)")
        print("  • python main.py            (Default: Web server)")
        return 0
    else:
        print("✗ Some checks failed!")
        print("\nFailed checks:")
        for check_name, result in results.items():
            if not result:
                print(f"  • {check_name}")
        print("\nFix the issues and try again.")
        return 1

def main():
    """Run all verification checks."""
    print("=" * 50)
    print("THE EMPATHY ENGINE - SETUP VERIFICATION")
    print("=" * 50)
    
    results = {
        'Python Version': check_python_version(),
        'Dependencies': check_dependencies(),
        'Project Structure': check_project_structure(),
        'Module Imports': check_module_imports(),
    }
    
    return print_summary(results)

if __name__ == '__main__':
    sys.exit(main())
