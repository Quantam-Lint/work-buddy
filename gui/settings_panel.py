"""
Settings panel for WorkBuddy GUI.
Manages application settings and preferences.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json


class SettingsPanel:
    def __init__(self, parent, app):
        """Initialize the settings panel."""
        self.parent = parent
        self.app = app
        
        # Create main frame
        self.main_frame = ttk.Frame(parent, padding=20)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create panel content
        self.create_header()
        self.create_general_settings()
        self.create_focus_settings()
        self.create_wellness_settings()
        self.create_data_sync_settings()
        self.create_action_buttons()
        
        # Load current settings
        self.load_settings()
    
    def create_header(self):
        """Create the panel header."""
        header_frame = ttk.Frame(self.main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = ttk.Label(header_frame, text="⚙️ Settings", style='Heading.TLabel')
        title_label.pack(side=tk.LEFT)
    
    def create_general_settings(self):
        """Create general settings section."""
        general_frame = ttk.LabelFrame(self.main_frame, text="General Settings", padding=15)
        general_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Auto-start tracking
        self.auto_start_var = tk.BooleanVar()
        auto_start_check = ttk.Checkbutton(general_frame, text="Auto-start activity tracking", 
                                          variable=self.auto_start_var)
        auto_start_check.pack(anchor=tk.W, pady=2)
        
        # Minimize to tray
        self.minimize_tray_var = tk.BooleanVar()
        minimize_check = ttk.Checkbutton(general_frame, text="Minimize to system tray instead of closing", 
                                        variable=self.minimize_tray_var)
        minimize_check.pack(anchor=tk.W, pady=2)
        
        # Show notifications
        self.show_notifications_var = tk.BooleanVar()
        notifications_check = ttk.Checkbutton(general_frame, text="Show wellness reminders and notifications", 
                                             variable=self.show_notifications_var)
        notifications_check.pack(anchor=tk.W, pady=2)
        
        # Work hours
        work_hours_frame = ttk.Frame(general_frame)
        work_hours_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Label(work_hours_frame, text="Work Hours:", style='Body.TLabel').pack(side=tk.LEFT)
        
        self.work_start_var = tk.StringVar()
        start_combo = ttk.Combobox(work_hours_frame, textvariable=self.work_start_var, 
                                  values=[f"{h:02d}:00" for h in range(24)], width=8, state="readonly")
        start_combo.pack(side=tk.LEFT, padx=(10, 5))
        
        ttk.Label(work_hours_frame, text="to", style='Body.TLabel').pack(side=tk.LEFT, padx=5)
        
        self.work_end_var = tk.StringVar()
        end_combo = ttk.Combobox(work_hours_frame, textvariable=self.work_end_var, 
                                values=[f"{h:02d}:00" for h in range(24)], width=8, state="readonly")
        end_combo.pack(side=tk.LEFT, padx=(5, 0))
    
    def create_focus_settings(self):
        """Create focus session settings."""
        focus_frame = ttk.LabelFrame(self.main_frame, text="Focus Session Settings", padding=15)
        focus_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Configure grid
        focus_frame.columnconfigure((0, 1, 2), weight=1)
        
        # Focus duration
        ttk.Label(focus_frame, text="Default Focus Duration (minutes):", 
                 style='Body.TLabel').grid(row=0, column=0, sticky="w")
        
        self.focus_duration_var = tk.StringVar()
        focus_spin = ttk.Spinbox(focus_frame, from_=15, to=120, textvariable=self.focus_duration_var, 
                                width=10)
        focus_spin.grid(row=0, column=1, padx=(10, 0), sticky="w")
        
        # Break duration
        ttk.Label(focus_frame, text="Short Break Duration (minutes):", 
                 style='Body.TLabel').grid(row=1, column=0, sticky="w", pady=(10, 0))
        
        self.break_duration_var = tk.StringVar()
        break_spin = ttk.Spinbox(focus_frame, from_=3, to=15, textvariable=self.break_duration_var, 
                                width=10)
        break_spin.grid(row=1, column=1, padx=(10, 0), pady=(10, 0), sticky="w")
        
        # Long break duration
        ttk.Label(focus_frame, text="Long Break Duration (minutes):", 
                 style='Body.TLabel').grid(row=2, column=0, sticky="w", pady=(10, 0))
        
        self.long_break_duration_var = tk.StringVar()
        long_break_spin = ttk.Spinbox(focus_frame, from_=15, to=30, textvariable=self.long_break_duration_var, 
                                     width=10)
        long_break_spin.grid(row=2, column=1, padx=(10, 0), pady=(10, 0), sticky="w")
    
    def create_wellness_settings(self):
        """Create wellness settings."""
        wellness_frame = ttk.LabelFrame(self.main_frame, text="Wellness Settings", padding=15)
        wellness_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Energy check-in reminders
        self.energy_reminders_var = tk.BooleanVar()
        energy_check = ttk.Checkbutton(wellness_frame, text="Enable energy level check-in reminders", 
                                      variable=self.energy_reminders_var)
        energy_check.pack(anchor=tk.W, pady=2)
        
        # Meditation reminders
        self.meditation_reminders_var = tk.BooleanVar()
        meditation_check = ttk.Checkbutton(wellness_frame, text="Enable daily meditation reminders", 
                                          variable=self.meditation_reminders_var)
        meditation_check.pack(anchor=tk.W, pady=2)
        
        # Break enforcement
        self.break_enforcement_var = tk.BooleanVar()
        break_check = ttk.Checkbutton(wellness_frame, text="Use modal (blocking) break reminders", 
                                     variable=self.break_enforcement_var)
        break_check.pack(anchor=tk.W, pady=2)
    
    def create_data_sync_settings(self):
        """Create data synchronization settings."""
        sync_frame = ttk.LabelFrame(self.main_frame, text="Data Synchronization", padding=15)
        sync_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Enable data sync
        self.data_sync_var = tk.BooleanVar()
        sync_check = ttk.Checkbutton(sync_frame, text="Enable data sync to web dashboard", 
                                    variable=self.data_sync_var, command=self.toggle_sync_settings)
        sync_check.pack(anchor=tk.W, pady=2)
        
        # API endpoint
        endpoint_frame = ttk.Frame(sync_frame)
        endpoint_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Label(endpoint_frame, text="API Endpoint:", style='Body.TLabel').pack(side=tk.LEFT)
        
        self.api_endpoint_var = tk.StringVar()
        self.api_endpoint_entry = ttk.Entry(endpoint_frame, textvariable=self.api_endpoint_var, width=40)
        self.api_endpoint_entry.pack(side=tk.LEFT, padx=(10, 0), fill=tk.X, expand=True)
        
        # Test connection button
        self.test_connection_btn = ttk.Button(sync_frame, text="Test Connection", 
                                             command=self.test_api_connection, style='Secondary.TButton')
        self.test_connection_btn.pack(pady=(10, 0))
        
        # Sync info
        self.sync_info_label = ttk.Label(sync_frame, text="Data sync is disabled", 
                                        style='Body.TLabel')
        self.sync_info_label.pack(pady=(5, 0))
    
    def create_action_buttons(self):
        """Create action buttons."""
        button_frame = ttk.Frame(self.main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        # Save button
        save_btn = ttk.Button(button_frame, text="💾 Save Settings", 
                             command=self.save_settings, style='Primary.TButton')
        save_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Reset button
        reset_btn = ttk.Button(button_frame, text="🔄 Reset to Defaults", 
                              command=self.reset_settings, style='Secondary.TButton')
        reset_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Export button
        export_btn = ttk.Button(button_frame, text="📤 Export Settings", 
                               command=self.export_settings, style='Secondary.TButton')
        export_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Import button
        import_btn = ttk.Button(button_frame, text="📥 Import Settings", 
                               command=self.import_settings, style='Secondary.TButton')
        import_btn.pack(side=tk.RIGHT)
    
    def load_settings(self):
        """Load current settings into the form."""
        settings = self.app.settings
        
        # General settings
        self.auto_start_var.set(settings.get('auto_start_tracking', True))
        self.minimize_tray_var.set(settings.get('minimize_to_tray', True))
        self.show_notifications_var.set(settings.get('show_notifications', True))
        
        # Work hours
        work_hours = settings.get('work_hours', {'start': '09:00', 'end': '17:00'})
        self.work_start_var.set(work_hours['start'])
        self.work_end_var.set(work_hours['end'])
        
        # Focus settings
        self.focus_duration_var.set(str(settings.get('focus_duration', 25)))
        self.break_duration_var.set(str(settings.get('break_duration', 5)))
        self.long_break_duration_var.set(str(settings.get('long_break_duration', 15)))
        
        # Wellness settings (using defaults since they're not in current settings)
        self.energy_reminders_var.set(True)
        self.meditation_reminders_var.set(True)
        self.break_enforcement_var.set(True)
        
        # Data sync settings
        self.data_sync_var.set(settings.get('data_sync_enabled', False))
        self.api_endpoint_var.set(settings.get('api_endpoint', 'http://localhost:3001/api'))
        
        # Update sync settings visibility
        self.toggle_sync_settings()
    
    def toggle_sync_settings(self):
        """Toggle sync settings visibility based on checkbox."""
        if self.data_sync_var.get():
            self.api_endpoint_entry.config(state='normal')
            self.test_connection_btn.config(state='normal')
            self.sync_info_label.config(text="Data sync is enabled - usage data will be sent to web dashboard")
        else:
            self.api_endpoint_entry.config(state='disabled')
            self.test_connection_btn.config(state='disabled')
            self.sync_info_label.config(text="Data sync is disabled - all data stays local")
    
    def test_api_connection(self):
        """Test connection to API endpoint."""
        endpoint = self.api_endpoint_var.get()
        if not endpoint:
            messagebox.showerror("Error", "Please enter an API endpoint")
            return
        
        try:
            # In a full implementation, this would make an actual HTTP request
            # For now, just validate the URL format
            if endpoint.startswith(('http://', 'https://')):
                messagebox.showinfo("Connection Test", 
                                   f"Connection test successful!\nEndpoint: {endpoint}\n\n"
                                   "Note: This is a simulated test. In production, this would "
                                   "verify actual connectivity to the web dashboard.")
            else:
                messagebox.showerror("Error", "Invalid URL format. Please use http:// or https://")
        except Exception as e:
            messagebox.showerror("Connection Test Failed", f"Could not connect to {endpoint}\n\nError: {e}")
    
    def save_settings(self):
        """Save current settings."""
        try:
            # Update app settings
            self.app.settings.update({
                'auto_start_tracking': self.auto_start_var.get(),
                'minimize_to_tray': self.minimize_tray_var.get(),
                'show_notifications': self.show_notifications_var.get(),
                'work_hours': {
                    'start': self.work_start_var.get(),
                    'end': self.work_end_var.get()
                },
                'focus_duration': int(self.focus_duration_var.get()),
                'break_duration': int(self.break_duration_var.get()),
                'long_break_duration': int(self.long_break_duration_var.get()),
                'data_sync_enabled': self.data_sync_var.get(),
                'api_endpoint': self.api_endpoint_var.get()
            })
            
            # Save to file
            self.app.save_settings()
            
            messagebox.showinfo("Settings Saved", 
                               "Settings have been saved successfully!\n\n"
                               "Some changes may require restarting WorkBuddy to take effect.")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings: {e}")
    
    def reset_settings(self):
        """Reset settings to defaults."""
        result = messagebox.askyesno("Reset Settings", 
                                   "This will reset all settings to their default values. Continue?")
        if result:
            # Reset to defaults
            self.auto_start_var.set(True)
            self.minimize_tray_var.set(True)
            self.show_notifications_var.set(True)
            self.work_start_var.set('09:00')
            self.work_end_var.set('17:00')
            self.focus_duration_var.set('25')
            self.break_duration_var.set('5')
            self.long_break_duration_var.set('15')
            self.energy_reminders_var.set(True)
            self.meditation_reminders_var.set(True)
            self.break_enforcement_var.set(True)
            self.data_sync_var.set(False)
            self.api_endpoint_var.set('http://localhost:3001/api')
            
            self.toggle_sync_settings()
            messagebox.showinfo("Settings Reset", "All settings have been reset to default values.")
    
    def export_settings(self):
        """Export settings to file."""
        try:
            from tkinter import filedialog
            
            filename = filedialog.asksaveasfilename(
                title="Export Settings",
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            
            if filename:
                with open(filename, 'w') as f:
                    json.dump(self.app.settings, f, indent=2)
                
                messagebox.showinfo("Export Successful", f"Settings exported to {filename}")
                
        except Exception as e:
            messagebox.showerror("Export Failed", f"Failed to export settings: {e}")
    
    def import_settings(self):
        """Import settings from file."""
        try:
            from tkinter import filedialog
            
            filename = filedialog.askopenfilename(
                title="Import Settings",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            
            if filename:
                with open(filename, 'r') as f:
                    imported_settings = json.load(f)
                
                # Update app settings
                self.app.settings.update(imported_settings)
                
                # Reload the form
                self.load_settings()
                
                messagebox.showinfo("Import Successful", 
                                   f"Settings imported from {filename}\n\n"
                                   "Don't forget to save the settings to apply them.")
                
        except Exception as e:
            messagebox.showerror("Import Failed", f"Failed to import settings: {e}") 