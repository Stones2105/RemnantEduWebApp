import json
import os
from datetime import datetime

class DashboardManager:
    """Manages saving and loading of dashboard configurations"""
    
    def __init__(self):
        self.dashboards_dir = "saved_dashboards"
        self._ensure_directory_exists()
    
    def _ensure_directory_exists(self):
        """Create dashboards directory if it doesn't exist"""
        if not os.path.exists(self.dashboards_dir):
            os.makedirs(self.dashboards_dir)
    
    def save_dashboard(self, name, config):
        """Save a dashboard configuration"""
        try:
            # Clean the name for filename
            clean_name = "".join(c for c in name if c.isalnum() or c in (' ', '-', '_')).strip()
            filename = f"{clean_name.replace(' ', '_')}.json"
            filepath = os.path.join(self.dashboards_dir, filename)
            
            # Add metadata
            dashboard_data = {
                'name': name,
                'created_at': datetime.now().isoformat(),
                'config': config
            }
            
            with open(filepath, 'w') as f:
                json.dump(dashboard_data, f, indent=2)
            
            return True
            
        except Exception as e:
            raise Exception(f"Error saving dashboard: {str(e)}")
    
    def load_dashboard(self, name):
        """Load a dashboard configuration"""
        try:
            clean_name = "".join(c for c in name if c.isalnum() or c in (' ', '-', '_')).strip()
            filename = f"{clean_name.replace(' ', '_')}.json"
            filepath = os.path.join(self.dashboards_dir, filename)
            
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"Dashboard '{name}' not found")
            
            with open(filepath, 'r') as f:
                dashboard_data = json.load(f)
            
            return dashboard_data['config']
            
        except Exception as e:
            raise Exception(f"Error loading dashboard: {str(e)}")
    
    def list_dashboards(self):
        """List all saved dashboards"""
        try:
            if not os.path.exists(self.dashboards_dir):
                return []
            
            dashboards = []
            for filename in os.listdir(self.dashboards_dir):
                if filename.endswith('.json'):
                    filepath = os.path.join(self.dashboards_dir, filename)
                    try:
                        with open(filepath, 'r') as f:
                            dashboard_data = json.load(f)
                        dashboards.append(dashboard_data['name'])
                    except:
                        # Skip corrupted files
                        continue
            
            return sorted(dashboards)
            
        except Exception as e:
            raise Exception(f"Error listing dashboards: {str(e)}")
    
    def delete_dashboard(self, name):
        """Delete a saved dashboard"""
        try:
            clean_name = "".join(c for c in name if c.isalnum() or c in (' ', '-', '_')).strip()
            filename = f"{clean_name.replace(' ', '_')}.json"
            filepath = os.path.join(self.dashboards_dir, filename)
            
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"Dashboard '{name}' not found")
            
            os.remove(filepath)
            return True
            
        except Exception as e:
            raise Exception(f"Error deleting dashboard: {str(e)}")
    
    def get_dashboard_info(self, name):
        """Get information about a dashboard"""
        try:
            clean_name = "".join(c for c in name if c.isalnum() or c in (' ', '-', '_')).strip()
            filename = f"{clean_name.replace(' ', '_')}.json"
            filepath = os.path.join(self.dashboards_dir, filename)
            
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"Dashboard '{name}' not found")
            
            with open(filepath, 'r') as f:
                dashboard_data = json.load(f)
            
            info = {
                'name': dashboard_data['name'],
                'created_at': dashboard_data['created_at'],
                'chart_count': len(dashboard_data['config'].get('charts', [])),
                'file_size': os.path.getsize(filepath)
            }
            
            return info
            
        except Exception as e:
            raise Exception(f"Error getting dashboard info: {str(e)}")
