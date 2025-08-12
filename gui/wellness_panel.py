"""
Wellness panel for WorkBuddy GUI.
Manages energy tracking, meditation, and wellness features.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import threading


class WellnessPanel:
    def __init__(self, parent, app):
        """Initialize the wellness panel."""
        self.parent = parent
        self.app = app
        
        # Create main frame
        self.main_frame = ttk.Frame(parent, padding=20)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create panel content
        self.create_header()
        self.create_energy_section()
        self.create_meditation_section()
        self.create_wellness_stats()
        
        # Start updates
        self.update_display()
    
    def create_header(self):
        """Create the panel header."""
        header_frame = ttk.Frame(self.main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = ttk.Label(header_frame, text="🧘 Wellness & Health", style='Heading.TLabel')
        title_label.pack(side=tk.LEFT)
    
    def create_energy_section(self):
        """Create energy tracking section."""
        energy_frame = ttk.LabelFrame(self.main_frame, text="Energy Level Tracking", padding=15)
        energy_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Current energy display
        current_frame = ttk.Frame(energy_frame)
        current_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.current_energy_label = ttk.Label(current_frame, text="Latest Energy: N/A", 
                                             style='Subheading.TLabel')
        self.current_energy_label.pack(side=tk.LEFT)
        
        # Energy check-in button
        energy_btn = ttk.Button(current_frame, text="🔋 Energy Check-in", 
                               command=self.energy_checkin, style='Primary.TButton')
        energy_btn.pack(side=tk.RIGHT)
        
        # Energy insights
        self.energy_insights_label = ttk.Label(energy_frame, text="Complete an energy check-in to see insights", 
                                              style='Body.TLabel', wraplength=600)
        self.energy_insights_label.pack(pady=5)
    
    def create_meditation_section(self):
        """Create meditation section."""
        meditation_frame = ttk.LabelFrame(self.main_frame, text="Guided Meditation", padding=15)
        meditation_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Meditation options
        meditation_frame.columnconfigure((0, 1, 2), weight=1)
        
        meditations = [
            ("🧘 Mindfulness (5 min)", "mindfulness", "Basic mindfulness meditation"),
            ("🫁 Breathing (10 min)", "breathing", "Focused breathing exercise"),
            ("🌊 Body Scan (15 min)", "body_scan", "Progressive body relaxation"),
            ("😌 Stress Relief (12 min)", "stress_relief", "Stress reduction session"),
            ("💝 Loving-Kindness (12 min)", "loving_kindness", "Compassion meditation")
        ]
        
        for i, (text, session_type, description) in enumerate(meditations):
            row = i // 3
            col = i % 3
            
            med_frame = ttk.Frame(meditation_frame)
            med_frame.grid(row=row, column=col, padx=5, pady=5, sticky="ew")
            
            btn = ttk.Button(med_frame, text=text, 
                           command=lambda st=session_type: self.start_meditation(st),
                           style='Secondary.TButton')
            btn.pack(fill=tk.X)
            
            desc_label = ttk.Label(med_frame, text=description, style='Body.TLabel', 
                                  font=('Segoe UI', 8))
            desc_label.pack()
        
        # Meditation status
        self.meditation_status_label = ttk.Label(meditation_frame, text="No active meditation session", 
                                                style='Body.TLabel')
        # Calculate next row for status label
        next_row = (len(meditations) - 1) // 3 + 1
        self.meditation_status_label.grid(row=next_row, column=0, columnspan=3, pady=(10, 0))
    
    def create_wellness_stats(self):
        """Create wellness statistics section."""
        stats_frame = ttk.LabelFrame(self.main_frame, text="Wellness Statistics", padding=15)
        stats_frame.pack(fill=tk.BOTH, expand=True)
        
        # Configure grid for stats
        stats_frame.columnconfigure((0, 1, 2), weight=1)
        
        # Energy stats
        energy_stats_frame = ttk.Frame(stats_frame)
        energy_stats_frame.grid(row=0, column=0, padx=10, sticky="ew")
        
        ttk.Label(energy_stats_frame, text="Energy Today", style='Subheading.TLabel').pack()
        self.energy_checkins_label = ttk.Label(energy_stats_frame, text="Check-ins: 0", style='Body.TLabel')
        self.energy_checkins_label.pack()
        self.avg_energy_label = ttk.Label(energy_stats_frame, text="Average: N/A", style='Body.TLabel')
        self.avg_energy_label.pack()
        
        # Meditation stats
        meditation_stats_frame = ttk.Frame(stats_frame)
        meditation_stats_frame.grid(row=0, column=1, padx=10, sticky="ew")
        
        ttk.Label(meditation_stats_frame, text="Meditation", style='Subheading.TLabel').pack()
        self.meditation_sessions_label = ttk.Label(meditation_stats_frame, text="Sessions: 0", style='Body.TLabel')
        self.meditation_sessions_label.pack()
        self.meditation_streak_label = ttk.Label(meditation_stats_frame, text="Streak: 0 days", style='Body.TLabel')
        self.meditation_streak_label.pack()
        
        # Wellness score
        wellness_score_frame = ttk.Frame(stats_frame)
        wellness_score_frame.grid(row=0, column=2, padx=10, sticky="ew")
        
        ttk.Label(wellness_score_frame, text="Wellness Score", style='Subheading.TLabel').pack()
        self.wellness_score_label = ttk.Label(wellness_score_frame, text="N/A", 
                                             font=('Segoe UI', 24, 'bold'))
        self.wellness_score_label.pack()
        ttk.Label(wellness_score_frame, text="out of 100", style='Body.TLabel').pack()
    
    def energy_checkin(self):
        """Perform energy level check-in."""
        if self.app.energy_tracker:
            result = self.app.energy_tracker.show_energy_checkin()
            if result:
                energy_level, notes = result
                self.app.energy_tracker.log_energy_level(energy_level, notes)
                messagebox.showinfo("Energy Check-in", f"Energy level logged: {energy_level}/10")
                # Update display will refresh automatically
    
    def start_meditation(self, session_type):
        """Start a meditation session."""
        if not self.app.meditation_manager:
            messagebox.showerror("Error", "Meditation manager not available")
            return
        
        def meditation_callback(session, completed):
            if completed:
                messagebox.showinfo("Meditation Complete", 
                                   f"Meditation '{session.name}' completed successfully! Great job!")
                self.meditation_status_label.config(text="Meditation completed successfully!")
            else:
                self.meditation_status_label.config(text="Meditation ended early")
        
        success = self.app.meditation_manager.start_meditation(session_type, meditation_callback)
        if success:
            self.meditation_status_label.config(text=f"Starting {session_type} meditation...")
        else:
            messagebox.showwarning("Meditation", "Could not start meditation session. One may already be running.")
    
    def update_display(self):
        """Update the wellness display."""
        def update_data():
            try:
                # Update energy tracking data
                if self.app.energy_tracker:
                    energy_stats = self.app.energy_tracker.get_daily_energy_stats()
                    
                    if energy_stats['total_entries'] > 0:
                        self.current_energy_label.config(text=f"Latest Energy: {energy_stats['avg_energy']}/10")
                        self.energy_checkins_label.config(text=f"Check-ins: {energy_stats['total_entries']}")
                        self.avg_energy_label.config(text=f"Average: {energy_stats['avg_energy']}/10")
                        
                        # Generate insights
                        insights = self.app.energy_tracker.generate_energy_insights()
                        if insights:
                            insights_text = " • ".join(insights[:2])  # Show first 2 insights
                            self.energy_insights_label.config(text=insights_text)
                    else:
                        self.current_energy_label.config(text="Latest Energy: N/A")
                        self.energy_checkins_label.config(text="Check-ins: 0")
                        self.avg_energy_label.config(text="Average: N/A")
                
                # Update meditation data
                if self.app.meditation_manager:
                    meditation_stats = self.app.meditation_manager.get_meditation_stats()
                    streak = self.app.meditation_manager.get_meditation_streak()
                    
                    self.meditation_sessions_label.config(text=f"Sessions: {meditation_stats['completed_sessions']}")
                    self.meditation_streak_label.config(text=f"Streak: {streak} days")
                
                # Calculate wellness score (simplified)
                wellness_score = self.calculate_wellness_score()
                if wellness_score is not None:
                    self.wellness_score_label.config(text=str(wellness_score))
                else:
                    self.wellness_score_label.config(text="N/A")
                
            except Exception as e:
                print(f"Error updating wellness panel: {e}")
        
        # Run update in background thread
        threading.Thread(target=update_data, daemon=True).start()
        
        # Schedule next update
        self.main_frame.after(10000, self.update_display)  # Update every 10 seconds
    
    def calculate_wellness_score(self):
        """Calculate a simple wellness score based on activities."""
        try:
            score = 0
            max_score = 100
            
            # Energy tracking component (30 points)
            if self.app.energy_tracker:
                energy_stats = self.app.energy_tracker.get_daily_energy_stats()
                if energy_stats['total_entries'] > 0:
                    # Points for checking in
                    score += min(energy_stats['total_entries'] * 5, 15)
                    # Points for good energy levels
                    if energy_stats['avg_energy'] >= 7:
                        score += 15
                    elif energy_stats['avg_energy'] >= 5:
                        score += 10
                    else:
                        score += 5
            
            # Meditation component (30 points)
            if self.app.meditation_manager:
                meditation_stats = self.app.meditation_manager.get_meditation_stats()
                streak = self.app.meditation_manager.get_meditation_streak()
                
                # Points for sessions today
                score += min(meditation_stats['completed_sessions'] * 10, 20)
                # Points for streak
                if streak >= 7:
                    score += 10
                elif streak >= 3:
                    score += 7
                elif streak >= 1:
                    score += 5
            
            # Focus sessions component (40 points)
            if self.app.focus_manager:
                focus_stats = self.app.focus_manager.get_daily_stats()
                # Points for completed sessions
                score += min(focus_stats['completed_sessions'] * 8, 24)
                # Points for completion rate
                if focus_stats['completion_rate'] >= 80:
                    score += 16
                elif focus_stats['completion_rate'] >= 60:
                    score += 12
                elif focus_stats['completion_rate'] >= 40:
                    score += 8
                else:
                    score += 4
            
            return min(score, max_score)
            
        except Exception as e:
            print(f"Error calculating wellness score: {e}")
            return None 