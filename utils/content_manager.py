from datetime import datetime

class ContentManager:
    """Manages website content and settings"""
    
    def __init__(self, db_manager):
        self.db = db_manager
    
    def get_content_settings(self):
        """Get all content settings"""
        query = 'SELECT setting_key, setting_value FROM content_settings'
        result = self.db.execute_query(query, fetch=True)
        
        settings = {}
        for row in result:
            settings[row['setting_key']] = row['setting_value']
        
        return settings
    
    def update_content_setting(self, key, value, updated_by):
        """Update a content setting"""
        try:
            query = '''
            INSERT OR REPLACE INTO content_settings (setting_key, setting_value, updated_at, updated_by)
            VALUES (?, ?, ?, ?)
            '''
            return self.db.execute_query(query, (key, value, datetime.now(), updated_by))
        except Exception as e:
            print(f"Error updating content setting: {e}")
            return False
    
    def get_statistics(self):
        """Get website statistics"""
        query = 'SELECT stat_key, stat_value FROM statistics'
        result = self.db.execute_query(query, fetch=True)
        
        stats = {}
        for row in result:
            stats[row['stat_key']] = row['stat_value']
        
        return stats
    
    def update_statistic(self, key, value, updated_by):
        """Update a statistic"""
        try:
            query = '''
            INSERT OR REPLACE INTO statistics (stat_key, stat_value, updated_at, updated_by)
            VALUES (?, ?, ?, ?)
            '''
            return self.db.execute_query(query, (key, value, datetime.now(), updated_by))
        except Exception as e:
            print(f"Error updating statistic: {e}")
            return False
    
    def get_universities(self):
        """Get all active universities"""
        query = '''
        SELECT * FROM universities 
        WHERE is_active = 1 
        ORDER BY name ASC
        '''
        return self.db.execute_query(query, fetch=True)
    
    def add_university(self, name, location, established, university_type, description, courses, website, ranking):
        """Add a new university"""
        try:
            query = '''
            INSERT INTO universities (name, location, established, type, description, courses, website, ranking, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
            return self.db.execute_query(query, (
                name, location, established, university_type, description, courses, website, ranking, datetime.now()
            ))
        except Exception as e:
            print(f"Error adding university: {e}")
            return False
    
    def update_university(self, university_id, name, location, established, university_type, description, courses, website, ranking):
        """Update a university"""
        try:
            query = '''
            UPDATE universities 
            SET name = ?, location = ?, established = ?, type = ?, description = ?, 
                courses = ?, website = ?, ranking = ?
            WHERE id = ?
            '''
            return self.db.execute_query(query, (
                name, location, established, university_type, description, courses, website, ranking, university_id
            ))
        except Exception as e:
            print(f"Error updating university: {e}")
            return False
    
    def delete_university(self, university_id):
        """Delete a university"""
        try:
            query = 'UPDATE universities SET is_active = 0 WHERE id = ?'
            return self.db.execute_query(query, (university_id,))
        except Exception as e:
            print(f"Error deleting university: {e}")
            return False
    
    def get_countries_served(self):
        """Get all active countries served"""
        query = '''
        SELECT * FROM countries_served 
        WHERE is_active = 1 
        ORDER BY name ASC
        '''
        return self.db.execute_query(query, fetch=True)
    
    def add_country(self, name, flag_emoji, students_count):
        """Add a new country"""
        try:
            query = '''
            INSERT INTO countries_served (name, flag_emoji, students_count, created_at)
            VALUES (?, ?, ?, ?)
            '''
            return self.db.execute_query(query, (name, flag_emoji, students_count, datetime.now()))
        except Exception as e:
            print(f"Error adding country: {e}")
            return False
    
    def update_country(self, country_id, name, flag_emoji, students_count):
        """Update a country"""
        try:
            query = '''
            UPDATE countries_served 
            SET name = ?, flag_emoji = ?, students_count = ?
            WHERE id = ?
            '''
            return self.db.execute_query(query, (name, flag_emoji, students_count, country_id))
        except Exception as e:
            print(f"Error updating country: {e}")
            return False
    
    def delete_country(self, country_id):
        """Delete a country"""
        try:
            query = 'UPDATE countries_served SET is_active = 0 WHERE id = ?'
            return self.db.execute_query(query, (country_id,))
        except Exception as e:
            print(f"Error deleting country: {e}")
            return False
    
    def get_university_by_id(self, university_id):
        """Get university by ID"""
        query = 'SELECT * FROM universities WHERE id = ?'
        result = self.db.execute_query(query, (university_id,), fetch=True)
        return result[0] if result else None
    
    def get_country_by_id(self, country_id):
        """Get country by ID"""
        query = 'SELECT * FROM countries_served WHERE id = ?'
        result = self.db.execute_query(query, (country_id,), fetch=True)
        return result[0] if result else None