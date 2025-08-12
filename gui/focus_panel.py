"""
Focus Sessions panel for WorkBuddy GUI.
Manages Pomodoro technique and focus sessions.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import threading
from utils.time_utils import format_duration


class FocusPanel:
    def __init__(self, parent, app):
        """Initialize the focus sessions panel."""
        self.parent = parent
        self.app = app
        
        # Create main frame
        self.main_frame = ttk.Frame(parent, padding=20)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create panel content
        self.create_header()
        self.create_session_controls()
        self.create_current_session_display()
        self.create_statistics()
        
        # Start updates
        self.update_display()
    
    def create_header(self):
        """Create the panel header."""
        header_frame = ttk.Frame(self.main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = ttk.Label(header_frame, text="🎯 Focus Sessions", style='Heading.TLabel')
        title_label.pack(side=tk.LEFT)
        
        # Status indicator
        self.status_label = ttk.Label(header_frame, text="No active session", style='Body.TLabel')
        self.status_label.pack(side=tk.RIGHT)
    
    def create_session_controls(self):
        """Create session control buttons."""
        controls_frame = ttk.LabelFrame(self.main_frame, text="Session Controls", padding=15)
        controls_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Configure grid
        controls_frame.columnconfigure((0, 1, 2, 3), weight=1)
        
        # Duration selection
        duration_frame = ttk.Frame(controls_frame)
        duration_frame.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 10))
        
        ttk.Label(duration_frame, text="Focus Duration:", style='Body.TLabel').pack(side=tk.LEFT)
        
        self.focus_duration_var = tk.StringVar(value="25")
        duration_combo = ttk.Combobox(duration_frame, textvariable=self.focus_duration_var, 
                                     values=["15", "25", "30", "45", "60", "90"], 
                                     width=10, state="readonly")
        duration_combo.pack(side=tk.LEFT, padx=(10, 0))
        
        ttk.Label(duration_frame, text="minutes", style='Body.TLabel').pack(side=tk.LEFT, padx=(5, 0))
        
        # Control buttons
        self.start_btn = ttk.Button(controls_frame, text="🎯 Start Focus", 
                                   command=self.start_focus_session, style='Primary.TButton')
        self.start_btn.grid(row=1, column=0, padx=5, sticky="ew")
        
        self.break_btn = ttk.Button(controls_frame, text="☕ Start Break", 
                                   command=self.start_break_session, style='Secondary.TButton')
        self.break_btn.grid(row=1, column=1, padx=5, sticky="ew")
        
        self.pause_btn = ttk.Button(controls_frame, text="⏸️ Pause", 
                                   command=self.pause_session, style='Secondary.TButton', 
                                   state="disabled")
        self.pause_btn.grid(row=1, column=2, padx=5, sticky="ew")
        
        self.stop_btn = ttk.Button(controls_frame, text="🛑 Stop", 
                                  command=self.stop_session, style='Secondary.TButton', 
                                  state="disabled")
        self.stop_btn.grid(row=1, column=3, padx=5, sticky="ew")
    
    def create_current_session_display(self):
        """Create current session display."""
        session_frame = ttk.LabelFrame(self.main_frame, text="Current Session", padding=15)
        session_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Session type and timer
        timer_frame = ttk.Frame(session_frame)
        timer_frame.pack(fill=tk.X)
        
        self.session_type_label = ttk.Label(timer_frame, text="No Session Active", 
                                           style='Subheading.TLabel')
        self.session_type_label.pack()
        
        self.timer_label = ttk.Label(timer_frame, text="--:--", 
                                    font=('Segoe UI', 36, 'bold'))
        self.timer_label.pack(pady=10)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(session_frame, variable=self.progress_var, 
                                           maximum=100, length=400)
        self.progress_bar.pack(pady=10)
        
        # Session info
        self.session_info_label = ttk.Label(session_frame, text="Start a focus session to begin", 
                                           style='Body.TLabel')
        self.session_info_label.pack()
    
    def create_statistics(self):
        """Create statistics display."""
        stats_frame = ttk.LabelFrame(self.main_frame, text="Today's Statistics", padding=15)
        stats_frame.pack(fill=tk.BOTH, expand=True)
        
        # Configure grid for stats
        stats_frame.columnconfigure((0, 1, 2), weight=1)
        
        # Sessions completed
        self.completed_label = ttk.Label(stats_frame, text="Sessions Completed\n0", 
                                        style='Body.TLabel', justify=tk.CENTER)
        self.completed_label.grid(row=0, column=0, padx=10, pady=5)
        
        # Total focus time
        self.focus_time_label = ttk.Label(stats_frame, text="Total Focus Time\n0h 0m", 
                                         style='Body.TLabel', justify=tk.CENTER)
        self.focus_time_label.grid(row=0, column=1, padx=10, pady=5)
        
        # Completion rate
        self.completion_rate_label = ttk.Label(stats_frame, text="Completion Rate\n0%", 
                                              style='Body.TLabel', justify=tk.CENTER)
        self.completion_rate_label.grid(row=0, column=2, padx=10, pady=5)
        
        # Recent sessions list
        recent_frame = ttk.LabelFrame(stats_frame, text="Recent Sessions", padding=10)
        recent_frame.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(10, 0))
        
        # Scrollable frame for recent sessions
        canvas = tk.Canvas(recent_frame, height=150)
        scrollbar = ttk.Scrollbar(recent_frame, orient="vertical", command=canvas.yview)
        self.recent_sessions_frame = ttk.Frame(canvas)
        
        self.recent_sessions_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.recent_sessions_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Placeholder for recent sessions
        placeholder = ttk.Label(self.recent_sessions_frame, text="No recent sessions", 
                               style='Body.TLabel')
        placeholder.pack()
    
    def start_focus_session(self):
        """Start a focus session."""
        try:
            duration = int(self.focus_duration_var.get())
            if self.app.focus_manager:
                success = self.app.focus_manager.start_focus_session(duration)
                if success:
                    self.update_button_states("running")
                    messagebox.showinfo("Focus Session", f"Focus session started for {duration} minutes!")
                else:
                    messagebox.showwarning("Focus Session", "Could not start focus session. One may already be running.")
        except ValueError:
            messagebox.showerror("Error", "Invalid duration selected.")
    
    def start_break_session(self):
        """Start a break session."""
        if self.app.focus_manager:
            success = self.app.focus_manager.start_break_session()
            if success:
                self.update_button_states("break")
                messagebox.showinfo("Break Session", "Break session started! Take a rest.")
            else:
                messagebox.showwarning("Break Session", "Could not start break session.")
    
    def pause_session(self):
        """Pause the current session."""
        if self.app.focus_manager:
            success = self.app.focus_manager.pause_session()
            if success:
                self.update_button_states("paused")
                # Change pause button to resume
                self.pause_btn.config(text="▶️ Resume", command=self.resume_session)
    
    def resume_session(self):
        """Resume the paused session."""
        if self.app.focus_manager:
            success = self.app.focus_manager.resume_session()
            if success:
                self.update_button_states("running")
                # Change resume button back to pause
                self.pause_btn.config(text="⏸️ Pause", command=self.pause_session)
    
    def stop_session(self):
        """Stop the current session."""
        if self.app.focus_manager:
            success = self.app.focus_manager.stop_session(completed=False)
            if success:
                self.update_button_states("stopped")
                messagebox.showinfo("Session Stopped", "Session stopped.")
    
    def update_button_states(self, state):
        """Update button states based on session state."""
        if state == "stopped":
            self.start_btn.config(state="normal")
            self.break_btn.config(state="normal")
            self.pause_btn.config(state="disabled", text="⏸️ Pause", command=self.pause_session)
            self.stop_btn.config(state="disabled")
        elif state in ["running", "break"]:
            self.start_btn.config(state="disabled")
            self.break_btn.config(state="disabled")
            self.pause_btn.config(state="normal")
            self.stop_btn.config(state="normal")
        elif state == "paused":
            self.start_btn.config(state="disabled")
            self.break_btn.config(state="disabled")
            self.pause_btn.config(state="normal")
            self.stop_btn.config(state="normal")
    
    def update_display(self):
        """Update the display with current session information."""
        def update_data():
            try:
                if not self.app.focus_manager:
                    return
                
                # Get current session status
                status = self.app.focus_manager.get_status()
                
                # Update session display
                if status['state'] == 'stopped':
                    self.session_type_label.config(text="No Session Active")
                    self.timer_label.config(text="--:--")
                    self.progress_var.set(0)
                    self.session_info_label.config(text="Start a focus session to begin")
                    self.status_label.config(text="No active session")
                    self.update_button_states("stopped")
                else:
                    session_type = status['session_type'].replace('_', ' ').title()
                    self.session_type_label.config(text=f"{session_type} Session")
                    self.timer_label.config(text=status['remaining_display'])
                    
                    # Calculate progress
                    # Get the configured duration for this session type
                    if status['session_type'] == 'focus':
                        total_duration = self.focus_duration_var.get() * 60  # Convert to seconds
                    elif status['session_type'] == 'short_break':
                        total_duration = 5 * 60  # 5 minutes
                    elif status['session_type'] == 'long_break':
                        total_duration = 15 * 60  # 15 minutes
                    else:
                        total_duration = 25 * 60  # Default 25 minutes
                    
                    if total_duration > 0:
                        elapsed = total_duration - status['remaining_time']
                        progress = (elapsed / total_duration) * 100
                        self.progress_var.set(max(0, min(100, progress)))
                    
                    state_text = status['state'].title()
                    self.session_info_label.config(text=f"Status: {state_text}")
                    self.status_label.config(text=f"{session_type} - {status['remaining_display']}")
                    
                    # Update button states if needed
                    if status['state'] == 'paused':
                        self.pause_btn.config(text="▶️ Resume", command=self.resume_session)
                    else:
                        self.pause_btn.config(text="⏸️ Pause", command=self.pause_session)
                
                # Update statistics
                stats = self.app.focus_manager.get_daily_stats()
                
                self.completed_label.config(text=f"Sessions Completed\n{stats['completed_sessions']}")
                
                hours = stats['total_focus_time'] // 3600
                minutes = (stats['total_focus_time'] % 3600) // 60
                self.focus_time_label.config(text=f"Total Focus Time\n{hours}h {minutes}m")
                
                completion_rate = stats['completion_rate']
                self.completion_rate_label.config(text=f"Completion Rate\n{completion_rate:.1f}%")
                
                # Update recent sessions (simplified for now)
                self.update_recent_sessions()
                
            except Exception as e:
                print(f"Error updating focus panel: {e}")
        
        # Run update in background thread
        threading.Thread(target=update_data, daemon=True).start()
        
        # Schedule next update
        self.main_frame.after(1000, self.update_display)  # Update every second
    
    def update_recent_sessions(self):
        """Update the recent sessions display."""
        try:
            # Clear existing sessions
            for widget in self.recent_sessions_frame.winfo_children():
                widget.destroy()
            
            # For now, show placeholder - in full implementation would query database
            placeholder = ttk.Label(self.recent_sessions_frame, 
                                   text="Recent sessions will appear here", 
                                   style='Body.TLabel')
            placeholder.pack()
            
        except Exception as e:
            print(f"Error updating recent sessions: {e}") 