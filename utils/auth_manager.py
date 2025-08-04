import uuid
import hashlib
from datetime import datetime
import streamlit as st

class AuthManager:
    """Manages authentication and authorization for the system"""
    
    def __init__(self, db_manager):
        self.db = db_manager
    
    def owner_exists(self):
        """Check if owner account exists"""
        try:
            existing_owner = self.db.execute_query(
                'SELECT * FROM admins WHERE role = "owner"', 
                fetch=True
            )
            return len(existing_owner) > 0 if existing_owner else False
        except Exception as e:
            print(f"Error checking owner existence: {e}")
            return False
    
    def get_owner_count(self):
        """Get the number of existing owners"""
        try:
            existing_owners = self.db.execute_query(
                'SELECT COUNT(*) as count FROM admins WHERE role = "owner"', 
                fetch=True
            )
            return existing_owners[0]['count'] if existing_owners else 0
        except Exception as e:
            print(f"Error getting owner count: {e}")
            return 0
    
    def generate_admin_id(self):
        """Generate unique admin ID"""
        return f"ADM{datetime.now().strftime('%Y%m')}{str(uuid.uuid4())[:6].upper()}"
    
    def generate_referral_id(self):
        """Generate unique referral ID"""
        return f"REF{str(uuid.uuid4())[:8].upper()}"
    
    def create_owner_account(self, name, email, password, security_question, security_answer):
        """Create an owner account (multiple owners allowed)"""
        try:
            # Check if email already exists
            existing_email = self.db.execute_query(
                'SELECT * FROM admins WHERE email = ?', 
                (email,),
                fetch=True
            )
            
            if existing_email:
                return None  # Email already exists
            
            admin_id = self.generate_admin_id()
            referral_id = self.generate_referral_id()
            password_hash = self.db.hash_password(password)
            security_answer_hash = self.db.hash_password(security_answer.lower().strip())
            
            query = '''
            INSERT INTO admins (admin_id, name, email, password_hash, role, referral_id, 
                              security_question, security_answer_hash, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
            
            success = self.db.execute_query(query, (
                admin_id, name, email, password_hash, 'owner', referral_id,
                security_question, security_answer_hash, datetime.now()
            ))
            
            if success:
                return {'admin_id': admin_id, 'referral_id': referral_id}
            return None
            
        except Exception as e:
            print(f"Error creating owner account: {e}")
            return False
    
    def create_admin_account(self, name, email, password, created_by):
        """Create a new admin account (only owner can do this)"""
        try:
            admin_id = self.generate_admin_id()
            referral_id = self.generate_referral_id()
            password_hash = self.db.hash_password(password)
            
            query = '''
            INSERT INTO admins (admin_id, name, email, password_hash, role, referral_id, 
                              created_at, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            '''
            
            success = self.db.execute_query(query, (
                admin_id, name, email, password_hash, 'admin', referral_id,
                datetime.now(), created_by
            ))
            
            if success:
                return {'admin_id': admin_id, 'referral_id': referral_id}
            return None
            
        except Exception as e:
            print(f"Error creating admin account: {e}")
            return None
    
    def authenticate_admin(self, admin_id, password):
        """Authenticate admin login"""
        try:
            admin = self.db.get_admin_by_id(admin_id)
            
            if admin and self.db.verify_password(password, admin['password_hash']):
                # Update last login
                self.db.update_admin_login(admin_id)
                return admin
            
            return None
            
        except Exception as e:
            print(f"Authentication error: {e}")
            return None
    
    def change_password(self, admin_id, current_password, new_password):
        """Change admin password"""
        try:
            admin = self.db.get_admin_by_id(admin_id)
            
            if not admin:
                return False, "Admin not found"
            
            if not self.db.verify_password(current_password, admin['password_hash']):
                return False, "Current password is incorrect"
            
            if len(new_password) < 8:
                return False, "New password must be at least 8 characters long"
            
            new_password_hash = self.db.hash_password(new_password)
            success = self.db.change_admin_password(admin_id, new_password_hash)
            
            return success, "Password changed successfully" if success else "Error changing password"
            
        except Exception as e:
            print(f"Error changing password: {e}")
            return False, "Error changing password"
    
    def verify_security_answer(self, admin_id, security_answer):
        """Verify security question answer for password recovery"""
        try:
            admin = self.db.get_admin_by_id(admin_id)
            
            if admin and admin['security_answer_hash']:
                answer_hash = self.db.hash_password(security_answer.lower().strip())
                return answer_hash == admin['security_answer_hash']
            
            return False
            
        except Exception as e:
            print(f"Error verifying security answer: {e}")
            return False
    
    def reset_password_with_security(self, admin_id, security_answer, new_password):
        """Reset password using security question"""
        try:
            if not self.verify_security_answer(admin_id, security_answer):
                return False, "Security answer is incorrect"
            
            if len(new_password) < 8:
                return False, "New password must be at least 8 characters long"
            
            new_password_hash = self.db.hash_password(new_password)
            success = self.db.change_admin_password(admin_id, new_password_hash)
            
            return success, "Password reset successfully" if success else "Error resetting password"
            
        except Exception as e:
            print(f"Error resetting password: {e}")
            return False, "Error resetting password"
    
    def get_admin_permissions(self, admin_id):
        """Get admin permissions based on role"""
        admin = self.db.get_admin_by_id(admin_id)
        
        if not admin:
            return {}
        
        if admin['role'] == 'owner':
            return {
                'view_applications': True,
                'manage_applications': True,
                'manage_admins': True,
                'manage_content': True,
                'manage_testimonials': True,
                'manage_universities': True,
                'manage_statistics': True,
                'system_settings': True
            }
        else:  # regular admin
            return {
                'view_applications': True,
                'manage_applications': True,
                'manage_admins': False,
                'manage_content': False,
                'manage_testimonials': True,
                'manage_universities': False,
                'manage_statistics': False,
                'system_settings': False
            }
    
    def require_permission(self, permission):
        """Decorator to check if current user has required permission"""
        def decorator(func):
            def wrapper(*args, **kwargs):
                if not st.session_state.get('logged_in'):
                    st.error("Please login to access this feature.")
                    return
                
                admin_id = st.session_state.get('admin_id')
                permissions = self.get_admin_permissions(admin_id)
                
                if not permissions.get(permission, False):
                    st.error("You don't have permission to access this feature.")
                    return
                
                return func(*args, **kwargs)
            return wrapper
        return decorator
    
    def is_owner(self, admin_id):
        """Check if admin is owner"""
        admin = self.db.get_admin_by_id(admin_id)
        return admin and admin['role'] == 'owner'
    
    def get_admin_info(self, admin_id):
        """Get admin information"""
        return self.db.get_admin_by_id(admin_id)
    
    def get_all_admins_for_owner(self):
        """Get all admins (only for owner)"""
        return self.db.get_all_admins()
    
    def deactivate_admin(self, admin_id, deactivated_by):
        """Deactivate admin account (only owner can do this)"""
        try:
            # Don't allow deactivating owner
            admin = self.db.get_admin_by_id(admin_id)
            if admin and admin['role'] == 'owner':
                return False, "Cannot deactivate owner account"
            
            success = self.db.deactivate_admin(admin_id)
            return success, "Admin account deactivated" if success else "Error deactivating admin"
            
        except Exception as e:
            print(f"Error deactivating admin: {e}")
            return False, "Error deactivating admin"