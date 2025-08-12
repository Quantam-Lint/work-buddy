"""
System panel for WorkBuddy GUI.
Provides system testing and diagnostic tools.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import platform
import sys
import os
import sqlite3
from datetime import datetime


class SystemPanel:
    def __init__(self, parent, app):
        """Initialize the system panel."""
        self.parent = parent
        self.app = app
        
        # Create main frame
        self.main_frame = ttk.Frame(parent, padding=20)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create panel content
        self.create_header()
        self.create_testing_section()
        self.create_system_info()
        self.create_database_section()
        
    def create_header(self):
        """Create the panel header."""
        header_frame = ttk.Frame(self.main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = ttk.Label(header_frame, text="🔧 System & Testing", style='Heading.TLabel')
        title_label.pack(side=tk.LEFT)
    
    def create_testing_section(self):
        """Create testing section."""
        testing_frame = ttk.LabelFrame(self.main_frame, text="Component Testing", padding=15)
        testing_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Configure grid
        testing_frame.columnconfigure((0, 1, 2), weight=1)
        
        # Test buttons
        test_notifications_btn = ttk.Button(testing_frame, text="🔔 Test Notifications", 
                                           command=self.test_notifications, style='Secondary.TButton')
        test_notifications_btn.grid(row=0, column=0, padx=5, sticky="ew")
        
        test_modal_btn = ttk.Button(testing_frame, text="🖥️ Test Modal Notifications", 
                                   command=self.test_modal_notifications, style='Secondary.TButton')
        test_modal_btn.grid(row=0, column=1, padx=5, sticky="ew")
        
        test_wellness_btn = ttk.Button(testing_frame, text="🌟 Test Wellness Reminders", 
                                      command=self.test_wellness_notifications, style='Secondary.TButton')
        test_wellness_btn.grid(row=0, column=2, padx=5, sticky="ew")
        
        # Additional test buttons
        test_sounds_btn = ttk.Button(testing_frame, text="🎧 Test Sound System", 
                                    command=self.test_sound_system, style='Secondary.TButton')
        test_sounds_btn.grid(row=1, column=0, padx=5, pady=(10, 0), sticky="ew")
        
        test_database_btn = ttk.Button(testing_frame, text="🗄️ Test Database", 
                                      command=self.test_database, style='Secondary.TButton')
        test_database_btn.grid(row=1, column=1, padx=5, pady=(10, 0), sticky="ew")
        
        test_all_btn = ttk.Button(testing_frame, text="🧪 Run All Tests", 
                                 command=self.run_all_tests, style='Primary.TButton')
        test_all_btn.grid(row=1, column=2, padx=5, pady=(10, 0), sticky="ew")
    
    def create_system_info(self):
        """Create system information section."""
        info_frame = ttk.LabelFrame(self.main_frame, text="System Information", padding=15)
        info_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Configure grid
        info_frame.columnconfigure((0, 1), weight=1)
        
        # Left column - System info
        system_frame = ttk.Frame(info_frame)
        system_frame.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        
        ttk.Label(system_frame, text="System Details", style='Subheading.TLabel').pack()
        
        # System information
        system_info = [
            f"OS: {platform.system()} {platform.release()}",
            f"Python: {sys.version.split()[0]}",
            f"Architecture: {platform.machine()}",
            f"WorkBuddy Version: 1.0.0"
        ]
        
        for info in system_info:
            ttk.Label(system_frame, text=info, style='Body.TLabel').pack(anchor=tk.W)
        
        # Right column - Component status
        status_frame = ttk.Frame(info_frame)
        status_frame.grid(row=0, column=1, sticky="ew", padx=(10, 0))
        
        ttk.Label(status_frame, text="Component Status", style='Subheading.TLabel').pack()
        
        # Component status labels
        self.tracker_status_label = ttk.Label(status_frame, text="Activity Tracker: Checking...", 
                                             style='Body.TLabel')
        self.tracker_status_label.pack(anchor=tk.W)
        
        self.focus_status_label = ttk.Label(status_frame, text="Focus Manager: Checking...", 
                                           style='Body.TLabel')
        self.focus_status_label.pack(anchor=tk.W)
        
        self.wellness_status_label = ttk.Label(status_frame, text="Wellness Components: Checking...", 
                                              style='Body.TLabel')
        self.wellness_status_label.pack(anchor=tk.W)
        
        self.sound_status_label = ttk.Label(status_frame, text="Sound System: Checking...", 
                                           style='Body.TLabel')
        self.sound_status_label.pack(anchor=tk.W)
        
        # Update component status
        self.update_component_status()
    
    def create_database_section(self):
        """Create database management section."""
        db_frame = ttk.LabelFrame(self.main_frame, text="Database Management", padding=15)
        db_frame.pack(fill=tk.BOTH, expand=True)
        
        # Database info
        self.db_info_text = tk.Text(db_frame, height=8, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(db_frame, orient=tk.VERTICAL, command=self.db_info_text.yview)
        self.db_info_text.configure(yscrollcommand=scrollbar.set)
        
        self.db_info_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Database action buttons
        db_buttons_frame = ttk.Frame(db_frame)
        db_buttons_frame.pack(fill=tk.X, pady=(10, 0))
        
        refresh_db_btn = ttk.Button(db_buttons_frame, text="🔄 Refresh DB Info", 
                                   command=self.refresh_database_info, style='Secondary.TButton')
        refresh_db_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        cleanup_db_btn = ttk.Button(db_buttons_frame, text="🧹 Cleanup Old Data", 
                                   command=self.cleanup_database, style='Secondary.TButton')
        cleanup_db_btn.pack(side=tk.LEFT)
        
        # Initialize database info
        self.refresh_database_info()
    
    def test_notifications(self):
        """Test basic notifications."""
        if self.app.notifier:
            try:
                self.app.notifier.test_notifications()
                messagebox.showinfo("Test Result", "Basic notifications test completed! Check your system notifications.")
            except Exception as e:
                messagebox.showerror("Test Failed", f"Notification test failed: {e}")
        else:
            messagebox.showerror("Test Failed", "Notifier not initialized")
    
    def test_modal_notifications(self):
        """Test modal notifications."""
        if self.app.modal_notifier:
            try:
                def test_callback(action, notification_type):
                    messagebox.showinfo("Modal Test", f"Modal action: {action} for {notification_type}")
                
                # Test break reminder modal
                result = self.app.modal_notifier.show_break_reminder(test_callback)
                messagebox.showinfo("Test Result", f"Modal notification test result: {result}")
            except Exception as e:
                messagebox.showerror("Test Failed", f"Modal notification test failed: {e}")
        else:
            messagebox.showerror("Test Failed", "Modal notifier not initialized")
    
    def test_wellness_notifications(self):
        """Test wellness notifications."""
        if self.app.wellness_notifier:
            try:
                self.app.wellness_notifier.test_wellness_notifications()
                messagebox.showinfo("Test Result", "Wellness notifications test completed!")
            except Exception as e:
                messagebox.showerror("Test Failed", f"Wellness notification test failed: {e}")
        else:
            messagebox.showerror("Test Failed", "Wellness notifier not initialized")
    
    def test_sound_system(self):
        """Test sound system."""
        if self.app.soundscape_manager:
            try:
                # Test playing a short sound
                success = self.app.soundscape_manager.play_soundscape('white_noise')
                if success:
                    messagebox.showinfo("Test Result", "Sound system test successful! White noise should be playing.")
                else:
                    messagebox.showwarning("Test Result", "Sound system test failed - could not play sound")
            except Exception as e:
                messagebox.showerror("Test Failed", f"Sound system test failed: {e}")
        else:
            messagebox.showerror("Test Failed", "Soundscape manager not initialized")
    
    def test_database(self):
        """Test database operations."""
        if self.app.db_manager:
            try:
                # Test database connection and basic operations
                test_id = self.app.db_manager.log_app_usage("Test App", datetime.now().isoformat())
                self.app.db_manager.update_app_usage(test_id, datetime.now().isoformat(), 60)
                
                # Test retrieval
                today = datetime.now().strftime('%Y-%m-%d')
                usage_data = self.app.db_manager.get_daily_usage(today)
                
                messagebox.showinfo("Test Result", f"Database test successful! Test record created and retrieved. Found {len(usage_data)} usage records for today.")
            except Exception as e:
                messagebox.showerror("Test Failed", f"Database test failed: {e}")
        else:
            messagebox.showerror("Test Failed", "Database manager not initialized")
    
    def run_all_tests(self):
        """Run all system tests."""
        test_results = []
        
        # Test notifications
        try:
            if self.app.notifier:
                self.app.notifier.test_notifications()
                test_results.append("✅ Basic notifications: PASS")
            else:
                test_results.append("❌ Basic notifications: FAIL (not initialized)")
        except Exception as e:
            test_results.append(f"❌ Basic notifications: FAIL ({e})")
        
        # Test database
        try:
            if self.app.db_manager:
                test_id = self.app.db_manager.log_app_usage("Test App", datetime.now().isoformat())
                test_results.append("✅ Database operations: PASS")
            else:
                test_results.append("❌ Database operations: FAIL (not initialized)")
        except Exception as e:
            test_results.append(f"❌ Database operations: FAIL ({e})")
        
        # Test sound system
        try:
            if self.app.soundscape_manager:
                test_results.append("✅ Sound system: PASS (manager available)")
            else:
                test_results.append("❌ Sound system: FAIL (not initialized)")
        except Exception as e:
            test_results.append(f"❌ Sound system: FAIL ({e})")
        
        # Show results
        results_text = "\n".join(test_results)
        messagebox.showinfo("Test Results", f"System Test Results:\n\n{results_text}")
    
    def update_component_status(self):
        """Update component status display."""
        # Activity tracker status
        if self.app.activity_tracker:
            try:
                status = self.app.activity_tracker.get_current_status()
                if status.get('is_tracker_disabled', False):
                    self.tracker_status_label.config(text="Activity Tracker: ⚠️ Disabled (API errors)")
                elif status['is_running']:
                    self.tracker_status_label.config(text="Activity Tracker: ✅ Running")
                else:
                    self.tracker_status_label.config(text="Activity Tracker: 🟡 Stopped")
            except:
                self.tracker_status_label.config(text="Activity Tracker: ❌ Error")
        else:
            self.tracker_status_label.config(text="Activity Tracker: ❌ Not Available")
        
        # Focus manager status
        if self.app.focus_manager:
            try:
                focus_status = self.app.focus_manager.get_status()
                if focus_status['state'] != 'stopped':
                    self.focus_status_label.config(text=f"Focus Manager: ✅ Active ({focus_status['state']})")
                else:
                    self.focus_status_label.config(text="Focus Manager: 🟡 Ready")
            except:
                self.focus_status_label.config(text="Focus Manager: ❌ Error")
        else:
            self.focus_status_label.config(text="Focus Manager: ❌ Not Available")
        
        # Wellness components status
        wellness_components = 0
        if self.app.energy_tracker:
            wellness_components += 1
        if self.app.meditation_manager:
            wellness_components += 1
        if self.app.wellness_notifier:
            wellness_components += 1
        
        if wellness_components == 3:
            self.wellness_status_label.config(text="Wellness Components: ✅ All Available")
        elif wellness_components > 0:
            self.wellness_status_label.config(text=f"Wellness Components: 🟡 {wellness_components}/3 Available")
        else:
            self.wellness_status_label.config(text="Wellness Components: ❌ None Available")
        
        # Sound system status
        if self.app.soundscape_manager:
            self.sound_status_label.config(text="Sound System: ✅ Available")
        else:
            self.sound_status_label.config(text="Sound System: ❌ Not Available")
    
    def refresh_database_info(self):
        """Refresh database information display."""
        self.db_info_text.delete(1.0, tk.END)
        
        if not self.app.db_manager:
            self.db_info_text.insert(tk.END, "Database manager not available")
            return
        
        try:
            db_path = self.app.db_manager.db_path
            info_text = f"Database Information:\n"
            info_text += f"Path: {db_path}\n\n"
            
            if os.path.exists(db_path):
                size = os.path.getsize(db_path)
                info_text += f"Size: {size:,} bytes ({size/1024:.1f} KB)\n\n"
                
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.cursor()
                    
                    # Get table info
                    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                    tables = cursor.fetchall()
                    
                    info_text += "Tables and Record Counts:\n"
                    for table in tables:
                        table_name = table[0]
                        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                        count = cursor.fetchone()[0]
                        info_text += f"  {table_name}: {count:,} records\n"
                    
                    # Recent activity
                    info_text += f"\nRecent Activity:\n"
                    try:
                        cursor.execute("SELECT app_name, start_time FROM app_usage ORDER BY id DESC LIMIT 5")
                        recent = cursor.fetchall()
                        for app_name, start_time in recent:
                            info_text += f"  {app_name} - {start_time}\n"
                    except:
                        info_text += "  No recent activity data\n"
            else:
                info_text += "Database file not found\n"
            
            self.db_info_text.insert(tk.END, info_text)
            
        except Exception as e:
            self.db_info_text.insert(tk.END, f"Error getting database info: {e}")
    
    def cleanup_database(self):
        """Clean up old database records."""
        if not self.app.db_manager:
            messagebox.showerror("Error", "Database manager not available")
            return
        
        try:
            # Ask for confirmation
            result = messagebox.askyesno("Confirm Cleanup", 
                                       "This will delete data older than 30 days. Continue?")
            if result:
                self.app.db_manager.cleanup_old_data(30)
                messagebox.showinfo("Success", "Database cleanup completed successfully!")
                self.refresh_database_info()
        except Exception as e:
            messagebox.showerror("Error", f"Database cleanup failed: {e}") 