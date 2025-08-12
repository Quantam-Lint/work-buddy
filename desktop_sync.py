"""
Desktop Data Synchronization Module
Handles syncing WorkBuddy desktop app data to the web backend API
"""

import os
import sys
import json
import requests
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import threading
import time

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from db.database import DatabaseManager


class DataSyncManager:
    def __init__(self, db_manager: DatabaseManager, settings: Dict[str, Any]):
        """Initialize data sync manager."""
        self.db_manager = db_manager
        self.settings = settings
        self.api_endpoint = settings.get('api_endpoint', 'http://localhost:3001/api')
        self.sync_enabled = settings.get('data_sync_enabled', False)
        self.user_token = settings.get('sync_user_token', None)
        self.last_sync_time = settings.get('last_sync_time', None)
        
        # Sync configuration
        self.sync_interval = 300  # 5 minutes
        self.batch_size = 100
        self.retry_attempts = 3
        
        # Threading
        self.sync_thread = None
        self.is_syncing = False
        self.should_stop = False
        
    def start_sync_service(self):
        """Start the background sync service."""
        if not self.sync_enabled or not self.user_token:
            print("Data sync is disabled or no user token available")
            return
        
        if self.sync_thread and self.sync_thread.is_alive():
            print("Sync service already running")
            return
        
        self.should_stop = False
        self.sync_thread = threading.Thread(target=self._sync_loop, daemon=True)
        self.sync_thread.start()
        print("✅ Data sync service started")
    
    def stop_sync_service(self):
        """Stop the background sync service."""
        self.should_stop = True
        if self.sync_thread and self.sync_thread.is_alive():
            self.sync_thread.join(timeout=10)
        print("✅ Data sync service stopped")
    
    def _sync_loop(self):
        """Background sync loop."""
        while not self.should_stop:
            try:
                if self.sync_enabled and self.user_token:
                    self.sync_data()
                
                # Wait for next sync interval
                for _ in range(self.sync_interval):
                    if self.should_stop:
                        break
                    time.sleep(1)
                    
            except Exception as e:
                print(f"Error in sync loop: {e}")
                time.sleep(60)  # Wait 1 minute before retrying
    
    def sync_data(self) -> bool:
        """Sync data to the web backend."""
        if self.is_syncing:
            print("Sync already in progress")
            return False
        
        self.is_syncing = True
        
        try:
            print("🔄 Starting data sync...")
            
            # Sync different data types
            success = True
            success &= self._sync_app_usage()
            success &= self._sync_focus_sessions()
            success &= self._sync_energy_levels()
            success &= self._sync_meditation_sessions()
            
            if success:
                self.last_sync_time = datetime.now().isoformat()
                self._update_sync_settings()
                print("✅ Data sync completed successfully")
            else:
                print("⚠️ Data sync completed with some errors")
            
            return success
            
        except Exception as e:
            print(f"❌ Data sync failed: {e}")
            return False
        finally:
            self.is_syncing = False
    
    def _sync_app_usage(self) -> bool:
        """Sync application usage data."""
        try:
            # Get unsync app usage data
            with sqlite3.connect(self.db_manager.db_path) as conn:
                cursor = conn.cursor()
                
                # Get data since last sync
                since_date = self._get_sync_since_date()
                cursor.execute('''
                    SELECT app_name, start_time, end_time, duration_seconds, created_at
                    FROM app_usage 
                    WHERE DATE(start_time) >= ? AND duration_seconds IS NOT NULL
                    ORDER BY start_time
                    LIMIT ?
                ''', (since_date, self.batch_size))
                
                rows = cursor.fetchall()
                
                if not rows:
                    return True
                
                # Transform data for API
                app_usage_data = []
                for row in rows:
                    app_name, start_time, end_time, duration, created_at = row
                    
                    app_usage_data.append({
                        'appName': app_name,
                        'startTime': start_time,
                        'endTime': end_time,
                        'duration': duration,
                        'date': start_time[:10],  # YYYY-MM-DD
                        'category': self._categorize_app(app_name)
                    })
                
                # Send to API
                response = self._make_api_request('POST', '/sync/app-usage', {
                    'data': app_usage_data
                })
                
                if response and response.get('success'):
                    print(f"✅ Synced {len(app_usage_data)} app usage records")
                    return True
                else:
                    print(f"❌ Failed to sync app usage data")
                    return False
                    
        except Exception as e:
            print(f"Error syncing app usage: {e}")
            return False
    
    def _sync_focus_sessions(self) -> bool:
        """Sync focus session data."""
        try:
            # Get focus session data from the focus manager's database
            # This would need to be implemented based on the focus session storage
            # For now, return True as a placeholder
            print("✅ Focus sessions sync (placeholder)")
            return True
            
        except Exception as e:
            print(f"Error syncing focus sessions: {e}")
            return False
    
    def _sync_energy_levels(self) -> bool:
        """Sync energy level data."""
        try:
            # Get energy level data from the energy tracker's database
            # This would need to be implemented based on the energy tracker storage
            # For now, return True as a placeholder
            print("✅ Energy levels sync (placeholder)")
            return True
            
        except Exception as e:
            print(f"Error syncing energy levels: {e}")
            return False
    
    def _sync_meditation_sessions(self) -> bool:
        """Sync meditation session data."""
        try:
            # Get meditation session data from the meditation manager's database
            # This would need to be implemented based on the meditation manager storage
            # For now, return True as a placeholder
            print("✅ Meditation sessions sync (placeholder)")
            return True
            
        except Exception as e:
            print(f"Error syncing meditation sessions: {e}")
            return False
    
    def _make_api_request(self, method: str, endpoint: str, data: Dict = None) -> Optional[Dict]:
        """Make authenticated API request."""
        try:
            url = f"{self.api_endpoint}{endpoint}"
            headers = {
                'Authorization': f'Bearer {self.user_token}',
                'Content-Type': 'application/json'
            }
            
            for attempt in range(self.retry_attempts):
                try:
                    if method == 'GET':
                        response = requests.get(url, headers=headers, timeout=30)
                    elif method == 'POST':
                        response = requests.post(url, headers=headers, json=data, timeout=30)
                    elif method == 'PUT':
                        response = requests.put(url, headers=headers, json=data, timeout=30)
                    else:
                        raise ValueError(f"Unsupported HTTP method: {method}")
                    
                    if response.status_code == 200:
                        return response.json()
                    elif response.status_code == 401:
                        print("❌ Authentication failed - invalid token")
                        self.sync_enabled = False
                        return None
                    else:
                        print(f"API request failed with status {response.status_code}: {response.text}")
                        
                        if attempt < self.retry_attempts - 1:
                            time.sleep(2 ** attempt)  # Exponential backoff
                            continue
                        else:
                            return None
                            
                except requests.exceptions.RequestException as e:
                    print(f"Request exception (attempt {attempt + 1}): {e}")
                    if attempt < self.retry_attempts - 1:
                        time.sleep(2 ** attempt)
                        continue
                    else:
                        return None
            
            return None
            
        except Exception as e:
            print(f"Error making API request: {e}")
            return None
    
    def _get_sync_since_date(self) -> str:
        """Get the date to sync data from."""
        if self.last_sync_time:
            try:
                last_sync = datetime.fromisoformat(self.last_sync_time)
                # Sync from 1 day before last sync to avoid missing data
                since_date = (last_sync - timedelta(days=1)).strftime('%Y-%m-%d')
                return since_date
            except:
                pass
        
        # Default to last 7 days
        return (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
    
    def _categorize_app(self, app_name: str) -> str:
        """Categorize application based on name."""
        app_name_lower = app_name.lower()
        
        # Development tools
        if any(keyword in app_name_lower for keyword in [
            'code', 'studio', 'intellij', 'eclipse', 'vim', 'emacs', 'sublime',
            'atom', 'brackets', 'notepad++', 'git', 'terminal', 'cmd', 'powershell'
        ]):
            return 'development'
        
        # Productive apps
        if any(keyword in app_name_lower for keyword in [
            'word', 'excel', 'powerpoint', 'outlook', 'onenote', 'notion',
            'slack', 'teams', 'zoom', 'skype', 'discord', 'trello', 'asana'
        ]):
            return 'productive'
        
        # Communication
        if any(keyword in app_name_lower for keyword in [
            'mail', 'message', 'chat', 'whatsapp', 'telegram', 'signal'
        ]):
            return 'communication'
        
        # Entertainment
        if any(keyword in app_name_lower for keyword in [
            'youtube', 'netflix', 'spotify', 'steam', 'game', 'player',
            'media', 'vlc', 'music', 'video', 'twitch'
        ]):
            return 'entertainment'
        
        # Browsers (could be productive or distracting)
        if any(keyword in app_name_lower for keyword in [
            'chrome', 'firefox', 'edge', 'safari', 'opera', 'browser'
        ]):
            return 'neutral'
        
        return 'other'
    
    def _update_sync_settings(self):
        """Update sync settings in the application settings."""
        try:
            self.settings['last_sync_time'] = self.last_sync_time
            # This would save to the settings file in a real implementation
            print(f"Updated last sync time: {self.last_sync_time}")
        except Exception as e:
            print(f"Error updating sync settings: {e}")
    
    def authenticate_user(self, username: str, password: str) -> bool:
        """Authenticate user with the web backend."""
        try:
            response = self._make_api_request('POST', '/auth/login', {
                'identifier': username,
                'password': password
            })
            
            if response and response.get('success'):
                self.user_token = response['data']['token']
                self.settings['sync_user_token'] = self.user_token
                self.settings['sync_username'] = username
                self._update_sync_settings()
                print("✅ User authenticated successfully")
                return True
            else:
                print("❌ Authentication failed")
                return False
                
        except Exception as e:
            print(f"Error authenticating user: {e}")
            return False
    
    def test_connection(self) -> bool:
        """Test connection to the web backend."""
        try:
            response = requests.get(f"{self.api_endpoint}/health", timeout=10)
            if response.status_code == 200:
                print("✅ Connection to web backend successful")
                return True
            else:
                print(f"❌ Connection failed with status {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Connection test failed: {e}")
            return False
    
    def get_sync_status(self) -> Dict[str, Any]:
        """Get current sync status."""
        return {
            'enabled': self.sync_enabled,
            'authenticated': bool(self.user_token),
            'last_sync': self.last_sync_time,
            'is_syncing': self.is_syncing,
            'api_endpoint': self.api_endpoint
        } 