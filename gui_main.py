"""
WorkBuddy Desktop GUI - Modern Windows Desktop Application
Main GUI application that provides a comprehensive wellness and productivity dashboard.
"""

import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
from typing import Optional, Dict, Any
import webbrowser

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from db.database import DatabaseManager
from tracker.activity_tracker import WindowsActivityTracker
from tracker.notifier import WorkBuddyNotifier
from tracker.wellness_notifier import WellnessNotifier
from tracker.modal_notifier import ModalNotificationManager
from tracker.scheduler import ReminderScheduler
from tracker.focus_session import FocusSessionManager
from tracker.energy_tracker import EnergyTracker
from tracker.soundscape_manager import FocusSoundscapeManager
from tracker.meditation_manager import MeditationManager
from utils.time_utils import format_duration, format_time_for_display

# GUI Components
from gui.dashboard import DashboardFrame
from gui.focus_panel import FocusPanel
from gui.tracking_panel import TrackingPanel
from gui.wellness_panel import WellnessPanel
from gui.soundscape_panel import SoundscapePanel
from gui.system_panel import SystemPanel
from gui.settings_panel import SettingsPanel


class WorkBuddyGUI:
    def __init__(self):
        """Initialize WorkBuddy GUI application."""
        self.root = tk.Tk()
        self.setup_main_window()
        
        # Core components
        self.db_manager = None
        self.activity_tracker = None
        self.notifier = None
        self.wellness_notifier = None
        self.modal_notifier = None
        self.scheduler = None
        self.focus_manager = None
        self.energy_tracker = None
        self.soundscape_manager = None
        self.meditation_manager = None
        
        # GUI components
        self.dashboard = None
        self.current_panel = None
        
        # Application state
        self.is_running = False
        self.start_time = None
        self.settings = self.load_settings()
        
        # Initialize components
        self.initialize_components()
        self.create_gui()
        self.setup_system_tray()
        
    def setup_main_window(self):
        """Setup the main application window."""
        self.root.title("WorkBuddy - Wellness & Productivity Dashboard")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        
        # Center window on screen
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - 1200) // 2
        y = (self.root.winfo_screenheight() - 800) // 2
        self.root.geometry(f"1200x800+{x}+{y}")
        
        # Configure style
        self.setup_styles()
        
        # Set window icon (if available)
        try:
            self.root.iconbitmap("assets/workbuddy_icon.ico")
        except:
            pass  # Icon file not found, continue without it
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def setup_styles(self):
        """Setup modern styling for the application."""
        style = ttk.Style()
        
        # Configure modern theme
        style.theme_use('clam')
        
        # Define color scheme
        colors = {
            'primary': '#2563eb',      # Blue
            'primary_dark': '#1d4ed8', # Darker blue
            'secondary': '#64748b',    # Slate gray
            'success': '#16a34a',      # Green
            'warning': '#d97706',      # Orange
            'danger': '#dc2626',       # Red
            'light': '#f8fafc',        # Light gray
            'dark': '#1e293b',         # Dark gray
            'background': '#ffffff',   # White
            'surface': '#f1f5f9'       # Light surface
        }
        
        # Configure button styles
        style.configure('Primary.TButton',
                       background=colors['primary'],
                       foreground='white',
                       padding=(20, 10),
                       font=('Segoe UI', 10, 'bold'))
        
        style.map('Primary.TButton',
                 background=[('active', colors['primary_dark'])])
        
        style.configure('Secondary.TButton',
                       background=colors['secondary'],
                       foreground='white',
                       padding=(15, 8),
                       font=('Segoe UI', 9))
        
        # Configure frame styles
        style.configure('Card.TFrame',
                       background=colors['background'],
                       relief='flat',
                       borderwidth=1)
        
        style.configure('Sidebar.TFrame',
                       background=colors['surface'])
        
        # Configure label styles
        style.configure('Heading.TLabel',
                       font=('Segoe UI', 16, 'bold'),
                       foreground=colors['dark'])
        
        style.configure('Subheading.TLabel',
                       font=('Segoe UI', 12, 'bold'),
                       foreground=colors['secondary'])
        
        style.configure('Body.TLabel',
                       font=('Segoe UI', 10),
                       foreground=colors['dark'])
        
        # Configure notebook styles
        style.configure('Modern.TNotebook',
                       background=colors['surface'],
                       borderwidth=0)
        
        style.configure('Modern.TNotebook.Tab',
                       padding=(20, 10),
                       font=('Segoe UI', 10))
        
    def load_settings(self) -> Dict[str, Any]:
        """Load application settings from file."""
        settings_file = "config/gui_settings.json"
        default_settings = {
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
        
        try:
            if os.path.exists(settings_file):
                with open(settings_file, 'r') as f:
                    settings = json.load(f)
                # Merge with defaults to ensure all keys exist
                for key, value in default_settings.items():
                    if key not in settings:
                        settings[key] = value
                return settings
        except Exception as e:
            print(f"Error loading settings: {e}")
        
        return default_settings
    
    def save_settings(self):
        """Save current settings to file."""
        settings_file = "config/gui_settings.json"
        os.makedirs(os.path.dirname(settings_file), exist_ok=True)
        
        try:
            with open(settings_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
        except Exception as e:
            print(f"Error saving settings: {e}")
    
    def initialize_components(self) -> bool:
        """Initialize all WorkBuddy backend components."""
        try:
            # Initialize database
            self.db_manager = DatabaseManager("data/usage.db")
            
            # Initialize notification components
            self.notifier = WorkBuddyNotifier(self.db_manager)
            self.wellness_notifier = WellnessNotifier(self.db_manager)
            self.modal_notifier = ModalNotificationManager(self.db_manager)
            
            # Initialize activity tracker with error handling
            try:
                self.activity_tracker = WindowsActivityTracker(self.db_manager, poll_interval=5)
                print("✅ Activity tracker initialized")
            except Exception as tracker_error:
                print(f"⚠️ Activity tracker initialization failed: {tracker_error}")
                self.activity_tracker = None
            
            # Initialize other components
            self.focus_manager = FocusSessionManager(self.db_manager, self.modal_notifier)
            self.energy_tracker = EnergyTracker(self.db_manager)
            self.soundscape_manager = FocusSoundscapeManager(self.db_manager)
            self.meditation_manager = MeditationManager(self.db_manager)
            self.scheduler = ReminderScheduler(self.db_manager, self.modal_notifier)
            
            return True
            
        except Exception as e:
            messagebox.showerror("Initialization Error", 
                               f"Failed to initialize WorkBuddy components: {e}")
            return False
    
    def create_gui(self):
        """Create the main GUI interface."""
        # Create main container
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create sidebar
        self.create_sidebar(main_container)
        
        # Create content area
        self.create_content_area(main_container)
        
        # Initialize with dashboard
        self.show_dashboard()
    
    def create_sidebar(self, parent):
        """Create the navigation sidebar."""
        self.sidebar = ttk.Frame(parent, style='Sidebar.TFrame', width=250)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        self.sidebar.pack_propagate(False)
        
        # App title
        title_frame = ttk.Frame(self.sidebar)
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = ttk.Label(title_frame, text="🎯 WorkBuddy", 
                               style='Heading.TLabel')
        title_label.pack()
        
        subtitle_label = ttk.Label(title_frame, text="Wellness & Productivity", 
                                  style='Body.TLabel')
        subtitle_label.pack()
        
        # Navigation buttons
        nav_buttons = [
            ("📊 Dashboard", self.show_dashboard),
            ("🎯 Focus Sessions", self.show_focus_panel),
            ("📈 Tracking & Analytics", self.show_tracking_panel),
            ("🧘 Wellness & Health", self.show_wellness_panel),
            ("🎧 Soundscapes", self.show_soundscape_panel),
            ("🔧 System & Testing", self.show_system_panel),
            ("⚙️ Settings", self.show_settings_panel)
        ]
        
        for text, command in nav_buttons:
            btn = ttk.Button(self.sidebar, text=text, command=command,
                            style='Secondary.TButton')
            btn.pack(fill=tk.X, pady=2)
        
        # Status section
        status_frame = ttk.LabelFrame(self.sidebar, text="Status", padding=10)
        status_frame.pack(fill=tk.X, pady=(20, 0))
        
        self.status_label = ttk.Label(status_frame, text="Initializing...", 
                                     style='Body.TLabel')
        self.status_label.pack()
        
        # Quick actions
        quick_frame = ttk.LabelFrame(self.sidebar, text="Quick Actions", padding=10)
        quick_frame.pack(fill=tk.X, pady=(10, 0))
        
        quick_focus_btn = ttk.Button(quick_frame, text="Start Focus (25m)",
                                    command=self.quick_start_focus,
                                    style='Primary.TButton')
        quick_focus_btn.pack(fill=tk.X, pady=2)
        
        quick_energy_btn = ttk.Button(quick_frame, text="Energy Check-in",
                                     command=self.quick_energy_checkin,
                                     style='Secondary.TButton')
        quick_energy_btn.pack(fill=tk.X, pady=2)
        
        # Update status periodically
        self.update_status()
    
    def create_content_area(self, parent):
        """Create the main content area."""
        self.content_frame = ttk.Frame(parent, style='Card.TFrame')
        self.content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
    
    def clear_content(self):
        """Clear the current content area."""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def show_dashboard(self):
        """Show the main dashboard."""
        self.clear_content()
        self.dashboard = DashboardFrame(self.content_frame, self)
        self.current_panel = "dashboard"
    
    def show_focus_panel(self):
        """Show the focus sessions panel."""
        self.clear_content()
        self.focus_panel = FocusPanel(self.content_frame, self)
        self.current_panel = "focus"
    
    def show_tracking_panel(self):
        """Show the tracking and analytics panel."""
        self.clear_content()
        self.tracking_panel = TrackingPanel(self.content_frame, self)
        self.current_panel = "tracking"
    
    def show_wellness_panel(self):
        """Show the wellness and health panel."""
        self.clear_content()
        self.wellness_panel = WellnessPanel(self.content_frame, self)
        self.current_panel = "wellness"
    
    def show_soundscape_panel(self):
        """Show the soundscapes panel."""
        self.clear_content()
        self.soundscape_panel = SoundscapePanel(self.content_frame, self)
        self.current_panel = "soundscape"
    
    def show_system_panel(self):
        """Show the system and testing panel."""
        self.clear_content()
        self.system_panel = SystemPanel(self.content_frame, self)
        self.current_panel = "system"
    
    def show_settings_panel(self):
        """Show the settings panel."""
        self.clear_content()
        self.settings_panel = SettingsPanel(self.content_frame, self)
        self.current_panel = "settings"
    
    def quick_start_focus(self):
        """Quick start a 25-minute focus session."""
        if self.focus_manager:
            success = self.focus_manager.start_focus_session(25)
            if success:
                messagebox.showinfo("Focus Session", "25-minute focus session started!")
                self.show_focus_panel()
            else:
                messagebox.showwarning("Focus Session", "Could not start focus session. Check if one is already running.")
    
    def quick_energy_checkin(self):
        """Quick energy level check-in."""
        if self.energy_tracker:
            result = self.energy_tracker.show_energy_checkin()
            if result:
                energy_level, notes = result
                self.energy_tracker.log_energy_level(energy_level, notes)
                messagebox.showinfo("Energy Check-in", f"Energy level logged: {energy_level}/10")
    
    def update_status(self):
        """Update the status display."""
        if not self.is_running:
            return
        
        try:
            status_text = "🟢 Active"
            
            # Check focus session status
            if self.focus_manager:
                focus_status = self.focus_manager.get_status()
                if focus_status['state'] != 'stopped':
                    status_text += f"\n🎯 {focus_status['session_type'].replace('_', ' ').title()}"
                    status_text += f"\n⏱️ {focus_status['remaining_display']}"
            
            # Check activity tracker status
            if self.activity_tracker:
                tracker_status = self.activity_tracker.get_current_status()
                if tracker_status.get('is_tracker_disabled', False):
                    status_text += "\n⚠️ Tracking Disabled"
                elif tracker_status['current_app']:
                    app_name = tracker_status['current_app'][:15]
                    if len(tracker_status['current_app']) > 15:
                        app_name += "..."
                    status_text += f"\n📱 {app_name}"
            
            self.status_label.config(text=status_text)
            
        except Exception as e:
            print(f"Error updating status: {e}")
        
        # Schedule next update
        self.root.after(5000, self.update_status)
    
    def setup_system_tray(self):
        """Setup system tray functionality."""
        # This would require pystray library for full implementation
        # For now, we'll implement basic minimize to taskbar
        pass
    
    def start_background_services(self):
        """Start background tracking and reminder services."""
        self.is_running = True
        self.start_time = datetime.now()
        
        try:
            # Start activity tracking
            if self.activity_tracker and self.settings.get('auto_start_tracking', True):
                self.activity_tracker.start_tracking()
                print("✅ Activity tracker started")
            
            # Start reminder scheduler
            if self.scheduler:
                self.scheduler.start_all_reminders()
                print("✅ Reminder scheduler started")
            
            # Start status updates
            self.update_status()
            
        except Exception as e:
            print(f"Error starting background services: {e}")
    
    def stop_background_services(self):
        """Stop all background services."""
        self.is_running = False
        
        try:
            if self.activity_tracker:
                self.activity_tracker.stop_tracking()
            
            if self.scheduler:
                self.scheduler.stop_all_reminders()
            
            if self.focus_manager:
                self.focus_manager.stop_session(completed=False)
            
            if self.db_manager:
                self.db_manager.cleanup_old_data(30)
            
            print("✅ Background services stopped")
            
        except Exception as e:
            print(f"Error stopping background services: {e}")
    
    def sync_data_to_web(self):
        """Sync data to web application (if enabled)."""
        if not self.settings.get('data_sync_enabled', False):
            return
        
        try:
            # This would implement the actual sync logic
            # For now, just a placeholder
            print("Data sync would happen here...")
            
        except Exception as e:
            print(f"Error syncing data: {e}")
    
    def on_closing(self):
        """Handle application closing."""
        if self.settings.get('minimize_to_tray', False):
            # Minimize to tray instead of closing
            self.root.withdraw()
        else:
            # Ask for confirmation
            if messagebox.askokcancel("Quit", "Do you want to quit WorkBuddy?"):
                self.quit_application()
    
    def quit_application(self):
        """Quit the application completely."""
        self.stop_background_services()
        self.save_settings()
        self.root.quit()
        self.root.destroy()
    
    def run(self):
        """Start the GUI application."""
        # Start background services
        self.start_background_services()
        
        # Start GUI event loop
        self.root.mainloop()


def main():
    """Main entry point for WorkBuddy GUI application."""
    # Check if we're on Windows
    if os.name != 'nt':
        print("❌ Error: WorkBuddy is designed for Windows only.")
        sys.exit(1)
    
    try:
        app = WorkBuddyGUI()
        app.run()
    except KeyboardInterrupt:
        print("\nApplication interrupted by user.")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main() 