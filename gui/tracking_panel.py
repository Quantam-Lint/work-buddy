"""
Tracking panel for WorkBuddy GUI.
Shows analytics and usage statistics.
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime
import threading
from utils.time_utils import format_duration


class TrackingPanel:
    def __init__(self, parent, app):
        """Initialize the tracking panel."""
        self.parent = parent
        self.app = app
        
        # Create main frame
        self.main_frame = ttk.Frame(parent, padding=20)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create panel content
        self.create_header()
        self.create_overview()
        self.create_app_usage()
        self.create_productivity_metrics()
        
        # Start updates
        self.update_display()
    
    def create_header(self):
        """Create the panel header."""
        header_frame = ttk.Frame(self.main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = ttk.Label(header_frame, text="📈 Tracking & Analytics", style='Heading.TLabel')
        title_label.pack(side=tk.LEFT)
        
        # Date display
        date_label = ttk.Label(header_frame, text=datetime.now().strftime("%B %d, %Y"), 
                              style='Body.TLabel')
        date_label.pack(side=tk.RIGHT)
    
    def create_overview(self):
        """Create overview statistics."""
        overview_frame = ttk.LabelFrame(self.main_frame, text="Today's Overview", padding=15)
        overview_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Configure grid
        overview_frame.columnconfigure((0, 1, 2, 3), weight=1)
        
        # Total screen time
        self.screen_time_label = ttk.Label(overview_frame, text="Total Screen Time\n0h 0m", 
                                          style='Body.TLabel', justify=tk.CENTER)
        self.screen_time_label.grid(row=0, column=0, padx=10)
        
        # Active applications
        self.active_apps_label = ttk.Label(overview_frame, text="Active Applications\n0", 
                                          style='Body.TLabel', justify=tk.CENTER)
        self.active_apps_label.grid(row=0, column=1, padx=10)
        
        # Productivity score
        self.productivity_label = ttk.Label(overview_frame, text="Productivity Score\nN/A", 
                                           style='Body.TLabel', justify=tk.CENTER)
        self.productivity_label.grid(row=0, column=2, padx=10)
        
        # Focus efficiency
        self.efficiency_label = ttk.Label(overview_frame, text="Focus Efficiency\nN/A", 
                                         style='Body.TLabel', justify=tk.CENTER)
        self.efficiency_label.grid(row=0, column=3, padx=10)
    
    def create_app_usage(self):
        """Create application usage section."""
        app_frame = ttk.LabelFrame(self.main_frame, text="Application Usage", padding=15)
        app_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Create treeview for app usage
        columns = ("App", "Time", "Percentage")
        self.app_tree = ttk.Treeview(app_frame, columns=columns, show="headings", height=10)
        
        # Configure columns
        self.app_tree.heading("App", text="Application")
        self.app_tree.heading("Time", text="Time Used")
        self.app_tree.heading("Percentage", text="% of Total")
        
        self.app_tree.column("App", width=300)
        self.app_tree.column("Time", width=100)
        self.app_tree.column("Percentage", width=100)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(app_frame, orient=tk.VERTICAL, command=self.app_tree.yview)
        self.app_tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack treeview and scrollbar
        self.app_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_productivity_metrics(self):
        """Create productivity metrics section."""
        metrics_frame = ttk.LabelFrame(self.main_frame, text="Productivity Metrics", padding=15)
        metrics_frame.pack(fill=tk.X)
        
        # Configure grid
        metrics_frame.columnconfigure((0, 1), weight=1)
        
        # Left column - Focus sessions
        focus_frame = ttk.Frame(metrics_frame)
        focus_frame.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        
        ttk.Label(focus_frame, text="Focus Sessions", style='Subheading.TLabel').pack()
        self.focus_completed_label = ttk.Label(focus_frame, text="Completed: 0", style='Body.TLabel')
        self.focus_completed_label.pack()
        self.focus_rate_label = ttk.Label(focus_frame, text="Completion Rate: 0%", style='Body.TLabel')
        self.focus_rate_label.pack()
        self.focus_time_label = ttk.Label(focus_frame, text="Total Time: 0h 0m", style='Body.TLabel')
        self.focus_time_label.pack()
        
        # Right column - Wellness activities
        wellness_frame = ttk.Frame(metrics_frame)
        wellness_frame.grid(row=0, column=1, sticky="ew", padx=(10, 0))
        
        ttk.Label(wellness_frame, text="Wellness Activities", style='Subheading.TLabel').pack()
        self.energy_checkins_label = ttk.Label(wellness_frame, text="Energy Check-ins: 0", style='Body.TLabel')
        self.energy_checkins_label.pack()
        self.meditation_sessions_label = ttk.Label(wellness_frame, text="Meditation Sessions: 0", style='Body.TLabel')
        self.meditation_sessions_label.pack()
        self.wellness_score_label = ttk.Label(wellness_frame, text="Wellness Score: N/A", style='Body.TLabel')
        self.wellness_score_label.pack()
    
    def update_display(self):
        """Update the tracking display."""
        def update_data():
            try:
                today = datetime.now().strftime('%Y-%m-%d')
                
                # Update overview statistics
                if self.app.db_manager:
                    # Total screen time
                    total_time = self.app.db_manager.get_total_screen_time(today)
                    hours = total_time // 3600
                    minutes = (total_time % 3600) // 60
                    self.screen_time_label.config(text=f"Total Screen Time\n{hours}h {minutes}m")
                    
                    # Get app usage data
                    app_usage = self.app.db_manager.get_daily_usage(today)
                    self.active_apps_label.config(text=f"Active Applications\n{len(app_usage)}")
                    
                    # Update app usage tree
                    self.update_app_usage_tree(app_usage, total_time)
                
                # Update focus session metrics
                if self.app.focus_manager:
                    focus_stats = self.app.focus_manager.get_daily_stats()
                    self.focus_completed_label.config(text=f"Completed: {focus_stats['completed_sessions']}")
                    self.focus_rate_label.config(text=f"Completion Rate: {focus_stats['completion_rate']:.1f}%")
                    
                    focus_hours = focus_stats['total_focus_time'] // 3600
                    focus_minutes = (focus_stats['total_focus_time'] % 3600) // 60
                    self.focus_time_label.config(text=f"Total Time: {focus_hours}h {focus_minutes}m")
                    
                    # Calculate productivity score
                    productivity_score = self.calculate_productivity_score(focus_stats)
                    self.productivity_label.config(text=f"Productivity Score\n{productivity_score}")
                
                # Update wellness metrics
                if self.app.energy_tracker:
                    energy_stats = self.app.energy_tracker.get_daily_energy_stats()
                    self.energy_checkins_label.config(text=f"Energy Check-ins: {energy_stats['total_entries']}")
                
                if self.app.meditation_manager:
                    meditation_stats = self.app.meditation_manager.get_meditation_stats()
                    self.meditation_sessions_label.config(text=f"Meditation Sessions: {meditation_stats['completed_sessions']}")
                
                # Calculate and display wellness score (from wellness panel)
                wellness_score = self.calculate_wellness_score()
                self.wellness_score_label.config(text=f"Wellness Score: {wellness_score if wellness_score else 'N/A'}")
                
            except Exception as e:
                print(f"Error updating tracking panel: {e}")
        
        # Run update in background thread
        threading.Thread(target=update_data, daemon=True).start()
        
        # Schedule next update
        self.main_frame.after(10000, self.update_display)  # Update every 10 seconds
    
    def update_app_usage_tree(self, app_usage, total_time):
        """Update the application usage treeview."""
        # Clear existing items
        for item in self.app_tree.get_children():
            self.app_tree.delete(item)
        
        if not app_usage or total_time == 0:
            self.app_tree.insert("", "end", values=("No usage data available", "", ""))
            return
        
        # Add app usage data
        for app_name, duration in app_usage:
            time_str = format_duration(duration)
            percentage = (duration / total_time * 100) if total_time > 0 else 0
            percentage_str = f"{percentage:.1f}%"
            
            self.app_tree.insert("", "end", values=(app_name, time_str, percentage_str))
    
    def calculate_productivity_score(self, focus_stats):
        """Calculate a productivity score based on focus sessions."""
        try:
            base_score = 0
            
            # Points for completed sessions (up to 60 points)
            base_score += min(focus_stats['completed_sessions'] * 15, 60)
            
            # Points for completion rate (up to 30 points)
            base_score += (focus_stats['completion_rate'] / 100) * 30
            
            # Points for total focus time (up to 10 points)
            hours = focus_stats['total_focus_time'] / 3600
            base_score += min(hours * 2, 10)
            
            return min(int(base_score), 100)
        except:
            return "N/A"
    
    def calculate_wellness_score(self):
        """Calculate wellness score (simplified version)."""
        try:
            score = 0
            
            # Energy component
            if self.app.energy_tracker:
                energy_stats = self.app.energy_tracker.get_daily_energy_stats()
                if energy_stats['total_entries'] > 0:
                    score += min(energy_stats['total_entries'] * 10, 30)
                    if energy_stats['avg_energy'] >= 7:
                        score += 20
                    elif energy_stats['avg_energy'] >= 5:
                        score += 15
            
            # Meditation component
            if self.app.meditation_manager:
                meditation_stats = self.app.meditation_manager.get_meditation_stats()
                score += min(meditation_stats['completed_sessions'] * 15, 30)
                
                streak = self.app.meditation_manager.get_meditation_streak()
                if streak >= 3:
                    score += 20
            
            return min(score, 100)
        except:
            return None 