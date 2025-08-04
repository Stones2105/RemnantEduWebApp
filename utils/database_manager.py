import sqlite3
import json
import os
from datetime import datetime
import hashlib

class DatabaseManager:
    """Manages all database operations for the educational consultancy system"""
    
    def __init__(self):
        self.db_path = "remnant_scholars.db"
        self.init_database()
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Initialize all database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Admins table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            admin_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'admin',
            referral_id TEXT UNIQUE NOT NULL,
            security_question TEXT,
            security_answer_hash TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            created_by TEXT,
            is_active BOOLEAN DEFAULT 1,
            last_login TIMESTAMP
        )
        ''')
        
        # Applications table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS applications (
            application_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            whatsapp TEXT,
            country TEXT NOT NULL,
            dob DATE NOT NULL,
            gender TEXT NOT NULL,
            mother_name TEXT NOT NULL,
            mother_phone TEXT NOT NULL,
            mother_whatsapp TEXT,
            father_name TEXT NOT NULL,
            father_phone TEXT NOT NULL,
            father_whatsapp TEXT,
            hostel_preference TEXT NOT NULL,
            academic_performance TEXT NOT NULL,
            course TEXT NOT NULL,
            additional_info TEXT,
            submission_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'Pending Review',
            reviewed_by TEXT,
            review_date TIMESTAMP,
            notes TEXT
        )
        ''')
        
        # Testimonials table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS testimonials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            student_name TEXT NOT NULL,
            course TEXT,
            university TEXT,
            country TEXT,
            image_path TEXT,
            video_path TEXT,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            created_by TEXT,
            display_order INTEGER DEFAULT 0
        )
        ''')
        
        # Universities table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS universities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location TEXT NOT NULL,
            established TEXT,
            type TEXT DEFAULT 'University',
            description TEXT,
            courses TEXT,
            website TEXT,
            ranking TEXT,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Countries table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS countries_served (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            flag_emoji TEXT,
            students_count INTEGER DEFAULT 0,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Content settings table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS content_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            setting_key TEXT UNIQUE NOT NULL,
            setting_value TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_by TEXT
        )
        ''')
        
        # Statistics table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS statistics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stat_key TEXT UNIQUE NOT NULL,
            stat_value INTEGER DEFAULT 0,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_by TEXT
        )
        ''')
        
        conn.commit()
        conn.close()
        
        # Initialize default content settings
        self._init_default_settings()
    
    def _init_default_settings(self):
        """Initialize default content settings"""
        default_settings = {
            'mission_statement': 'Empowering students worldwide to achieve their educational dreams in India through expert guidance and comprehensive support.',
            'vision_statement': 'To be the leading educational consultancy connecting international students with quality education opportunities in India.',
            'company_email': 'info@remnantscholars.com',
            'company_phone': '+91-9876543210',
            'company_address': 'Educational Hub, New Delhi, India'
        }
        
        default_stats = {
            'students_enrolled': 500,
            'universities': 25,
            'countries': 15,
            'success_rate': 95
        }
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Insert default settings if they don't exist
        for key, value in default_settings.items():
            cursor.execute('''
            INSERT OR IGNORE INTO content_settings (setting_key, setting_value)
            VALUES (?, ?)
            ''', (key, value))
        
        # Insert default statistics if they don't exist
        for key, value in default_stats.items():
            cursor.execute('''
            INSERT OR IGNORE INTO statistics (stat_key, stat_value)
            VALUES (?, ?)
            ''', (key, value))
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, password, hash_value):
        """Verify password against hash"""
        return self.hash_password(password) == hash_value
    
    def execute_query(self, query, params=None, fetch=False):
        """Execute a query and return results if fetch=True"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            if fetch:
                result = cursor.fetchall()
                # Get column names
                columns = [description[0] for description in cursor.description]
                # Convert to list of dictionaries
                result = [dict(zip(columns, row)) for row in result]
                conn.close()
                return result
            else:
                conn.commit()
                conn.close()
                return True
                
        except Exception as e:
            conn.close()
            print(f"Database error: {e}")
            return False if not fetch else []
    
    def get_all_applications(self):
        """Get all applications"""
        query = '''
        SELECT * FROM applications 
        ORDER BY submission_date DESC
        '''
        return self.execute_query(query, fetch=True)
    
    def get_application_by_id(self, app_id):
        """Get application by ID"""
        query = 'SELECT * FROM applications WHERE application_id = ?'
        result = self.execute_query(query, (app_id,), fetch=True)
        return result[0] if result else None
    
    def update_application_status(self, app_id, status, reviewed_by, notes=None):
        """Update application status"""
        query = '''
        UPDATE applications 
        SET status = ?, reviewed_by = ?, review_date = ?, notes = ?
        WHERE application_id = ?
        '''
        return self.execute_query(query, (status, reviewed_by, datetime.now(), notes, app_id))
    
    def get_admin_by_id(self, admin_id):
        """Get admin by ID"""
        query = 'SELECT * FROM admins WHERE admin_id = ? AND is_active = 1'
        result = self.execute_query(query, (admin_id,), fetch=True)
        return result[0] if result else None
    
    def get_all_admins(self):
        """Get all active admins"""
        query = 'SELECT * FROM admins WHERE is_active = 1 ORDER BY created_at DESC'
        return self.execute_query(query, fetch=True)
    
    def update_admin_login(self, admin_id):
        """Update last login time"""
        query = 'UPDATE admins SET last_login = ? WHERE admin_id = ?'
        return self.execute_query(query, (datetime.now(), admin_id))
    
    def change_admin_password(self, admin_id, new_password_hash):
        """Change admin password"""
        query = 'UPDATE admins SET password_hash = ? WHERE admin_id = ?'
        return self.execute_query(query, (new_password_hash, admin_id))
    
    def deactivate_admin(self, admin_id):
        """Deactivate admin account"""
        query = 'UPDATE admins SET is_active = 0 WHERE admin_id = ?'
        return self.execute_query(query, (admin_id,))
    
    def get_dashboard_stats(self):
        """Get dashboard statistics"""
        stats = {}
        
        # Applications stats
        query = 'SELECT COUNT(*) as total FROM applications'
        result = self.execute_query(query, fetch=True)
        stats['total_applications'] = result[0]['total'] if result else 0
        
        query = 'SELECT COUNT(*) as pending FROM applications WHERE status = "Pending Review"'
        result = self.execute_query(query, fetch=True)
        stats['pending_applications'] = result[0]['pending'] if result else 0
        
        query = 'SELECT COUNT(*) as approved FROM applications WHERE status = "Approved"'
        result = self.execute_query(query, fetch=True)
        stats['approved_applications'] = result[0]['approved'] if result else 0
        
        # Recent applications (last 7 days)
        query = '''
        SELECT COUNT(*) as recent 
        FROM applications 
        WHERE submission_date >= datetime('now', '-7 days')
        '''
        result = self.execute_query(query, fetch=True)
        stats['recent_applications'] = result[0]['recent'] if result else 0
        
        return stats