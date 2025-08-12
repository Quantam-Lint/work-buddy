"""
Test script to verify WorkBuddy GUI fixes
"""

import sys
import os

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all modules can be imported without errors."""
    print("Testing imports...")
    
    try:
        from gui.focus_panel import FocusPanel
        print("✅ FocusPanel import successful")
    except Exception as e:
        print(f"❌ FocusPanel import failed: {e}")
        return False
    
    try:
        from gui.wellness_panel import WellnessPanel
        print("✅ WellnessPanel import successful")
    except Exception as e:
        print(f"❌ WellnessPanel import failed: {e}")
        return False
    
    try:
        from tracker.modal_notifier import ModalNotificationManager
        print("✅ ModalNotificationManager import successful")
    except Exception as e:
        print(f"❌ ModalNotificationManager import failed: {e}")
        return False
    
    try:
        from tracker.activity_tracker import WindowsActivityTracker
        print("✅ WindowsActivityTracker import successful")
    except Exception as e:
        print(f"❌ WindowsActivityTracker import failed: {e}")
        return False
    
    return True

def test_focus_panel_attributes():
    """Test that FocusPanel has required attributes."""
    print("\nTesting FocusPanel attributes...")
    
    try:
        import tkinter as tk
        from gui.focus_panel import FocusPanel
        
        # Create a mock app object
        class MockApp:
            def __init__(self):
                self.focus_manager = None
        
        root = tk.Tk()
        root.withdraw()  # Hide the window
        
        mock_app = MockApp()
        panel = FocusPanel(root, mock_app)
        
        # Check if focus_duration_var exists
        if hasattr(panel, 'focus_duration_var'):
            print("✅ focus_duration_var attribute exists")
            print(f"   Default value: {panel.focus_duration_var.get()}")
        else:
            print("❌ focus_duration_var attribute missing")
            return False
        
        root.destroy()
        return True
        
    except Exception as e:
        print(f"❌ FocusPanel attribute test failed: {e}")
        return False

def test_notification_safety():
    """Test that notifications don't crash with Windows API errors."""
    print("\nTesting notification safety...")
    
    try:
        from db.database import DatabaseManager
        from tracker.modal_notifier import ModalNotificationManager
        
        # Create temporary database with proper path
        import tempfile
        temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        temp_db.close()
        
        db = DatabaseManager(temp_db.name)
        notifier = ModalNotificationManager(db)
        
        # Clean up
        import os
        os.unlink(temp_db.name)
        
        # Test console notification (should not crash)
        notifier.show_console_notification("Test", "This is a test notification")
        print("✅ Console notification works")
        
        # Test toast notification fallback (should not crash)
        notifier.show_toast_notification("Test", "This is a test toast")
        print("✅ Toast notification fallback works")
        
        return True
        
    except Exception as e:
        print(f"❌ Notification safety test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 WorkBuddy GUI Fixes Test Suite")
    print("=" * 40)
    
    tests = [
        test_imports,
        test_focus_panel_attributes,
        test_notification_safety
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 40)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! GUI fixes are working correctly.")
        return True
    else:
        print("💥 Some tests failed. Please check the issues above.")
        return False

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n❌ Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Test suite failed with error: {e}")
        sys.exit(1) 