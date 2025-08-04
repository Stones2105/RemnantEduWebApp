import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go

class AdminPanel:
    """Handles all admin panel operations"""
    
    def __init__(self, db_manager):
        self.db = db_manager
    
    def show_dashboard_overview(self):
        """Show admin dashboard overview"""
        st.title("📊 Admin Dashboard Overview")
        
        # Get statistics
        stats = self.db.get_dashboard_stats()
        
        # Top metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Applications", stats.get('total_applications', 0))
        
        with col2:
            st.metric("Pending Review", stats.get('pending_applications', 0), 
                     delta=f"+{stats.get('recent_applications', 0)} this week")
        
        with col3:
            st.metric("Approved", stats.get('approved_applications', 0))
        
        with col4:
            success_rate = 0
            if stats.get('total_applications', 0) > 0:
                success_rate = round((stats.get('approved_applications', 0) / stats.get('total_applications', 1)) * 100, 1)
            st.metric("Success Rate", f"{success_rate}%")
        
        st.markdown("---")
        
        # Recent activity
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Application Trends")
            # Get application data for chart
            from utils.application_handler import ApplicationHandler
            app_handler = ApplicationHandler(self.db)
            apps = app_handler.get_recent_applications(30)
            
            if apps:
                # Create daily application counts
                dates = [datetime.fromisoformat(app['submission_date']).date() for app in apps]
                df = pd.DataFrame({'date': dates})
                daily_counts = df.groupby('date').size().reset_index()
                daily_counts.columns = ['date', 'count']
                
                fig = px.line(daily_counts, x='date', y='count', title="Applications per Day (Last 30 Days)")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No recent applications to display")
        
        with col2:
            st.subheader("🌍 Applications by Country")
            app_stats = app_handler.get_application_statistics()
            country_data = app_stats.get('by_country', [])
            
            if country_data:
                df_country = pd.DataFrame(country_data)
                fig = px.pie(df_country, values='count', names='country', title="Application Distribution")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No country data to display")
        
        # Quick actions
        st.subheader("⚡ Quick Actions")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("📝 View All Applications", use_container_width=True):
                st.session_state.admin_page = "📝 View Applications"
                st.rerun()
        
        with col2:
            if st.button("💬 Manage Testimonials", use_container_width=True):
                st.session_state.admin_page = "💬 Manage Testimonials"
                st.rerun()
        
        with col3:
            if st.session_state.is_owner and st.button("👥 Manage Admins", use_container_width=True):
                st.session_state.admin_page = "👥 Manage Admins"
                st.rerun()
        
        with col4:
            if st.session_state.is_owner and st.button("⚙️ Settings", use_container_width=True):
                st.session_state.admin_page = "⚙️ Content Settings"
                st.rerun()
    
    def show_applications(self):
        """Show applications management"""
        st.title("📝 Student Applications Management")
        
        from utils.application_handler import ApplicationHandler
        app_handler = ApplicationHandler(self.db)
        
        # Filters and search
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            status_filter = st.selectbox("Filter by Status", [
                "All", "Pending Review", "Under Review", "Approved", "Rejected", "Waitlisted"
            ])
        
        with col2:
            # Get all unique countries from applications
            all_countries = app_handler.get_all_countries()
            country_options = ["All Countries"] + all_countries
            country_filter = st.selectbox("Filter by Country", country_options)
        
        with col3:
            search_term = st.text_input("Search", placeholder="Name, email, ID...")
        
        with col4:
            if st.button("🔄 Refresh", use_container_width=True):
                st.rerun()
        
        with col5:
            if st.button("📊 Statistics", use_container_width=True):
                self.show_application_statistics()
                return
        
        # Get applications based on filters
        if search_term:
            applications = app_handler.search_applications(search_term)
        elif status_filter != "All" and country_filter != "All Countries":
            # Filter by both status and country
            applications = app_handler.get_applications_by_status_and_country(status_filter, country_filter)
        elif status_filter != "All":
            applications = app_handler.get_applications_by_status(status_filter)
        elif country_filter != "All Countries":
            applications = app_handler.get_applications_by_country(country_filter)
        else:
            applications = app_handler.get_all_applications()
        
        if not applications:
            st.info("No applications found matching your criteria.")
            return
        
        # Display applications
        st.subheader(f"Applications ({len(applications)} found)")
        
        # Batch actions
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown("**Batch Actions:**")
        with col2:
            selected_apps = st.multiselect("Select applications", 
                                         [app['application_id'] for app in applications],
                                         format_func=lambda x: f"{x} - {next((app['name'] for app in applications if app['application_id'] == x), '')}")
        
        if selected_apps:
            col1, col2, col3 = st.columns(3)
            with col1:
                batch_status = st.selectbox("Change Status To", ["Approved", "Rejected", "Under Review", "Waitlisted"])
            with col2:
                batch_notes = st.text_input("Batch Notes")
            with col3:
                if st.button("Apply to Selected"):
                    success_count, total = app_handler.bulk_update_status(
                        selected_apps, batch_status, st.session_state.admin_id, batch_notes
                    )
                    st.success(f"Updated {success_count}/{total} applications")
                    st.rerun()
        
        # Applications table
        for app in applications:
            with st.expander(f"📋 {app['name']} - {app['application_id']} ({app['status']})"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown(f"**Personal Information:**")
                    st.write(f"📧 Email: {app['email']}")
                    st.write(f"📱 Phone: {app['phone']}")
                    st.write(f"🌍 Country: {app['country']}")
                    st.write(f"🎂 Date of Birth: {app['dob']}")
                    st.write(f"👤 Gender: {app['gender']}")
                    
                    st.markdown(f"**Family Information:**")
                    st.write(f"👩 Mother: {app['mother_name']} ({app['mother_phone']})")
                    st.write(f"👨 Father: {app['father_name']} ({app['father_phone']})")
                
                with col2:
                    st.markdown(f"**Academic Information:**")
                    st.write(f"🎓 Course: {app['course']}")
                    st.write(f"📊 Academic Performance: {app['academic_performance']}")
                    st.write(f"🏠 Hostel Preference: {app['hostel_preference']}")
                    
                    st.markdown(f"**Application Details:**")
                    st.write(f"📅 Submitted: {app['submission_date']}")
                    st.write(f"🔍 Status: **{app['status']}**")
                    if app.get('reviewed_by'):
                        st.write(f"👤 Reviewed by: {app['reviewed_by']}")
                        st.write(f"📅 Review Date: {app['review_date']}")
                
                if app.get('additional_info'):
                    st.markdown(f"**Additional Information:**")
                    st.write(app['additional_info'])
                
                if app.get('notes'):
                    st.markdown(f"**Review Notes:**")
                    st.write(app['notes'])
                
                # Action buttons
                st.markdown("**Actions:**")
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    new_status = st.selectbox(f"Status", 
                                            ["Pending Review", "Under Review", "Approved", "Rejected", "Waitlisted"],
                                            index=["Pending Review", "Under Review", "Approved", "Rejected", "Waitlisted"].index(app['status']),
                                            key=f"status_{app['application_id']}")
                
                with col2:
                    notes = st.text_area("Notes", value=app.get('notes', ''), key=f"notes_{app['application_id']}")
                
                with col3:
                    if st.button("Update", key=f"update_{app['application_id']}"):
                        if app_handler.update_application_status(app['application_id'], new_status, st.session_state.admin_id, notes):
                            st.success("Application updated!")
                            st.rerun()
                        else:
                            st.error("Failed to update application")
                
                with col4:
                    if st.button("Delete", key=f"delete_{app['application_id']}", type="secondary"):
                        if app_handler.delete_application(app['application_id'], st.session_state.admin_id):
                            st.success("Application deleted!")
                            st.rerun()
                        else:
                            st.error("Failed to delete application")
    
    def show_application_statistics(self):
        """Show detailed application statistics"""
        st.subheader("📊 Application Statistics")
        
        from utils.application_handler import ApplicationHandler
        app_handler = ApplicationHandler(self.db)
        stats = app_handler.get_application_statistics()
        
        # Status distribution
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Applications by Status:**")
            status_data = {
                'Pending Review': stats.get('pending_review', 0),
                'Under Review': stats.get('under_review', 0),
                'Approved': stats.get('approved', 0),
                'Rejected': stats.get('rejected', 0),
                'Waitlisted': stats.get('waitlisted', 0)
            }
            
            df_status = pd.DataFrame(list(status_data.items()), columns=['Status', 'Count'])
            fig = px.bar(df_status, x='Status', y='Count', title="Applications by Status")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("**Applications by Course:**")
            course_data = stats.get('by_course', [])
            if course_data:
                df_course = pd.DataFrame(course_data)
                fig = px.pie(df_course, values='count', names='course', title="Applications by Course")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No course data available")
    
    def show_admin_management(self):
        """Show admin management (owner only)"""
        if not st.session_state.is_owner:
            st.error("Access denied. Only the owner can manage admins.")
            return
        
        st.title("👥 Admin Management")
        
        from utils.auth_manager import AuthManager
        auth_manager = AuthManager(self.db)
        
        # Add new admin
        with st.expander("➕ Add New Admin"):
            with st.form("add_admin"):
                admin_name = st.text_input("Admin Name")
                admin_email = st.text_input("Admin Email")
                admin_password = st.text_input("Temporary Password", type="password")
                
                if st.form_submit_button("Create Admin"):
                    if admin_name and admin_email and admin_password:
                        result = auth_manager.create_admin_account(admin_name, admin_email, admin_password, st.session_state.admin_id)
                        if result:
                            st.success(f"Admin created successfully!")
                            st.info(f"Admin ID: **{result['admin_id']}**")
                            st.info(f"Referral ID: **{result['referral_id']}**")
                            st.warning("Please share these credentials securely with the new admin.")
                        else:
                            st.error("Failed to create admin. Email might already exist.")
                    else:
                        st.error("Please fill in all fields.")
        
        # List existing admins
        st.subheader("Current Admins")
        admins = auth_manager.get_all_admins_for_owner()
        
        if not admins:
            st.info("No admins found.")
            return
        
        for admin in admins:
            with st.container():
                col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
                
                with col1:
                    st.write(f"**{admin['name']}** ({admin['role'].title()})")
                    st.write(f"Email: {admin['email']}")
                    st.write(f"Admin ID: {admin['admin_id']}")
                
                with col2:
                    st.write(f"Referral ID: {admin['referral_id']}")
                    st.write(f"Created: {admin['created_at'][:10]}")
                
                with col3:
                    if admin.get('last_login'):
                        st.write(f"Last Login: {admin['last_login'][:10]}")
                    else:
                        st.write("Never logged in")
                    
                    status = "✅ Active" if admin['is_active'] else "❌ Inactive"
                    st.write(f"Status: {status}")
                
                with col4:
                    if admin['role'] != 'owner':
                        if st.button("Deactivate", key=f"deactivate_{admin['admin_id']}", type="secondary"):
                            success, message = auth_manager.deactivate_admin(admin['admin_id'], st.session_state.admin_id)
                            if success:
                                st.success(message)
                                st.rerun()
                            else:
                                st.error(message)
                
                st.markdown("---")
    
    def show_testimonial_management(self):
        """Show testimonial management"""
        st.title("💬 Testimonial Management")
        
        from utils.testimonial_manager import TestimonialManager
        testimonial_manager = TestimonialManager(self.db)
        
        # Add new testimonial
        with st.expander("➕ Add New Testimonial"):
            with st.form("add_testimonial"):
                col1, col2 = st.columns(2)
                
                with col1:
                    title = st.text_input("Testimonial Title")
                    student_name = st.text_input("Student Name")
                    course = st.text_input("Course")
                    university = st.text_input("University")
                    country = st.text_input("Country")
                
                with col2:
                    content = st.text_area("Testimonial Content", height=100)
                    image_file = st.file_uploader("Upload Image (Optional)", type=['jpg', 'jpeg', 'png'])
                    video_file = st.file_uploader("Upload Video (Optional)", type=['mp4', 'avi', 'mov'])
                
                if st.form_submit_button("Add Testimonial"):
                    if title and student_name and content and course:
                        success = testimonial_manager.add_testimonial(
                            title, content, student_name, course, university, country,
                            st.session_state.admin_id, image_file, video_file
                        )
                        if success:
                            st.success("Testimonial added successfully!")
                            st.rerun()
                        else:
                            st.error("Failed to add testimonial.")
                    else:
                        st.error("Please fill in all required fields.")
        
        # List existing testimonials
        st.subheader("Existing Testimonials")
        testimonials = testimonial_manager.get_all_testimonials()
        
        if not testimonials:
            st.info("No testimonials found.")
            return
        
        for testimonial in testimonials:
            with st.expander(f"💬 {testimonial['title']} - {testimonial['student_name']} ({'✅ Active' if testimonial['is_active'] else '❌ Inactive'})"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Student:** {testimonial['student_name']}")
                    st.write(f"**Course:** {testimonial['course']}")
                    st.write(f"**University:** {testimonial['university']}")
                    st.write(f"**Country:** {testimonial['country']}")
                    st.write(f"**Created:** {testimonial['created_at'][:10]}")
                    
                with col2:
                    st.write(f"**Content:** {testimonial['content']}")
                    
                    if testimonial.get('image_path'):
                        st.write("📷 Has Image")
                    if testimonial.get('video_path'):
                        st.write("🎥 Has Video")
                
                # Action buttons
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    if st.button("Toggle Status", key=f"toggle_{testimonial['id']}"):
                        if testimonial_manager.toggle_testimonial_status(testimonial['id']):
                            st.success("Status updated!")
                            st.rerun()
                
                with col2:
                    display_order = st.number_input("Display Order", value=testimonial.get('display_order', 0), key=f"order_{testimonial['id']}")
                    if st.button("Update Order", key=f"update_order_{testimonial['id']}"):
                        if testimonial_manager.update_display_order(testimonial['id'], display_order):
                            st.success("Order updated!")
                            st.rerun()
                
                with col3:
                    if st.button("Edit", key=f"edit_{testimonial['id']}"):
                        # Show edit form (simplified for this example)
                        st.info("Edit functionality would be implemented here")
                
                with col4:
                    if st.button("Delete", key=f"delete_{testimonial['id']}", type="secondary"):
                        if testimonial_manager.delete_testimonial(testimonial['id']):
                            st.success("Testimonial deleted!")
                            st.rerun()
                        else:
                            st.error("Failed to delete testimonial")
    
    def show_university_management(self):
        """Show university management (owner only)"""
        if not st.session_state.is_owner:
            st.error("Access denied. Only the owner can manage universities.")
            return
        
        st.title("🎓 University Management")
        
        from utils.content_manager import ContentManager
        content_manager = ContentManager(self.db)
        
        # Add new university
        with st.expander("➕ Add New University"):
            with st.form("add_university"):
                col1, col2 = st.columns(2)
                
                with col1:
                    name = st.text_input("University Name")
                    location = st.text_input("Location")
                    established = st.text_input("Established Year")
                    university_type = st.selectbox("Type", ["University", "Institute", "College"])
                
                with col2:
                    description = st.text_area("Description")
                    courses = st.text_area("Available Courses (comma-separated)")
                    website = st.text_input("Website URL")
                    ranking = st.text_input("Ranking (optional)")
                
                if st.form_submit_button("Add University"):
                    if name and location:
                        success = content_manager.add_university(
                            name, location, established, university_type, description, courses, website, ranking
                        )
                        if success:
                            st.success("University added successfully!")
                            st.rerun()
                        else:
                            st.error("Failed to add university.")
                    else:
                        st.error("Please fill in required fields (Name and Location).")
        
        # List existing universities
        st.subheader("Existing Universities")
        universities = content_manager.get_universities()
        
        for university in universities:
            with st.expander(f"🏛️ {university['name']} - {university['location']}"):
                col1, col2, col3 = st.columns([2, 2, 1])
                
                with col1:
                    st.write(f"**Location:** {university['location']}")
                    st.write(f"**Established:** {university.get('established', 'N/A')}")
                    st.write(f"**Type:** {university.get('type', 'University')}")
                    if university.get('ranking'):
                        st.write(f"**Ranking:** {university['ranking']}")
                
                with col2:
                    if university.get('description'):
                        st.write(f"**Description:** {university['description']}")
                    if university.get('courses'):
                        st.write(f"**Courses:** {university['courses']}")
                    if university.get('website'):
                        st.write(f"**Website:** {university['website']}")
                
                with col3:
                    if st.button("Edit", key=f"edit_uni_{university['id']}"):
                        st.info("Edit functionality would be implemented here")
                    if st.button("Delete", key=f"delete_uni_{university['id']}", type="secondary"):
                        if content_manager.delete_university(university['id']):
                            st.success("University deleted!")
                            st.rerun()
    
    def show_countries_management(self):
        """Show countries management (owner only)"""
        if not st.session_state.is_owner:
            st.error("Access denied. Only the owner can manage countries.")
            return
        
        st.title("🌍 Countries Management")
        
        from utils.content_manager import ContentManager
        content_manager = ContentManager(self.db)
        
        # Add new country
        with st.expander("➕ Add New Country"):
            with st.form("add_country"):
                col1, col2 = st.columns(2)
                
                with col1:
                    name = st.text_input("Country Name")
                    flag_emoji = st.text_input("Flag Emoji", placeholder="🇺🇸")
                
                with col2:
                    students_count = st.number_input("Number of Students", min_value=0, value=0)
                
                if st.form_submit_button("Add Country"):
                    if name:
                        success = content_manager.add_country(name, flag_emoji, students_count)
                        if success:
                            st.success("Country added successfully!")
                            st.rerun()
                        else:
                            st.error("Failed to add country.")
                    else:
                        st.error("Please enter country name.")
        
        # List existing countries
        st.subheader("Countries We Serve")
        countries = content_manager.get_countries_served()
        
        for country in countries:
            col1, col2, col3, col4 = st.columns([1, 2, 1, 2])
            
            with col1:
                st.write(f"{country.get('flag_emoji', '🌍')}")
            
            with col2:
                st.write(f"**{country['name']}**")
            
            with col3:
                st.write(f"{country['students_count']} students")
            
            with col4:
                if st.button("Edit", key=f"edit_country_{country['id']}"):
                    st.info("Edit functionality would be implemented here")
                if st.button("Delete", key=f"delete_country_{country['id']}", type="secondary"):
                    if content_manager.delete_country(country['id']):
                        st.success("Country deleted!")
                        st.rerun()
    
    def show_statistics_management(self):
        """Show statistics management (owner only)"""
        if not st.session_state.is_owner:
            st.error("Access denied. Only the owner can manage statistics.")
            return
        
        st.title("📈 Statistics Management")
        
        from utils.content_manager import ContentManager
        content_manager = ContentManager(self.db)
        
        st.subheader("Update Website Statistics")
        
        current_stats = content_manager.get_statistics()
        
        with st.form("update_stats"):
            col1, col2 = st.columns(2)
            
            with col1:
                students_enrolled = st.number_input("Students Enrolled", 
                                                  value=current_stats.get('students_enrolled', 0))
                universities = st.number_input("Partner Universities", 
                                             value=current_stats.get('universities', 0))
            
            with col2:
                countries = st.number_input("Countries Served", 
                                          value=current_stats.get('countries', 0))
                success_rate = st.number_input("Success Rate (%)", 
                                             value=current_stats.get('success_rate', 95),
                                             min_value=0, max_value=100)
            
            if st.form_submit_button("Update Statistics"):
                # Update all statistics
                stats_to_update = {
                    'students_enrolled': students_enrolled,
                    'universities': universities,
                    'countries': countries,
                    'success_rate': success_rate
                }
                
                success_count = 0
                for key, value in stats_to_update.items():
                    if content_manager.update_statistic(key, value, st.session_state.admin_id):
                        success_count += 1
                
                if success_count == len(stats_to_update):
                    st.success("All statistics updated successfully!")
                    st.rerun()
                else:
                    st.warning(f"Updated {success_count}/{len(stats_to_update)} statistics")
    
    def show_content_settings(self):
        """Show content settings management (owner only)"""
        if not st.session_state.is_owner:
            st.error("Access denied. Only the owner can manage content settings.")
            return
        
        st.title("⚙️ Content Settings")
        
        from utils.content_manager import ContentManager
        content_manager = ContentManager(self.db)
        
        current_settings = content_manager.get_content_settings()
        
        with st.form("update_content"):
            st.subheader("Mission and Vision")
            mission = st.text_area("Mission Statement", 
                                  value=current_settings.get('mission_statement', ''),
                                  height=100)
            vision = st.text_area("Vision Statement", 
                                value=current_settings.get('vision_statement', ''),
                                height=100)
            
            st.subheader("Contact Information")
            col1, col2 = st.columns(2)
            
            with col1:
                company_email = st.text_input("Company Email", 
                                            value=current_settings.get('company_email', ''))
                company_phone = st.text_input("Company Phone", 
                                            value=current_settings.get('company_phone', ''))
                whatsapp_number = st.text_input("WhatsApp Number", 
                                              value=current_settings.get('whatsapp_number', ''))
            
            with col2:
                company_address = st.text_area("Company Address", 
                                             value=current_settings.get('company_address', ''))
                office_hours = st.text_input("Office Hours", 
                                           value=current_settings.get('office_hours', 'Mon-Fri 9AM-6PM'))
                website_url = st.text_input("Website URL", 
                                          value=current_settings.get('website_url', ''))
            
            if st.form_submit_button("Update Content Settings"):
                settings_to_update = {
                    'mission_statement': mission,
                    'vision_statement': vision,
                    'company_email': company_email,
                    'company_phone': company_phone,
                    'company_address': company_address,
                    'whatsapp_number': whatsapp_number,
                    'office_hours': office_hours,
                    'website_url': website_url
                }
                
                success_count = 0
                for key, value in settings_to_update.items():
                    if content_manager.update_content_setting(key, value, st.session_state.admin_id):
                        success_count += 1
                
                if success_count == len(settings_to_update):
                    st.success("All settings updated successfully!")
                    st.rerun()
                else:
                    st.warning(f"Updated {success_count}/{len(settings_to_update)} settings")
    
    def show_change_password(self):
        """Show change password form"""
        st.title("🔐 Change Password")
        
        from utils.auth_manager import AuthManager
        auth_manager = AuthManager(self.db)
        
        with st.form("change_password"):
            current_password = st.text_input("Current Password", type="password")
            new_password = st.text_input("New Password", type="password")
            confirm_password = st.text_input("Confirm New Password", type="password")
            
            if st.form_submit_button("Change Password"):
                if not all([current_password, new_password, confirm_password]):
                    st.error("Please fill in all fields.")
                elif new_password != confirm_password:
                    st.error("New passwords do not match.")
                elif len(new_password) < 8:
                    st.error("New password must be at least 8 characters long.")
                else:
                    success, message = auth_manager.change_password(
                        st.session_state.admin_id, current_password, new_password
                    )
                    if success:
                        st.success(message)
                    else:
                        st.error(message)