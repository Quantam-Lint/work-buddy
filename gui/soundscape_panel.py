"""
Soundscape panel for WorkBuddy GUI.
Manages ambient sounds and focus soundscapes.
"""

import tkinter as tk
from tkinter import ttk, messagebox


class SoundscapePanel:
    def __init__(self, parent, app):
        """Initialize the soundscape panel."""
        self.parent = parent
        self.app = app
        
        # Create main frame
        self.main_frame = ttk.Frame(parent, padding=20)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create panel content
        self.create_header()
        self.create_sound_controls()
        self.create_sound_grid()
        
    def create_header(self):
        """Create the panel header."""
        header_frame = ttk.Frame(self.main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = ttk.Label(header_frame, text="🎧 Ambient Soundscapes", style='Heading.TLabel')
        title_label.pack(side=tk.LEFT)
        
        # Current status
        self.status_label = ttk.Label(header_frame, text="No sound playing", style='Body.TLabel')
        self.status_label.pack(side=tk.RIGHT)
    
    def create_sound_controls(self):
        """Create sound control buttons."""
        controls_frame = ttk.LabelFrame(self.main_frame, text="Sound Controls", padding=15)
        controls_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Configure grid
        controls_frame.columnconfigure((0, 1, 2, 3), weight=1)
        
        # Control buttons
        stop_btn = ttk.Button(controls_frame, text="🔇 Stop All", 
                             command=self.stop_all_sounds, style='Secondary.TButton')
        stop_btn.grid(row=0, column=0, padx=5, sticky="ew")
        
        volume_btn = ttk.Button(controls_frame, text="🔊 Volume Control", 
                               command=self.show_volume_control, style='Secondary.TButton')
        volume_btn.grid(row=0, column=1, padx=5, sticky="ew")
        
        regenerate_btn = ttk.Button(controls_frame, text="🔄 Regenerate Sounds", 
                                   command=self.regenerate_sounds, style='Secondary.TButton')
        regenerate_btn.grid(row=0, column=2, padx=5, sticky="ew")
        
        control_panel_btn = ttk.Button(controls_frame, text="⚙️ Advanced Controls", 
                                      command=self.show_control_panel, style='Primary.TButton')
        control_panel_btn.grid(row=0, column=3, padx=5, sticky="ew")
    
    def create_sound_grid(self):
        """Create grid of sound options."""
        sounds_frame = ttk.LabelFrame(self.main_frame, text="Available Soundscapes", padding=15)
        sounds_frame.pack(fill=tk.BOTH, expand=True)
        
        # Configure grid
        sounds_frame.columnconfigure((0, 1, 2), weight=1)
        
        # Sound options
        sounds = [
            ("🌧️ Rain Sounds", "rain", "Gentle rainfall for focus"),
            ("🌊 Ocean Waves", "ocean", "Calming ocean waves"),
            ("🌲 Forest Ambiance", "forest", "Peaceful forest sounds"),
            ("⚪ White Noise", "white_noise", "Pure white noise"),
            ("🟤 Brown Noise", "brown_noise", "Deep brown noise"),
            ("🩷 Pink Noise", "pink_noise", "Balanced pink noise"),
            ("☕ Coffee Shop", "coffee_shop", "Café atmosphere"),
            ("🔥 Fireplace", "fireplace", "Crackling fireplace"),
        ]
        
        for i, (name, key, description) in enumerate(sounds):
            row = i // 3
            col = i % 3
            
            # Create sound card
            sound_card = ttk.Frame(sounds_frame, style='Card.TFrame', padding=15)
            sound_card.grid(row=row, column=col, padx=10, pady=10, sticky="ew")
            
            # Sound name
            name_label = ttk.Label(sound_card, text=name, style='Subheading.TLabel')
            name_label.pack()
            
            # Description
            desc_label = ttk.Label(sound_card, text=description, style='Body.TLabel', 
                                  font=('Segoe UI', 9))
            desc_label.pack(pady=5)
            
            # Play button
            play_btn = ttk.Button(sound_card, text="▶️ Play", 
                                 command=lambda k=key: self.play_sound(k),
                                 style='Primary.TButton')
            play_btn.pack(fill=tk.X)
    
    def play_sound(self, sound_key):
        """Play a specific sound."""
        if self.app.soundscape_manager:
            success = self.app.soundscape_manager.play_soundscape(sound_key)
            if success:
                sound_name = sound_key.replace('_', ' ').title()
                self.status_label.config(text=f"Playing: {sound_name}")
                messagebox.showinfo("Soundscape", f"Playing {sound_name}")
            else:
                messagebox.showerror("Error", f"Failed to play {sound_key}")
        else:
            messagebox.showerror("Error", "Soundscape manager not available")
    
    def stop_all_sounds(self):
        """Stop all playing sounds."""
        if self.app.soundscape_manager:
            self.app.soundscape_manager.stop_soundscape()
            self.status_label.config(text="No sound playing")
            messagebox.showinfo("Soundscape", "All sounds stopped")
    
    def show_volume_control(self):
        """Show volume control dialog."""
        # Create volume control window
        volume_window = tk.Toplevel(self.parent)
        volume_window.title("Volume Control")
        volume_window.geometry("300x150")
        volume_window.resizable(False, False)
        
        # Center the window
        volume_window.transient(self.parent)
        volume_window.grab_set()
        
        # Volume slider
        ttk.Label(volume_window, text="Volume Level", style='Subheading.TLabel').pack(pady=10)
        
        volume_var = tk.DoubleVar(value=50)  # Default volume
        volume_scale = ttk.Scale(volume_window, from_=0, to=100, orient=tk.HORIZONTAL, 
                               variable=volume_var, length=250)
        volume_scale.pack(pady=10)
        
        # Volume label
        volume_label = ttk.Label(volume_window, text="50%", style='Body.TLabel')
        volume_label.pack()
        
        def update_volume_label(*args):
            volume_label.config(text=f"{int(volume_var.get())}%")
        
        volume_var.trace('w', update_volume_label)
        
        # Apply button
        def apply_volume():
            # In a full implementation, this would adjust the actual volume
            messagebox.showinfo("Volume", f"Volume set to {int(volume_var.get())}%")
            volume_window.destroy()
        
        ttk.Button(volume_window, text="Apply", command=apply_volume, 
                  style='Primary.TButton').pack(pady=10)
    
    def regenerate_sounds(self):
        """Regenerate all sound files."""
        if self.app.soundscape_manager:
            # Show progress dialog
            progress_window = tk.Toplevel(self.parent)
            progress_window.title("Regenerating Sounds")
            progress_window.geometry("400x150")
            progress_window.resizable(False, False)
            progress_window.transient(self.parent)
            progress_window.grab_set()
            
            ttk.Label(progress_window, text="Regenerating sound files...", 
                     style='Subheading.TLabel').pack(pady=20)
            
            progress_bar = ttk.Progressbar(progress_window, mode='indeterminate')
            progress_bar.pack(pady=10, padx=20, fill=tk.X)
            progress_bar.start()
            
            def regenerate():
                try:
                    self.app.soundscape_manager.regenerate_all_sounds()
                    progress_bar.stop()
                    progress_window.destroy()
                    messagebox.showinfo("Success", "All sounds have been regenerated with improved quality!")
                except Exception as e:
                    progress_bar.stop()
                    progress_window.destroy()
                    messagebox.showerror("Error", f"Failed to regenerate sounds: {e}")
            
            # Start regeneration in background
            import threading
            threading.Thread(target=regenerate, daemon=True).start()
    
    def show_control_panel(self):
        """Show the advanced soundscape control panel."""
        if self.app.soundscape_manager:
            self.app.soundscape_manager.show_control_window()
            messagebox.showinfo("Control Panel", "Advanced soundscape control window opened")
        else:
            messagebox.showerror("Error", "Soundscape manager not available") 