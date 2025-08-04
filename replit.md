# Remnant Scholars Educational Consultancy Website

## Overview

A comprehensive educational consultancy website built with Streamlit for Remnant Scholars, designed to help international students enroll in universities in India. The platform features a complete student application system, robust admin management panel, testimonial management, and content management capabilities with strong security features.

## User Preferences

Preferred communication style: Simple, everyday language.

## Recent Changes (August 2025)

- Completely rebuilt the project from analytics platform to educational consultancy website
- Implemented secure admin authentication system with owner/admin roles
- Created comprehensive student application form with 13+ required fields
- Built admin panel with application management, testimonial management, and content control
- Added database system with SQLite for data persistence
- Implemented file upload system for testimonials (images and videos)
- Created university and country management systems
- Added statistics management for website metrics

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit-based web application with multi-page navigation
- **Layout**: Wide layout with expandable sidebar for public and admin sections
- **State Management**: Session state management for authentication, user roles, and form data
- **UI Components**: 
  - Public pages: Home, Application Form, Testimonials, Universities, Countries, Contact
  - Admin panel: Dashboard, Applications Management, Admin Management, Content Management

### Backend Architecture
- **Modular Design**: Utility-based architecture with specialized manager classes
- **Core Components**:
  - `DatabaseManager`: Handles all database operations and table management
  - `AuthManager`: Manages authentication, authorization, and user accounts
  - `ApplicationHandler`: Processes student applications and status updates
  - `TestimonialManager`: Manages testimonials with file upload capabilities
  - `ContentManager`: Handles website content, universities, and countries data
  - `AdminPanel`: Provides comprehensive admin interface and controls

### Authentication & Security
- **Multi-Role System**: Owner and Admin roles with different permission levels
- **Secure Login**: Admin ID + password authentication with session management
- **Password Security**: SHA-256 hashing for password storage
- **Account Recovery**: Security question-based password recovery system
- **Auto-Generated IDs**: Unique admin IDs and referral IDs for each admin account

### Student Application System
- **Comprehensive Form**: 13+ required fields including personal, family, and academic information
- **Application Tracking**: Unique application IDs with status tracking (Pending, Under Review, Approved, Rejected, Waitlisted)
- **Bulk Operations**: Batch status updates and application management
- **Search & Filter**: Advanced filtering by status, country, course, etc.

### Content Management System
- **Dynamic Content**: Owner can modify mission statement, vision, and company information
- **University Management**: Add/edit/delete partner universities with course listings
- **Country Management**: Manage countries served with student counts and flag emojis
- **Statistics Control**: Real-time updates to website statistics (students enrolled, success rate, etc.)

### File Management
- **Testimonial Media**: Upload and manage images and videos for testimonials
- **Secure Storage**: Local file system with unique filename generation
- **File Cleanup**: Automated orphaned file detection and cleanup

### Data Persistence
- **SQLite Database**: Comprehensive database with 7 main tables
  - `admins`: User accounts and authentication data
  - `applications`: Student application records
  - `testimonials`: Student testimonials with media files
  - `universities`: Partner university information
  - `countries_served`: Countries and student statistics
  - `content_settings`: Website content and configuration
  - `statistics`: Dynamic website metrics

## External Dependencies

### Core Libraries
- **Streamlit**: Web application framework for the user interface and admin panel
- **Pandas**: Data manipulation and analysis for application statistics
- **Plotly**: Interactive visualization library for admin dashboard charts

### Database & Storage
- **SQLite3**: Built-in database for data persistence (no external setup required)
- **Standard Libraries**: os, json, datetime, hashlib, uuid for file operations and security

### Security & Authentication
- **Hashlib**: SHA-256 password hashing for secure authentication
- **UUID**: Unique identifier generation for admin IDs and referral codes

### File Processing
- **File Upload**: Streamlit's native file upload for testimonial images and videos
- **File Management**: Local storage with automated cleanup capabilities

## Key Features

### Public Website Features
1. **Professional Home Page**: Hero section with mission/vision, statistics, and call-to-action
2. **Student Application Form**: Comprehensive 13-field application with validation
3. **Testimonials Gallery**: Student success stories with images and videos
4. **University Showcase**: Partner universities with course information
5. **Countries Served**: Global reach visualization with student counts
6. **Contact Information**: Complete contact details and inquiry form

### Admin Panel Features
1. **Dashboard Overview**: Real-time statistics and application trends
2. **Application Management**: View, filter, update, and manage student applications
3. **Admin Management**: Create/deactivate admin accounts (owner only)
4. **Testimonial Management**: Upload, edit, and manage student testimonials
5. **Content Management**: Update website content, universities, and statistics
6. **Security Features**: Password change, account recovery, role-based permissions

### Security Features
- **Role-Based Access**: Owner vs Admin permission levels
- **Secure Authentication**: Hashed passwords with session management
- **Account Recovery**: Security question-based password reset
- **Data Protection**: Input validation and secure file handling
- **Auto-Generated Credentials**: Unique admin and referral IDs