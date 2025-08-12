"""
WorkBuddy Desktop App Build Script
Packages the GUI application into a Windows executable using PyInstaller
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def check_requirements():
    """Check if all required dependencies are installed."""
    try:
        import PyInstaller
        print("✅ PyInstaller found")
    except ImportError:
        print("❌ PyInstaller not found. Installing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
        print("✅ PyInstaller installed")

def clean_build_dirs():
    """Clean previous build directories."""
    dirs_to_clean = ["build", "dist", "__pycache__"]
    
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"🧹 Cleaned {dir_name}/")
    
    # Clean .spec files
    for spec_file in Path(".").glob("*.spec"):
        spec_file.unlink()
        print(f"🧹 Cleaned {spec_file}")

def create_build_spec(has_icon=True):
    """Create PyInstaller spec file with custom configuration."""
    icon_line = "icon='assets/workbuddy_icon.ico'," if has_icon else "icon=None,"
    
    spec_content = f'''
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['gui_main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('assets', 'assets'),
        ('config', 'config'),
        ('gui', 'gui'),
        ('tracker', 'tracker'),
        ('db', 'db'),
        ('utils', 'utils'),
    ],
    hiddenimports=[
        'tkinter',
        'tkinter.ttk',
        'tkinter.messagebox',
        'tkinter.filedialog',
        'pygame',
        'numpy',
        'sqlite3',
        'threading',
        'requests',
        'psutil',
        'win10toast',
        'pywin32',
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='WorkBuddy',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    {icon_line}
    version_file='version_info.txt'
)
'''
    
    with open("workbuddy.spec", "w") as f:
        f.write(spec_content)
    
    print("✅ Created workbuddy.spec")

def create_version_info():
    """Create version info file for Windows executable."""
    version_info = '''
# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1, 0, 0, 0),
    prodvers=(1, 0, 0, 0),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo(
      [
      StringTable(
        u'040904B0',
        [StringStruct(u'CompanyName', u'WorkBuddy Team'),
        StringStruct(u'FileDescription', u'WorkBuddy - Wellness & Productivity Tracker'),
        StringStruct(u'FileVersion', u'1.0.0'),
        StringStruct(u'InternalName', u'WorkBuddy'),
        StringStruct(u'LegalCopyright', u'Copyright © 2023 WorkBuddy Team'),
        StringStruct(u'OriginalFilename', u'WorkBuddy.exe'),
        StringStruct(u'ProductName', u'WorkBuddy'),
        StringStruct(u'ProductVersion', u'1.0.0')])
      ]), 
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
'''
    
    with open("version_info.txt", "w") as f:
        f.write(version_info)
    
    print("✅ Created version_info.txt")

def create_icon():
    """Create a proper Windows icon file if it doesn't exist."""
    icon_path = Path("assets/workbuddy_icon.ico")
    
    if not icon_path.exists():
        # Create assets directory if it doesn't exist
        icon_path.parent.mkdir(exist_ok=True)
        
        try:
            # Try to create a simple ICO file using Pillow if available
            try:
                from PIL import Image, ImageDraw
                
                # Create a simple 32x32 icon
                img = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
                draw = ImageDraw.Draw(img)
                
                # Draw a simple WorkBuddy icon - a circle with "WB"
                draw.ellipse([2, 2, 30, 30], fill=(37, 99, 235, 255), outline=(29, 78, 216, 255), width=2)
                draw.text((8, 10), "WB", fill=(255, 255, 255, 255))
                
                # Save as ICO
                img.save(str(icon_path), format='ICO', sizes=[(32, 32)])
                print("✅ Created WorkBuddy icon file")
                
            except ImportError:
                # Pillow not available, skip icon creation
                print("⚠️  Pillow not available - building without custom icon")
                return False
                
        except Exception as e:
            print(f"⚠️  Could not create icon: {e} - building without custom icon")
            return False
    else:
        print("✅ Icon file found")
    
    return True

def build_executable():
    """Build the executable using PyInstaller."""
    print("🔨 Building WorkBuddy executable...")
    
    try:
        # Run PyInstaller with the spec file
        result = subprocess.run([
            sys.executable, "-m", "PyInstaller",
            "--clean",
            "--noconfirm",
            "workbuddy.spec"
        ], check=True, capture_output=True, text=True)
        
        print("✅ Build completed successfully!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed with error code {e.returncode}")
        print(f"Error output: {e.stderr}")
        return False

def create_installer():
    """Create a simple installer script."""
    installer_script = '''
@echo off
echo ===============================================
echo WorkBuddy Desktop App Installer
echo ===============================================
echo.

echo Copying WorkBuddy to Program Files...
if not exist "%ProgramFiles%\\WorkBuddy" mkdir "%ProgramFiles%\\WorkBuddy"
copy "WorkBuddy.exe" "%ProgramFiles%\\WorkBuddy\\" >nul

echo Creating desktop shortcut...
powershell "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\\Desktop\\WorkBuddy.lnk'); $Shortcut.TargetPath = '%ProgramFiles%\\WorkBuddy\\WorkBuddy.exe'; $Shortcut.Save()"

echo Creating start menu shortcut...
if not exist "%ProgramData%\\Microsoft\\Windows\\Start Menu\\Programs\\WorkBuddy" mkdir "%ProgramData%\\Microsoft\\Windows\\Start Menu\\Programs\\WorkBuddy"
powershell "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%ProgramData%\\Microsoft\\Windows\\Start Menu\\Programs\\WorkBuddy\\WorkBuddy.lnk'); $Shortcut.TargetPath = '%ProgramFiles%\\WorkBuddy\\WorkBuddy.exe'; $Shortcut.Save()"

echo.
echo ✅ WorkBuddy installed successfully!
echo You can now run WorkBuddy from:
echo - Desktop shortcut
echo - Start menu
echo - %ProgramFiles%\\WorkBuddy\\WorkBuddy.exe
echo.
pause
'''
    
    with open("dist/install_workbuddy.bat", "w") as f:
        f.write(installer_script)
    
    print("✅ Created installer script: dist/install_workbuddy.bat")

def create_uninstaller():
    """Create uninstaller script."""
    uninstaller_script = '''
@echo off
echo ===============================================
echo WorkBuddy Desktop App Uninstaller
echo ===============================================
echo.

echo Removing WorkBuddy files...
if exist "%ProgramFiles%\\WorkBuddy" rmdir /s /q "%ProgramFiles%\\WorkBuddy"

echo Removing desktop shortcut...
if exist "%USERPROFILE%\\Desktop\\WorkBuddy.lnk" del "%USERPROFILE%\\Desktop\\WorkBuddy.lnk"

echo Removing start menu shortcut...
if exist "%ProgramData%\\Microsoft\\Windows\\Start Menu\\Programs\\WorkBuddy" rmdir /s /q "%ProgramData%\\Microsoft\\Windows\\Start Menu\\Programs\\WorkBuddy"

echo.
echo ✅ WorkBuddy uninstalled successfully!
echo.
pause
'''
    
    with open("dist/uninstall_workbuddy.bat", "w") as f:
        f.write(uninstaller_script)
    
    print("✅ Created uninstaller script: dist/uninstall_workbuddy.bat")

def create_readme():
    """Create README for the distribution."""
    readme_content = '''
# WorkBuddy Desktop Application

## Installation

### Option 1: Simple Installation (Recommended)
1. Double-click `install_workbuddy.bat`
2. Follow the prompts
3. WorkBuddy will be installed to Program Files and shortcuts will be created

### Option 2: Portable Installation
1. Copy `WorkBuddy.exe` to any folder
2. Double-click to run
3. The app will create its data folder in the same directory

## Running WorkBuddy

After installation, you can run WorkBuddy from:
- Desktop shortcut
- Start menu
- Program Files\\WorkBuddy\\WorkBuddy.exe

## Features

- 🎯 Pomodoro focus sessions with customizable durations
- 📊 Automatic application usage tracking
- 🧘 5 guided meditation types with progress tracking
- 🔋 Energy level tracking with insights
- 🎧 8 ambient soundscapes
- ⚠️ Modal blocking break reminders
- 📈 Comprehensive analytics
- 🔒 Privacy-first design (all data stays local)

## System Requirements

- Windows 10 or later
- 100 MB free disk space
- Audio device for soundscapes and meditation

## Uninstallation

To remove WorkBuddy:
1. Double-click `uninstall_workbuddy.bat`
2. Follow the prompts

## Support

For support and updates, visit: https://github.com/your-repo/workbuddy

## Privacy

WorkBuddy stores all data locally on your computer. No data is transmitted to external servers unless you explicitly enable data sync in the settings.
'''
    
    with open("dist/README.txt", "w") as f:
        f.write(readme_content)
    
    print("✅ Created README.txt")

def main():
    """Main build process."""
    print("🏗️  WorkBuddy Desktop App Build Process")
    print("=" * 50)
    
    # Step 1: Check requirements
    print("\n1️⃣  Checking requirements...")
    check_requirements()
    
    # Step 2: Clean previous builds
    print("\n2️⃣  Cleaning previous builds...")
    clean_build_dirs()
    
    # Step 3: Create build configuration
    print("\n3️⃣  Creating build configuration...")
    has_icon = create_icon()
    create_build_spec(has_icon)
    create_version_info()
    
    # Step 4: Build executable
    print("\n4️⃣  Building executable...")
    if not build_executable():
        print("❌ Build failed. Exiting.")
        return False
    
    # Step 5: Create distribution files
    print("\n5️⃣  Creating distribution files...")
    if os.path.exists("dist/WorkBuddy.exe"):
        create_installer()
        create_uninstaller()
        create_readme()
        
        # Get file size
        exe_size = os.path.getsize("dist/WorkBuddy.exe")
        size_mb = exe_size / (1024 * 1024)
        
        print(f"\n✅ Build completed successfully!")
        print(f"📦 Executable: dist/WorkBuddy.exe ({size_mb:.1f} MB)")
        print(f"📁 Distribution folder: dist/")
        print(f"🚀 Ready for distribution!")
        
        # List all files in dist
        print(f"\n📂 Distribution contents:")
        for file in os.listdir("dist"):
            file_path = os.path.join("dist", file)
            if os.path.isfile(file_path):
                file_size = os.path.getsize(file_path)
                size_str = f"({file_size / (1024 * 1024):.1f} MB)" if file_size > 1024 * 1024 else f"({file_size / 1024:.1f} KB)"
                print(f"   • {file} {size_str}")
        
        return True
    else:
        print("❌ Executable not found after build")
        return False

if __name__ == "__main__":
    success = main()
    
    if success:
        print(f"\n🎉 WorkBuddy is ready for distribution!")
        print(f"Share the 'dist' folder with users for installation.")
    else:
        print(f"\n💥 Build process failed.")
        sys.exit(1) 