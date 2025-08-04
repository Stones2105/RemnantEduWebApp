from datetime import datetime
import json

class ApplicationHandler:
    """Handles student application operations"""
    
    def __init__(self, db_manager):
        self.db = db_manager
    
    def save_application(self, application_data):
        """Save a new student application"""
        try:
            query = '''
            INSERT INTO applications (
                application_id, name, email, phone, whatsapp, country, dob, gender,
                mother_name, mother_phone, mother_whatsapp, father_name, father_phone, 
                father_whatsapp, hostel_preference, academic_performance, course, 
                additional_info, submission_date, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
            
            values = (
                application_data['application_id'],
                application_data['name'],
                application_data['email'],
                application_data['phone'],
                application_data.get('whatsapp', ''),
                application_data['country'],
                application_data['dob'],
                application_data['gender'],
                application_data['mother_name'],
                application_data['mother_phone'],
                application_data.get('mother_whatsapp', ''),
                application_data['father_name'],
                application_data['father_phone'],
                application_data.get('father_whatsapp', ''),
                application_data['hostel_preference'],
                application_data['academic_performance'],
                application_data['course'],
                application_data.get('additional_info', ''),
                application_data['submission_date'],
                application_data.get('status', 'Pending Review')
            )
            
            return self.db.execute_query(query, values)
            
        except Exception as e:
            print(f"Error saving application: {e}")
            return False
    
    def get_all_applications(self):
        """Get all applications with pagination support"""
        return self.db.get_all_applications()
    
    def get_application_by_id(self, app_id):
        """Get specific application by ID"""
        return self.db.get_application_by_id(app_id)
    
    def update_application_status(self, app_id, status, reviewed_by, notes=None):
        """Update application status and add review notes"""
        return self.db.update_application_status(app_id, status, reviewed_by, notes)
    
    def get_applications_by_status(self, status):
        """Get applications filtered by status"""
        query = 'SELECT * FROM applications WHERE status = ? ORDER BY submission_date DESC'
        return self.db.execute_query(query, (status,), fetch=True)
    
    def get_applications_by_country(self, country):
        """Get applications filtered by country"""
        query = 'SELECT * FROM applications WHERE country = ? ORDER BY submission_date DESC'
        return self.db.execute_query(query, (country,), fetch=True)
    
    def get_all_countries(self):
        """Get all unique countries from applications"""
        try:
            query = 'SELECT DISTINCT country FROM applications WHERE country IS NOT NULL ORDER BY country'
            result = self.db.execute_query(query, fetch=True)
            return [row['country'] for row in result] if result else []
        except Exception as e:
            print(f"Error getting countries: {e}")
            return []
    
    def get_applications_by_status_and_country(self, status, country):
        """Get applications filtered by both status and country"""
        try:
            query = 'SELECT * FROM applications WHERE status = ? AND country = ? ORDER BY submission_date DESC'
            return self.db.execute_query(query, (status, country), fetch=True)
        except Exception as e:
            print(f"Error getting applications by status and country: {e}")
            return []
    
    def get_applications_by_course(self, course):
        """Get applications filtered by course"""
        query = 'SELECT * FROM applications WHERE course = ? ORDER BY submission_date DESC'
        return self.db.execute_query(query, (course,), fetch=True)
    
    def get_recent_applications(self, days=7):
        """Get applications from the last N days"""
        query = '''
        SELECT * FROM applications 
        WHERE submission_date >= datetime('now', '-' || ? || ' days')
        ORDER BY submission_date DESC
        '''
        return self.db.execute_query(query, (days,), fetch=True)
    
    def search_applications(self, search_term):
        """Search applications by name, email, or application ID"""
        query = '''
        SELECT * FROM applications 
        WHERE name LIKE ? OR email LIKE ? OR application_id LIKE ?
        ORDER BY submission_date DESC
        '''
        search_pattern = f"%{search_term}%"
        return self.db.execute_query(query, (search_pattern, search_pattern, search_pattern), fetch=True)
    
    def get_application_statistics(self):
        """Get application statistics"""
        stats = {}
        
        # Total applications
        query = 'SELECT COUNT(*) as total FROM applications'
        result = self.db.execute_query(query, fetch=True)
        stats['total'] = result[0]['total'] if result else 0
        
        # Applications by status
        statuses = ['Pending Review', 'Under Review', 'Approved', 'Rejected', 'Waitlisted']
        for status in statuses:
            query = 'SELECT COUNT(*) as count FROM applications WHERE status = ?'
            result = self.db.execute_query(query, (status,), fetch=True)
            stats[status.lower().replace(' ', '_')] = result[0]['count'] if result else 0
        
        # Applications by course
        query = '''
        SELECT course, COUNT(*) as count 
        FROM applications 
        GROUP BY course 
        ORDER BY count DESC
        '''
        stats['by_course'] = self.db.execute_query(query, fetch=True)
        
        # Applications by country
        query = '''
        SELECT country, COUNT(*) as count 
        FROM applications 
        GROUP BY country 
        ORDER BY count DESC
        '''
        stats['by_country'] = self.db.execute_query(query, fetch=True)
        
        # Recent applications (last 30 days)
        query = '''
        SELECT COUNT(*) as recent 
        FROM applications 
        WHERE submission_date >= datetime('now', '-30 days')
        '''
        result = self.db.execute_query(query, fetch=True)
        stats['recent_30_days'] = result[0]['recent'] if result else 0
        
        return stats
    
    def bulk_update_status(self, application_ids, new_status, reviewed_by, notes=None):
        """Update status for multiple applications"""
        try:
            success_count = 0
            for app_id in application_ids:
                if self.update_application_status(app_id, new_status, reviewed_by, notes):
                    success_count += 1
            
            return success_count, len(application_ids)
            
        except Exception as e:
            print(f"Error in bulk update: {e}")
            return 0, len(application_ids)
    
    def export_applications_data(self, status_filter=None, course_filter=None, country_filter=None):
        """Export applications data for reporting"""
        try:
            base_query = 'SELECT * FROM applications'
            conditions = []
            params = []
            
            if status_filter:
                conditions.append('status = ?')
                params.append(status_filter)
            
            if course_filter:
                conditions.append('course = ?')
                params.append(course_filter)
            
            if country_filter:
                conditions.append('country = ?')
                params.append(country_filter)
            
            if conditions:
                base_query += ' WHERE ' + ' AND '.join(conditions)
            
            base_query += ' ORDER BY submission_date DESC'
            
            return self.db.execute_query(base_query, params, fetch=True)
            
        except Exception as e:
            print(f"Error exporting applications: {e}")
            return []
    
    def delete_application(self, app_id, deleted_by):
        """Delete an application (soft delete by updating status)"""
        try:
            query = '''
            UPDATE applications 
            SET status = 'Deleted', reviewed_by = ?, review_date = ?, 
                notes = COALESCE(notes, '') || ? 
            WHERE application_id = ?
            '''
            
            delete_note = f"\n[DELETED by {deleted_by} on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]"
            
            return self.db.execute_query(query, (deleted_by, datetime.now(), delete_note, app_id))
            
        except Exception as e:
            print(f"Error deleting application: {e}")
            return False
    
    def get_application_timeline(self, app_id):
        """Get timeline of changes for an application"""
        # This would require a separate audit table in a full implementation
        # For now, return basic info
        app = self.get_application_by_id(app_id)
        if not app:
            return []
        
        timeline = [
            {
                'date': app['submission_date'],
                'action': 'Application Submitted',
                'details': f"Application submitted by {app['name']}",
                'by': app['name']
            }
        ]
        
        if app['review_date']:
            timeline.append({
                'date': app['review_date'],
                'action': f"Status Changed to {app['status']}",
                'details': app.get('notes', ''),
                'by': app.get('reviewed_by', 'System')
            })
        
        return timeline