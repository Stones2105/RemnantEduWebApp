import os
import uuid
from datetime import datetime
import shutil

class TestimonialManager:
    """Manages testimonials for the educational consultancy"""
    
    def __init__(self, db_manager):
        self.db = db_manager
        self.upload_dir = "uploaded_files"
        self.ensure_upload_directory()
    
    def ensure_upload_directory(self):
        """Create upload directory if it doesn't exist"""
        if not os.path.exists(self.upload_dir):
            os.makedirs(self.upload_dir)
    
    def get_active_testimonials(self):
        """Get all active testimonials ordered by display order"""
        query = '''
        SELECT * FROM testimonials 
        WHERE is_active = 1 
        ORDER BY display_order ASC, created_at DESC
        '''
        return self.db.execute_query(query, fetch=True)
    
    def get_all_testimonials(self):
        """Get all testimonials (for admin view)"""
        query = '''
        SELECT * FROM testimonials 
        ORDER BY created_at DESC
        '''
        return self.db.execute_query(query, fetch=True)
    
    def add_testimonial(self, title, content, student_name, course, university, country, 
                       created_by, image_file=None, video_file=None):
        """Add a new testimonial"""
        try:
            image_path = None
            video_path = None
            
            # Handle file uploads
            if image_file:
                image_path = self._save_uploaded_file(image_file, 'image')
            
            if video_file:
                video_path = self._save_uploaded_file(video_file, 'video')
            
            query = '''
            INSERT INTO testimonials (
                title, content, student_name, course, university, country,
                image_path, video_path, created_by, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
            
            success = self.db.execute_query(query, (
                title, content, student_name, course, university, country,
                image_path, video_path, created_by, datetime.now()
            ))
            
            return success
            
        except Exception as e:
            print(f"Error adding testimonial: {e}")
            return False
    
    def _save_uploaded_file(self, uploaded_file, file_type):
        """Save uploaded file and return path"""
        try:
            # Generate unique filename
            file_extension = uploaded_file.name.split('.')[-1].lower()
            unique_filename = f"{file_type}_{uuid.uuid4().hex[:8]}.{file_extension}"
            file_path = os.path.join(self.upload_dir, unique_filename)
            
            # Save file
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            return file_path
            
        except Exception as e:
            print(f"Error saving file: {e}")
            return None
    
    def update_testimonial(self, testimonial_id, title, content, student_name, 
                          course, university, country, image_file=None, video_file=None):
        """Update an existing testimonial"""
        try:
            # Get current testimonial
            current = self.get_testimonial_by_id(testimonial_id)
            if not current:
                return False
            
            image_path = current.get('image_path')
            video_path = current.get('video_path')
            
            # Handle new file uploads
            if image_file:
                # Delete old image if exists
                if image_path and os.path.exists(image_path):
                    os.remove(image_path)
                image_path = self._save_uploaded_file(image_file, 'image')
            
            if video_file:
                # Delete old video if exists
                if video_path and os.path.exists(video_path):
                    os.remove(video_path)
                video_path = self._save_uploaded_file(video_file, 'video')
            
            query = '''
            UPDATE testimonials 
            SET title = ?, content = ?, student_name = ?, course = ?, 
                university = ?, country = ?, image_path = ?, video_path = ?
            WHERE id = ?
            '''
            
            success = self.db.execute_query(query, (
                title, content, student_name, course, university, country,
                image_path, video_path, testimonial_id
            ))
            
            return success
            
        except Exception as e:
            print(f"Error updating testimonial: {e}")
            return False
    
    def get_testimonial_by_id(self, testimonial_id):
        """Get testimonial by ID"""
        query = 'SELECT * FROM testimonials WHERE id = ?'
        result = self.db.execute_query(query, (testimonial_id,), fetch=True)
        return result[0] if result else None
    
    def delete_testimonial(self, testimonial_id):
        """Delete a testimonial"""
        try:
            # Get testimonial to delete associated files
            testimonial = self.get_testimonial_by_id(testimonial_id)
            if not testimonial:
                return False
            
            # Delete associated files
            if testimonial.get('image_path') and os.path.exists(testimonial['image_path']):
                os.remove(testimonial['image_path'])
            
            if testimonial.get('video_path') and os.path.exists(testimonial['video_path']):
                os.remove(testimonial['video_path'])
            
            # Delete from database
            query = 'DELETE FROM testimonials WHERE id = ?'
            return self.db.execute_query(query, (testimonial_id,))
            
        except Exception as e:
            print(f"Error deleting testimonial: {e}")
            return False
    
    def toggle_testimonial_status(self, testimonial_id):
        """Toggle active status of a testimonial"""
        try:
            testimonial = self.get_testimonial_by_id(testimonial_id)
            if not testimonial:
                return False
            
            new_status = 0 if testimonial['is_active'] else 1
            
            query = 'UPDATE testimonials SET is_active = ? WHERE id = ?'
            return self.db.execute_query(query, (new_status, testimonial_id))
            
        except Exception as e:
            print(f"Error toggling testimonial status: {e}")
            return False
    
    def update_display_order(self, testimonial_id, display_order):
        """Update display order of testimonial"""
        try:
            query = 'UPDATE testimonials SET display_order = ? WHERE id = ?'
            return self.db.execute_query(query, (display_order, testimonial_id))
            
        except Exception as e:
            print(f"Error updating display order: {e}")
            return False
    
    def search_testimonials(self, search_term):
        """Search testimonials by student name, course, or university"""
        query = '''
        SELECT * FROM testimonials 
        WHERE student_name LIKE ? OR course LIKE ? OR university LIKE ? OR title LIKE ?
        ORDER BY created_at DESC
        '''
        search_pattern = f"%{search_term}%"
        return self.db.execute_query(query, (search_pattern, search_pattern, search_pattern, search_pattern), fetch=True)
    
    def get_testimonials_by_course(self, course):
        """Get testimonials filtered by course"""
        query = 'SELECT * FROM testimonials WHERE course = ? AND is_active = 1 ORDER BY display_order ASC'
        return self.db.execute_query(query, (course,), fetch=True)
    
    def get_testimonials_by_university(self, university):
        """Get testimonials filtered by university"""
        query = 'SELECT * FROM testimonials WHERE university = ? AND is_active = 1 ORDER BY display_order ASC'
        return self.db.execute_query(query, (university,), fetch=True)
    
    def get_testimonial_statistics(self):
        """Get testimonial statistics"""
        stats = {}
        
        # Total testimonials
        query = 'SELECT COUNT(*) as total FROM testimonials'
        result = self.db.execute_query(query, fetch=True)
        stats['total'] = result[0]['total'] if result else 0
        
        # Active testimonials
        query = 'SELECT COUNT(*) as active FROM testimonials WHERE is_active = 1'
        result = self.db.execute_query(query, fetch=True)
        stats['active'] = result[0]['active'] if result else 0
        
        # Testimonials with images
        query = 'SELECT COUNT(*) as with_images FROM testimonials WHERE image_path IS NOT NULL AND image_path != ""'
        result = self.db.execute_query(query, fetch=True)
        stats['with_images'] = result[0]['with_images'] if result else 0
        
        # Testimonials with videos
        query = 'SELECT COUNT(*) as with_videos FROM testimonials WHERE video_path IS NOT NULL AND video_path != ""'
        result = self.db.execute_query(query, fetch=True)
        stats['with_videos'] = result[0]['with_videos'] if result else 0
        
        # By course
        query = '''
        SELECT course, COUNT(*) as count 
        FROM testimonials 
        WHERE is_active = 1 
        GROUP BY course 
        ORDER BY count DESC
        '''
        stats['by_course'] = self.db.execute_query(query, fetch=True)
        
        return stats
    
    def bulk_delete_testimonials(self, testimonial_ids):
        """Delete multiple testimonials"""
        try:
            success_count = 0
            for testimonial_id in testimonial_ids:
                if self.delete_testimonial(testimonial_id):
                    success_count += 1
            
            return success_count, len(testimonial_ids)
            
        except Exception as e:
            print(f"Error in bulk delete: {e}")
            return 0, len(testimonial_ids)
    
    def cleanup_orphaned_files(self):
        """Clean up files that are not referenced in database"""
        try:
            # Get all file paths from database
            query = 'SELECT image_path, video_path FROM testimonials WHERE image_path IS NOT NULL OR video_path IS NOT NULL'
            db_files = self.db.execute_query(query, fetch=True)
            
            referenced_files = set()
            for record in db_files:
                if record['image_path']:
                    referenced_files.add(record['image_path'])
                if record['video_path']:
                    referenced_files.add(record['video_path'])
            
            # Get all files in upload directory
            if os.path.exists(self.upload_dir):
                all_files = set()
                for filename in os.listdir(self.upload_dir):
                    file_path = os.path.join(self.upload_dir, filename)
                    all_files.add(file_path)
                
                # Delete orphaned files
                orphaned_files = all_files - referenced_files
                deleted_count = 0
                for file_path in orphaned_files:
                    try:
                        os.remove(file_path)
                        deleted_count += 1
                    except:
                        pass
                
                return deleted_count
            
            return 0
            
        except Exception as e:
            print(f"Error cleaning up files: {e}")
            return 0