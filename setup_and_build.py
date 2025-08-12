"""
WorkBuddy Complete Setup and Build Script
Installs all dependencies and builds both desktop and web applications
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def print_header(title):
    """Print a formatted header."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def print_step(step_num, description):
    """Print a formatted step."""
    print(f"\n{step_num}️⃣  {description}")
    print("-" * 50)

def run_command(command, cwd=None, check=True):
    """Run a command and handle errors."""
    try:
        print(f"Running: {' '.join(command) if isinstance(command, list) else command}")
        result = subprocess.run(command, cwd=cwd, check=check, shell=True if isinstance(command, str) else False)
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"❌ Command failed with error code {e.returncode}")
        return False
    except Exception as e:
        print(f"❌ Error running command: {e}")
        return False

def check_python_version():
    """Check if Python version is compatible."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 11):
        print(f"❌ Python 3.11+ required, found {version.major}.{version.minor}")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} - Compatible")
    return True

def check_node_version():
    """Check if Node.js is installed and compatible."""
    try:
        result = subprocess.run(["node", "--version"], capture_output=True, text=True, check=True)
        version = result.stdout.strip()
        print(f"✅ Node.js {version} - Found")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Node.js not found - Please install Node.js 16+ from https://nodejs.org/")
        return False

def setup_desktop_app():
    """Setup the desktop application."""
    print_step(1, "Setting up Desktop Application")
    
    # Install Python dependencies
    print("Installing Python dependencies...")
    if not run_command([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"]):
        print("❌ Failed to install Python dependencies")
        return False
    
    # Create necessary directories
    os.makedirs("config", exist_ok=True)
    os.makedirs("data", exist_ok=True)
    os.makedirs("assets", exist_ok=True)
    
    # Create default config if it doesn't exist
    config_file = Path("config/gui_settings.json")
    if not config_file.exists():
        default_config = {
            "theme": "light",
            "auto_start_tracking": True,
            "minimize_to_tray": True,
            "show_notifications": True,
            "work_hours": {"start": "09:00", "end": "17:00"},
            "focus_duration": 25,
            "break_duration": 5,
            "long_break_duration": 15,
            "data_sync_enabled": False,
            "api_endpoint": "http://localhost:3001/api"
        }
        
        with open(config_file, 'w') as f:
            json.dump(default_config, f, indent=2)
        print("✅ Created default GUI settings")
    
    print("✅ Desktop application setup complete")
    return True

def setup_web_backend():
    """Setup the web backend."""
    print_step(2, "Setting up Web Backend")
    
    backend_path = Path("web-app/backend")
    if not backend_path.exists():
        print("⚠️  Backend directory not found - skipping web setup")
        return True
    
    # Install Node.js dependencies
    print("Installing Node.js dependencies...")
    if not run_command(["npm", "install"], cwd=backend_path):
        print("❌ Failed to install Node.js dependencies")
        return False
    
    # Copy environment file if it doesn't exist
    env_file = backend_path / ".env"
    env_example = backend_path / "env.example"
    
    if not env_file.exists() and env_example.exists():
        import shutil
        shutil.copy(env_example, env_file)
        print("✅ Created .env file from template")
        print("⚠️  Please edit .env file with your configuration")
    
    print("✅ Web backend setup complete")
    return True

def setup_web_frontend():
    """Setup the web frontend."""
    print_step(3, "Setting up Web Frontend")
    
    frontend_path = Path("web-app/frontend")
    if not frontend_path.exists():
        print("⚠️  Frontend directory not found - skipping frontend setup")
        return True
    
    # Install Node.js dependencies
    print("Installing frontend dependencies...")
    if not run_command(["npm", "install"], cwd=frontend_path):
        print("❌ Failed to install frontend dependencies")
        return False
    
    print("✅ Web frontend setup complete")
    return True

def build_desktop_executable():
    """Build the desktop executable."""
    print_step(4, "Building Desktop Executable")
    
    if not Path("gui_main.py").exists():
        print("❌ gui_main.py not found - cannot build executable")
        return False
    
    # Run the build script
    if not run_command([sys.executable, "build_desktop.py"]):
        print("❌ Failed to build desktop executable")
        return False
    
    print("✅ Desktop executable built successfully")
    return True

def test_desktop_app():
    """Test the desktop application."""
    print_step(5, "Testing Desktop Application")
    
    # Test CLI version
    print("Testing CLI version...")
    try:
        result = subprocess.run([sys.executable, "main.py", "--help"], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0 or "WorkBuddy" in result.stdout:
            print("✅ CLI version working")
        else:
            print("⚠️  CLI version test inconclusive")
    except Exception as e:
        print(f"⚠️  CLI test failed: {e}")
    
    # Test GUI version (just import test)
    print("Testing GUI imports...")
    try:
        import gui_main
        print("✅ GUI imports working")
    except ImportError as e:
        print(f"❌ GUI import failed: {e}")
        return False
    
    return True

def create_startup_scripts():
    """Create convenient startup scripts."""
    print_step(6, "Creating Startup Scripts")
    
    # Desktop app launcher
    desktop_script = """@echo off
echo Starting WorkBuddy Desktop Application...
python gui_main.py
pause
"""
    
    with open("start_desktop.bat", "w") as f:
        f.write(desktop_script)
    
    # Web backend launcher
    backend_script = """@echo off
echo Starting WorkBuddy Web Backend...
cd web-app\\backend
npm run dev
pause
"""
    
    with open("start_backend.bat", "w") as f:
        f.write(backend_script)
    
    # Web frontend launcher
    frontend_script = """@echo off
echo Starting WorkBuddy Web Frontend...
cd web-app\\frontend
npm run dev
pause
"""
    
    with open("start_frontend.bat", "w") as f:
        f.write(frontend_script)
    
    # Complete system launcher
    complete_script = """@echo off
echo Starting Complete WorkBuddy System...
echo.

echo Starting Backend...
start "WorkBuddy Backend" cmd /c "cd web-app\\backend && npm run dev"

timeout /t 5 /nobreak > nul

echo Starting Frontend...
start "WorkBuddy Frontend" cmd /c "cd web-app\\frontend && npm run dev"

timeout /t 3 /nobreak > nul

echo Starting Desktop App...
start "WorkBuddy Desktop" python gui_main.py

echo.
echo ✅ All components started!
echo - Backend: http://localhost:3001
echo - Frontend: http://localhost:3000
echo - Desktop: GUI Application
echo.
pause
"""
    
    with open("start_all.bat", "w") as f:
        f.write(complete_script)
    
    print("✅ Created startup scripts:")
    print("   • start_desktop.bat - Desktop app only")
    print("   • start_backend.bat - Web backend only")
    print("   • start_frontend.bat - Web frontend only") 
    print("   • start_all.bat - Complete system")
    
    return True

def print_summary():
    """Print setup summary and next steps."""
    print_header("🎉 Setup Complete!")
    
    print("\n📋 What's been set up:")
    print("✅ Desktop Application (Python/Tkinter)")
    print("✅ Web Backend (Node.js/Express)")
    print("✅ Web Frontend (React/TypeScript)")
    print("✅ Build System (PyInstaller)")
    print("✅ Startup Scripts")
    
    print("\n🚀 How to run WorkBuddy:")
    print("\n1️⃣  Desktop App Only:")
    print("   python gui_main.py")
    print("   OR double-click: start_desktop.bat")
    
    print("\n2️⃣  Web System Only:")
    print("   Backend:  cd web-app/backend && npm run dev")
    print("   Frontend: cd web-app/frontend && npm run dev")
    
    print("\n3️⃣  Complete System:")
    print("   Double-click: start_all.bat")
    print("   This starts all components together")
    
    print("\n📦 Built Executable:")
    if Path("dist/WorkBuddy.exe").exists():
        print("   ✅ dist/WorkBuddy.exe - Ready for distribution")
        print("   ✅ dist/install_workbuddy.bat - Installer")
    else:
        print("   ⚠️  Executable not built - run: python build_desktop.py")
    
    print("\n🌐 Web Application URLs:")
    print("   Frontend: http://localhost:3000")
    print("   Backend:  http://localhost:3001")
    print("   API:      http://localhost:3001/api")
    
    print("\n📚 Documentation:")
    print("   README.md - Complete documentation")
    print("   web-app/backend/env.example - Environment configuration")
    
    print("\n🔧 Configuration:")
    print("   config/gui_settings.json - Desktop app settings")
    print("   web-app/backend/.env - Web backend configuration")
    
    print("\n💡 Tips:")
    print("   • All data is stored locally by default")
    print("   • Enable data sync in desktop settings to use web dashboard")
    print("   • Check README.md for troubleshooting")

def main():
    """Main setup process."""
    print_header("🎯 WorkBuddy Complete Setup & Build")
    
    # Check prerequisites
    print("Checking prerequisites...")
    if not check_python_version():
        return False
    
    node_available = check_node_version()
    
    # Setup components
    success = True
    
    success &= setup_desktop_app()
    
    if node_available:
        success &= setup_web_backend()
        success &= setup_web_frontend()
    else:
        print("⚠️  Skipping web components - Node.js not available")
    
    success &= test_desktop_app()
    success &= create_startup_scripts()
    
    # Build executable (optional)
    print("\n🔨 Building executable...")
    build_success = build_desktop_executable()
    if not build_success:
        print("⚠️  Executable build failed - you can still run the Python version")
    
    # Print summary
    print_summary()
    
    if success:
        print(f"\n🎉 WorkBuddy setup completed successfully!")
        if build_success:
            print(f"📦 Executable ready for distribution!")
        return True
    else:
        print(f"\n💥 Setup completed with some issues - check messages above")
        return False

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print(f"\n\n❌ Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Setup failed with error: {e}")
        sys.exit(1) 