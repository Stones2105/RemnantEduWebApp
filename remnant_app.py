import streamlit as st
import pandas as pd
import json
import os
import hashlib
import uuid
from datetime import datetime, date
from utils.database_manager import DatabaseManager
from utils.auth_manager import AuthManager
from utils.admin_panel import AdminPanel
from utils.application_handler import ApplicationHandler
from utils.testimonial_manager import TestimonialManager
from utils.content_manager import ContentManager

# Configure page
st.set_page_config(
    page_title="Remnant Scholars Educational Consultancy",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize managers
@st.cache_resource
def init_managers():
    db_manager = DatabaseManager()
    auth_manager = AuthManager(db_manager)
    admin_panel = AdminPanel(db_manager)
    app_handler = ApplicationHandler(db_manager)
    testimonial_manager = TestimonialManager(db_manager)
    content_manager = ContentManager(db_manager)
    
    # Initialize database tables
    db_manager.init_database()
    
    return db_manager, auth_manager, admin_panel, app_handler, testimonial_manager, content_manager

db_manager, auth_manager, admin_panel, app_handler, testimonial_manager, content_manager = init_managers()

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user_type' not in st.session_state:
    st.session_state.user_type = None
if 'admin_id' not in st.session_state:
    st.session_state.admin_id = None
if 'is_owner' not in st.session_state:
    st.session_state.is_owner = False

def main():
    # Get content settings
    content_settings = content_manager.get_content_settings()
    
    # Main navigation
    if not st.session_state.logged_in:
        show_public_pages(content_settings)
    else:
        show_admin_dashboard()

def show_public_pages(content_settings):
    # Sidebar navigation for public pages
    with st.sidebar:
        # Notification panel
        st.markdown("### 📢 Notifications")
        with st.container():
            st.info("🎓 New admissions open for 2025 batch!")
            st.success("✅ Fast visa processing available")
            st.warning("📅 Application deadline: March 31, 2025")
        
        st.markdown("---")
        
        page = st.selectbox("Navigate", [
            "🏠 Home",
            "📝 Apply Now", 
            "💬 Testimonials",
            "🎓 Universities",
            "🌍 Countries",
            "📞 Contact Us",
            "🔐 Admin Login"
        ])
    
    if page == "🏠 Home":
        show_home_page(content_settings)
    elif page == "📝 Apply Now":
        show_application_form()
    elif page == "💬 Testimonials":
        show_testimonials_page()
    elif page == "🎓 Universities":
        show_universities_page(content_settings)
    elif page == "🌍 Countries":
        show_countries_page(content_settings)
    elif page == "📞 Contact Us":
        show_contact_page()
    elif page == "🔐 Admin Login":
        show_admin_login()

def show_home_page(content_settings):
    # Hero Section
    st.markdown(f"""
    <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border-radius: 10px; margin-bottom: 2rem;">
        <h1 style="font-size: 3rem; margin-bottom: 1rem;">🎓 Remnant Scholars Educational Consultancy</h1>
        <p style="font-size: 1.5rem; margin-bottom: 2rem;">Your Gateway to Quality Education in India</p>
        <p style="font-size: 1.1rem; margin-bottom: 1rem;">{content_settings.get('mission_statement', 'Empowering students worldwide to achieve their educational dreams in India')}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Statistics Section
    stats = content_manager.get_statistics()
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Students Enrolled", stats.get('students_enrolled', 0))
    with col2:
        st.metric("Partner Universities", stats.get('universities', 0))
    with col3:
        st.metric("Countries Served", stats.get('countries', 0))
    with col4:
        st.metric("Success Rate", f"{stats.get('success_rate', 95)}%")
    
    # Features Section
    st.markdown("## Why Choose Remnant Scholars?")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        ### 🎯 Expert Guidance
        Our experienced consultants provide personalized guidance for your educational journey in India.
        """)
    
    with col2:
        st.markdown("""
        ### 🏛️ Top Universities
        Access to India's premier educational institutions across various fields of study.
        """)
    
    with col3:
        st.markdown("""
        ### 🤝 Complete Support
        From application to accommodation, we support you throughout your educational journey.
        """)
    
    # Vision Section
    st.markdown("## Our Vision")
    st.markdown(f"**{content_settings.get('vision_statement', 'To be the leading educational consultancy connecting international students with quality education opportunities in India.')}**")
    
    # Call to Action
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("Apply Now - Start Your Journey!", type="primary", use_container_width=True):
            st.session_state.page = "Apply Now"
            st.rerun()

def show_application_form():
    st.title("📝 Student Application Form")
    st.markdown("Please fill out all the required information below to begin your application process.")
    
    with st.form("student_application"):
        st.subheader("Personal Information")
        
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Full Name *", placeholder="Enter your full name")
            email = st.text_input("Email ID *", placeholder="your.email@example.com")
            phone = st.text_input("Phone Number *", placeholder="+1234567890")
            whatsapp = st.text_input("WhatsApp Number (Optional)", placeholder="+1234567890")
            country = st.selectbox("Country of Origin *", [
                "", "Afghanistan", "Australia", "Bangladesh", "Canada", "China", "Germany", 
                "Ghana", "Kenya", "Nepal", "Nigeria", "Pakistan", "Sri Lanka", "Uganda", 
                "United Kingdom", "United States", "Other"
            ])
            dob = st.date_input("Date of Birth *", min_value=date(1980, 1, 1), max_value=date(2010, 12, 31))
        
        with col2:
            gender = st.selectbox("Gender *", ["", "Male", "Female", "Other", "Prefer not to say"])
            mother_name = st.text_input("Mother's Name *", placeholder="Enter mother's full name")
            mother_phone = st.text_input("Mother's Phone Number *", placeholder="+1234567890")
            mother_whatsapp = st.text_input("Mother's WhatsApp (Optional)", placeholder="+1234567890")
            father_name = st.text_input("Father's Name *", placeholder="Enter father's full name")
            father_phone = st.text_input("Father's Phone Number *", placeholder="+1234567890")
            father_whatsapp = st.text_input("Father's WhatsApp (Optional)", placeholder="+1234567890")
        
        st.subheader("Academic & Accommodation Information")
        
        col1, col2 = st.columns(2)
        
        with col1:
            hostel_preference = st.radio("Would you prefer to live in hostel? *", ["Yes", "No"])
            academic_performance = st.selectbox("Academic Performance *", [
                "", "Excellent (90-100%)", "Very Good (80-89%)", "Good (70-79%)", 
                "Average (60-69%)", "Below Average (50-59%)"
            ])
        
        with col2:
            course = st.selectbox("Course Desiring to Study *", [
                "", "MBBS", "BDS", "Engineering", "Pharmacy", "Nursing", 
                "Management", "Arts", "Science", "Commerce", "Other"
            ])
            
            if course == "Other":
                other_course = st.text_input("Please specify other course", placeholder="Enter course name")
        
        # Additional Information
        st.subheader("Additional Information")
        additional_info = st.text_area("Any additional information or questions?", 
                                     placeholder="Share any additional details about your educational goals...")
        
        # Terms and Conditions
        agree_terms = st.checkbox("I agree to the terms and conditions and consent to data processing *")
        
        submit_button = st.form_submit_button("Submit Application", type="primary")
        
        if submit_button:
            # Validation
            required_fields = [name, email, phone, country, gender, mother_name, mother_phone, 
                             father_name, father_phone, academic_performance, course]
            
            if not all(required_fields) or not agree_terms:
                st.error("Please fill in all required fields and agree to terms and conditions.")
            elif "@" not in email:
                st.error("Please enter a valid email address.")
            else:
                # Generate application ID
                app_id = f"RS{datetime.now().strftime('%Y%m%d')}{str(uuid.uuid4())[:8].upper()}"
                
                # Prepare application data
                application_data = {
                    'application_id': app_id,
                    'name': name,
                    'email': email,
                    'phone': phone,
                    'whatsapp': whatsapp,
                    'country': country,
                    'dob': dob.isoformat(),
                    'gender': gender,
                    'mother_name': mother_name,
                    'mother_phone': mother_phone,
                    'mother_whatsapp': mother_whatsapp,
                    'father_name': father_name,
                    'father_phone': father_phone,
                    'father_whatsapp': father_whatsapp,
                    'hostel_preference': hostel_preference,
                    'academic_performance': academic_performance,
                    'course': course,
                    'additional_info': additional_info,
                    'submission_date': datetime.now().isoformat(),
                    'status': 'Pending Review'
                }
                
                # Save application
                if app_handler.save_application(application_data):
                    st.success(f"""
                    🎉 Application submitted successfully!
                    
                    **Your Application ID: {app_id}**
                    
                    Please save this ID for future reference. You will receive a confirmation email shortly.
                    Our team will review your application and contact you within 2-3 business days.
                    """)
                else:
                    st.error("There was an error submitting your application. Please try again.")

def show_testimonials_page():
    st.title("💬 Student Testimonials")
    st.markdown("Hear from our successful students about their experiences with Remnant Scholars.")
    
    testimonials = testimonial_manager.get_active_testimonials()
    
    if not testimonials:
        st.info("Testimonials will be added soon. Check back later!")
        return
    
    # Display testimonials in a grid
    for i in range(0, len(testimonials), 2):
        col1, col2 = st.columns(2)
        
        with col1:
            if i < len(testimonials):
                display_testimonial(testimonials[i])
        
        with col2:
            if i + 1 < len(testimonials):
                display_testimonial(testimonials[i + 1])

def display_testimonial(testimonial):
    with st.container():
        st.markdown(f"""
        <div style="padding: 1.5rem; border: 1px solid #ddd; border-radius: 10px; margin-bottom: 1rem; background-color: #f8f9fa;">
            <h4 style="color: #333; margin-bottom: 0.5rem;">"{testimonial['title']}"</h4>
            <p style="font-style: italic; margin-bottom: 1rem;">"{testimonial['content']}"</p>
            <p style="font-weight: bold; color: #666; margin-bottom: 0.25rem;">- {testimonial['student_name']}</p>
            <p style="color: #666; font-size: 0.9rem;">{testimonial['course']} | {testimonial['university']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        if testimonial.get('image_path') and os.path.exists(testimonial['image_path']):
            st.image(testimonial['image_path'], width=300)
        
        if testimonial.get('video_path') and os.path.exists(testimonial['video_path']):
            st.video(testimonial['video_path'])

def show_universities_page(content_settings):
    st.title("🎓 Partner Universities")
    st.markdown("Explore our network of prestigious universities across India.")
    
    universities = content_manager.get_universities()
    
    if not universities:
        st.info("University information will be updated soon!")
        return
    
    for university in universities:
        with st.expander(f"🏛️ {university['name']} - {university['location']}"):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"**Location:** {university['location']}")
                st.markdown(f"**Established:** {university.get('established', 'N/A')}")
                st.markdown(f"**Type:** {university.get('type', 'University')}")
                st.markdown(f"**Description:** {university.get('description', 'No description available.')}")
                
                if university.get('courses'):
                    st.markdown("**Available Courses:**")
                    for course in university['courses'].split(','):
                        st.markdown(f"• {course.strip()}")
            
            with col2:
                if university.get('website'):
                    st.markdown(f"[Official Website]({university['website']})")
                st.markdown(f"**Ranking:** {university.get('ranking', 'N/A')}")

def show_countries_page(content_settings):
    st.title("🌍 Countries We Serve")
    st.markdown("We help students from around the world achieve their educational goals in India.")
    
    countries_data = content_manager.get_countries_served()
    
    if not countries_data:
        default_countries = [
            {"name": "Nigeria", "students": 150, "flag": "🇳🇬"},
            {"name": "Kenya", "students": 120, "flag": "🇰🇪"},
            {"name": "Ghana", "students": 100, "flag": "🇬🇭"},
            {"name": "Uganda", "students": 80, "flag": "🇺🇬"},
            {"name": "Nepal", "students": 200, "flag": "🇳🇵"},
            {"name": "Bangladesh", "students": 180, "flag": "🇧🇩"},
            {"name": "Sri Lanka", "students": 90, "flag": "🇱🇰"},
            {"name": "Afghanistan", "students": 60, "flag": "🇦🇫"}
        ]
        countries_data = default_countries
    
    # Display countries in a grid
    cols = st.columns(4)
    for i, country in enumerate(countries_data):
        with cols[i % 4]:
            st.markdown(f"""
            <div style="text-align: center; padding: 1rem; border: 1px solid #ddd; border-radius: 10px; margin-bottom: 1rem;">
                <div style="font-size: 3rem;">{country.get('flag', '🌍')}</div>
                <h4>{country['name']}</h4>
                <p>{country.get('students', 0)} Students</p>
            </div>
            """, unsafe_allow_html=True)

def show_contact_page():
    st.title("📞 Contact Us")
    st.markdown("Get in touch with our expert consultants for personalized guidance.")
    
    # Get contact details from database
    content_settings = content_manager.get_content_settings()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Contact Information")
        
        email = content_settings.get('company_email', 'info@remnantscholars.com')
        phone = content_settings.get('company_phone', '+91-9876543210')
        whatsapp = content_settings.get('whatsapp_number', phone)
        office_hours = content_settings.get('office_hours', 'Mon-Fri 9AM-6PM')
        address = content_settings.get('company_address', 'Our Office Address')
        website = content_settings.get('website_url', '')
        
        st.markdown(f"""
        **📧 Email:** {email}
        
        **📱 Phone:** {phone}
        
        **💬 WhatsApp:** {whatsapp}
        
        **🏢 Office Hours:** {office_hours}
        
        **📍 Address:** {address}
        """)
        
        if website:
            st.markdown(f"**🌐 Website:** {website}")
        
        st.subheader("Follow Us")
        st.markdown("""
        🔗 LinkedIn: [Remnant Scholars](https://linkedin.com/company/remnantscholars)
        
        📘 Facebook: [Remnant Scholars Consultancy](https://facebook.com/remnantscholars)
        
        📸 Instagram: [@remnantscholars](https://instagram.com/remnantscholars)
        """)
    
    with col2:
        st.subheader("Send us a Message")
        
        with st.form("contact_form"):
            contact_name = st.text_input("Your Name")
            contact_email = st.text_input("Your Email")
            contact_phone = st.text_input("Your Phone")
            subject = st.selectbox("Subject", [
                "General Inquiry",
                "Course Information", 
                "Application Status",
                "Accommodation",
                "Visa Assistance",
                "Other"
            ])
            message = st.text_area("Your Message", height=150)
            
            if st.form_submit_button("Send Message", type="primary"):
                if contact_name and contact_email and message:
                    # In a real application, you would send this to email or save to database
                    st.success("Thank you for your message! We'll get back to you within 24 hours.")
                else:
                    st.error("Please fill in all required fields.")

def show_admin_login():
    st.title("🔐 Admin Login")
    
    # Check how many owners exist
    existing_owners = auth_manager.get_owner_count()
    
    # Create tabs based on owner count
    if existing_owners >= 2:
        # Hide create owner tab if 2 or more owners exist
        tab1, tab2 = st.tabs(["Login", "Password Recovery"])
        show_owner_tab = False
    else:
        tab1, tab2, tab3 = st.tabs(["Login", "Password Recovery", "Create Owner"])
        show_owner_tab = True
    
    with tab1:
        with st.form("admin_login"):
            admin_id = st.text_input("Admin ID", placeholder="Enter your admin ID", value="")
            password = st.text_input("Password", type="password", placeholder="Enter your password", value="")
            
            if st.form_submit_button("Login", type="primary"):
                if admin_id and password:
                    user = auth_manager.authenticate_admin(admin_id, password)
                    if user:
                        st.session_state.logged_in = True
                        st.session_state.admin_id = admin_id
                        st.session_state.user_type = user['role']
                        st.session_state.is_owner = (user['role'] == 'owner')
                        st.success(f"Welcome back, {user['name']}!")
                        st.rerun()
                    else:
                        st.error("Invalid admin ID or password.")
                else:
                    st.error("Please enter both admin ID and password.")
    
    with tab2:
        show_password_recovery()
    
    if show_owner_tab:
        with tab3:
            show_create_owner_form()

def show_create_owner_form():
    st.subheader("Create Owner Account")
    st.markdown("**Note:** This will create the main owner account for the system.")
    
    with st.form("create_owner"):
        owner_name = st.text_input("Owner Name")
        owner_email = st.text_input("Owner Email")
        owner_password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        security_question = st.selectbox("Security Question", [
            "What was your first pet's name?",
            "What city were you born in?",
            "What was your mother's maiden name?",
            "What was the name of your first school?"
        ])
        security_answer = st.text_input("Security Answer")
        
        if st.form_submit_button("Create Owner Account"):
            if not all([owner_name, owner_email, owner_password, confirm_password, security_answer]):
                st.error("Please fill in all fields.")
            elif owner_password != confirm_password:
                st.error("Passwords do not match.")
            elif len(owner_password) < 8:
                st.error("Password must be at least 8 characters long.")
            else:
                result = auth_manager.create_owner_account(owner_name, owner_email, owner_password, security_question, security_answer)
                if result:
                    st.success("Owner account created successfully!")
                    st.info(f"**Your Admin ID:** {result['admin_id']}")
                    st.info(f"**Your Referral ID:** {result['referral_id']}")
                    st.warning("⚠️ **Important:** Please save these credentials safely. Use your Admin ID to login.")
                else:
                    st.error("Error creating owner account. Email may already be in use.")

def show_password_recovery():
    st.subheader("Password Recovery")
    
    with st.form("password_recovery"):
        recovery_admin_id = st.text_input("Admin ID")
        recovery_email = st.text_input("Email Address")
        
        if st.form_submit_button("Send Recovery Link"):
            if recovery_admin_id and recovery_email:
                # In a real application, you would send an actual email
                st.info("If the admin ID and email match our records, a password recovery link will be sent to your email.")
            else:
                st.error("Please enter both admin ID and email address.")

def show_admin_dashboard():
    # Admin sidebar
    with st.sidebar:
        st.markdown(f"### Welcome, Admin!")
        st.markdown(f"**ID:** {st.session_state.admin_id}")
        st.markdown(f"**Role:** {st.session_state.user_type.title()}")
        
        if st.session_state.is_owner:
            admin_page = st.selectbox("Admin Panel", [
                "📊 Dashboard Overview",
                "📝 View Applications", 
                "👥 Manage Admins",
                "💬 Manage Testimonials",
                "🎓 Manage Universities",
                "🌍 Manage Countries",
                "📈 Statistics Management",
                "⚙️ Content Settings",
                "🔐 Change Password"
            ])
        else:
            admin_page = st.selectbox("Admin Panel", [
                "📊 Dashboard Overview",
                "📝 View Applications",
                "💬 Manage Testimonials",
                "🔐 Change Password"
            ])
        
        if st.button("Logout", type="secondary"):
            # Clear session state
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
    
    # Show admin pages
    if admin_page == "📊 Dashboard Overview":
        admin_panel.show_dashboard_overview()
    elif admin_page == "📝 View Applications":
        admin_panel.show_applications()
    elif admin_page == "👥 Manage Admins" and st.session_state.is_owner:
        admin_panel.show_admin_management()
    elif admin_page == "💬 Manage Testimonials":
        admin_panel.show_testimonial_management()
    elif admin_page == "🎓 Manage Universities" and st.session_state.is_owner:
        admin_panel.show_university_management()
    elif admin_page == "🌍 Manage Countries" and st.session_state.is_owner:
        admin_panel.show_countries_management()
    elif admin_page == "📈 Statistics Management" and st.session_state.is_owner:
        admin_panel.show_statistics_management()
    elif admin_page == "⚙️ Content Settings" and st.session_state.is_owner:
        admin_panel.show_content_settings()
    elif admin_page == "🔐 Change Password":
        admin_panel.show_change_password()

if __name__ == "__main__":
    main()