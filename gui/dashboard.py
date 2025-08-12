"""
Dashboard panel for WorkBuddy GUI.
Provides overview of all activities and quick access to features.
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta
import threading
from typing import Dict, Any
from utils.time_utils import format_duration


class DashboardFrame:
    def __init__(self, parent, app):
        """Initialize the dashboard frame."""
        self.parent = parent
        self.app = app
        
        # Create main frame
        self.main_frame = ttk.Frame(parent, padding=20)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create dashboard content
        self.create_header()
        self.create_overview_cards()
        self.create_activity_section()
        self.create_quick_actions()
        
        # Start data updates
        self.update_dashboard_data()
    
    def create_header(self):
        """Create the dashboard header."""
        header_frame = ttk.Frame(self.main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Title
        title_label = ttk.Label(header_frame, text="📊 Dashboard", style='Heading.TLabel')
        title_label.pack(side=tk.LEFT)
        
        # Current time
        self.time_label = ttk.Label(header_frame, text="", style='Body.TLabel')
        self.time_label.pack(side=tk.RIGHT)
        
        # Update time
        self.update_time()
    
    def create_overview_cards(self):
        """Create overview statistics cards."""
        cards_frame = ttk.Frame(self.main_frame)
        cards_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Configure grid
        cards_frame.columnconfigure((0, 1, 2, 3), weight=1)
        
        # Focus Sessions Card
        focus_card = self.create_stat_card(cards_frame, "🎯 Focus Sessions", "0", "Today")
        focus_card.grid(row=0, column=0, padx=5, sticky="ew")
        self.focus_card_value = focus_card.winfo_children()[1]
        
        # Screen Time Card
        screen_card = self.create_stat_card(cards_frame, "⏱️ Screen Time", "0h 0m", "Today")
        screen_card.grid(row=0, column=1, padx=5, sticky="ew")
        self.screen_card_value = screen_card.winfo_children()[1]
        
        # Energy Level Card
        energy_card = self.create_stat_card(cards_frame, "🔋 Energy Level", "N/A", "Latest")
        energy_card.grid(row=0, column=2, padx=5, sticky="ew")
        self.energy_card_value = energy_card.winfo_children()[1]
        
        # Meditation Streak Card
        meditation_card = self.create_stat_card(cards_frame, "🧘 Meditation", "0 days", "Streak")
        meditation_card.grid(row=0, column=3, padx=5, sticky="ew")
        self.meditation_card_value = meditation_card.winfo_children()[1]
    
    def create_stat_card(self, parent, title, value, subtitle):
        """Create a statistics card."""
        card = ttk.LabelFrame(parent, text="", padding=15)
        card.configure(style='Card.TFrame')
        
        # Title
        title_label = ttk.Label(card, text=title, style='Subheading.TLabel')
        title_label.pack()
        
        # Value
        value_label = ttk.Label(card, text=value, font=('Segoe UI', 20, 'bold'))
        value_label.pack(pady=5)
        
        # Subtitle
        subtitle_label = ttk.Label(card, text=subtitle, style='Body.TLabel')
        subtitle_label.pack()
        
        return card
    
    def create_activity_section(self):
        """Create the current activity and recent apps section."""
        activity_frame = ttk.LabelFrame(self.main_frame, text="Current Activity", padding=15)
        activity_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Current app info
        self.current_app_label = ttk.Label(activity_frame, text="No active application detected", 
                                          style='Body.TLabel')
        self.current_app_label.pack(pady=5)
        
        # Session duration
        self.session_duration_label = ttk.Label(activity_frame, text="Session: 0 minutes", 
                                               style='Body.TLabel')
        self.session_duration_label.pack(pady=5)
        
        # Recent apps frame
        recent_frame = ttk.LabelFrame(activity_frame, text="Top Apps Today", padding=10)
        recent_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Recent apps list
        self.recent_apps_frame = ttk.Frame(recent_frame)
        self.recent_apps_frame.pack(fill=tk.X)
        
        # Placeholder for recent apps
        placeholder = ttk.Label(self.recent_apps_frame, text="No app usage data available", 
                               style='Body.TLabel')
        placeholder.pack()
    
    def create_quick_actions(self):
        """Create quick action buttons."""
        actions_frame = ttk.LabelFrame(self.main_frame, text="Quick Actions", padding=15)
        actions_frame.pack(fill=tk.X)
        
        # Configure grid
        actions_frame.columnconfigure((0, 1, 2, 3), weight=1)
        
        # Quick action buttons
        actions = [
            ("🎯 Start Focus", self.app.quick_start_focus, 'Primary.TButton'),
            ("🔋 Energy Check", self.app.quick_energy_checkin, 'Secondary.TButton'),
            ("🧘 Quick Meditation", self.start_quick_meditation, 'Secondary.TButton'),
            ("🎧 Play Sounds", self.open_soundscapes, 'Secondary.TButton')
        ]
        
        for i, (text, command, style) in enumerate(actions):
            btn = ttk.Button(actions_frame, text=text, command=command, style=style)
            btn.grid(row=0, column=i, padx=5, sticky="ew")
    
    def start_quick_meditation(self):
        """Start a quick 5-minute meditation."""
        if self.app.meditation_manager:
            def meditation_callback(session, completed):
                if completed:
                    tk.messagebox.showinfo("Meditation", "Quick meditation completed! Great job!")
            
            success = self.app.meditation_manager.start_meditation('mindfulness', meditation_callback)
            if success:
                tk.messagebox.showinfo("Meditation", "Starting 5-minute mindfulness meditation...")
            else:
                tk.messagebox.showwarning("Meditation", "Could not start meditation session.")
    
    def open_soundscapes(self):
        """Open the soundscapes panel."""
        self.app.show_soundscape_panel()
    
    def update_time(self):
        """Update the current time display."""
        current_time = datetime.now().strftime("%I:%M %p - %A, %B %d")
        self.time_label.config(text=current_time)
        
        # Schedule next update
        self.main_frame.after(60000, self.update_time)  # Update every minute
    
    def update_dashboard_data(self):
        """Update dashboard data in background thread."""
        def update_data():
            try:
                # Update focus sessions count
                if self.app.focus_manager:
                    stats = self.app.focus_manager.get_daily_stats()
                    self.focus_card_value.config(text=str(stats.get('completed_sessions', 0)))
                
                # Update screen time
                if self.app.db_manager:
                    today = datetime.now().strftime('%Y-%m-%d')
                    total_time = self.app.db_manager.get_total_screen_time(today)
                    hours = total_time // 3600
                    minutes = (total_time % 3600) // 60
                    self.screen_card_value.config(text=f"{hours}h {minutes}m")
                
                # Update energy level
                if self.app.energy_tracker:
                    energy_stats = self.app.energy_tracker.get_daily_energy_stats()
                    if energy_stats['total_entries'] > 0:
                        self.energy_card_value.config(text=f"{energy_stats['avg_energy']}/10")
                    else:
                        self.energy_card_value.config(text="N/A")
                
                # Update meditation streak
                if self.app.meditation_manager:
                    streak = self.app.meditation_manager.get_meditation_streak()
                    self.meditation_card_value.config(text=f"{streak} days")
                
                # Update current activity
                if self.app.activity_tracker:
                    status = self.app.activity_tracker.get_current_status()
                    if status['current_app']:
                        self.current_app_label.config(text=f"Currently using: {status['current_app']}")
                        duration = format_duration(status['session_duration'])
                        self.session_duration_label.config(text=f"Session: {duration}")
                    else:
                        self.current_app_label.config(text="No active application detected")
                        self.session_duration_label.config(text="Session: 0 minutes")
                
                # Update recent apps
                self.update_recent_apps()
                
            except Exception as e:
                print(f"Error updating dashboard data: {e}")
        
        # Run update in background thread
        threading.Thread(target=update_data, daemon=True).start()
        
        # Schedule next update
        self.main_frame.after(10000, self.update_dashboard_data)  # Update every 10 seconds
    
    def update_recent_apps(self):
        """Update the recent apps display."""
        try:
            if not self.app.db_manager:
                return
            
            # Clear existing apps
            for widget in self.recent_apps_frame.winfo_children():
                widget.destroy()
            
            # Get top apps for today
            today = datetime.now().strftime('%Y-%m-%d')
            top_apps = self.app.db_manager.get_top_apps(today, 5)
            
            if top_apps:
                for i, (app_name, duration) in enumerate(top_apps):
                    app_frame = ttk.Frame(self.recent_apps_frame)
                    app_frame.pack(fill=tk.X, pady=2)
                    
                    # App name
                    name_label = ttk.Label(app_frame, text=f"{i+1}. {app_name}", 
                                          style='Body.TLabel')
                    name_label.pack(side=tk.LEFT)
                    
                    # Duration
                    duration_label = ttk.Label(app_frame, text=format_duration(duration), 
                                              style='Body.TLabel')
                    duration_label.pack(side=tk.RIGHT)
            else:
                placeholder = ttk.Label(self.recent_apps_frame, text="No app usage data available", 
                                       style='Body.TLabel')
                placeholder.pack()
                
        except Exception as e:
            print(f"Error updating recent apps: {e}") 