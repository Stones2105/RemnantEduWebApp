import streamlit as st
import pandas as pd
import json
from utils.data_handler import DataHandler
from utils.chart_builder import ChartBuilder
from utils.ai_chatbot import AIChatbot
from utils.dashboard_manager import DashboardManager
from utils.export_handler import ExportHandler

# Configure page
st.set_page_config(
    page_title="Analytics Dashboard Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'uploaded_data' not in st.session_state:
    st.session_state.uploaded_data = None
if 'dashboard_config' not in st.session_state:
    st.session_state.dashboard_config = {'charts': []}
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

# Initialize utility classes
data_handler = DataHandler()
chart_builder = ChartBuilder()
ai_chatbot = AIChatbot()
dashboard_manager = DashboardManager()
export_handler = ExportHandler()

def main():
    st.title("📊 Analytics Dashboard Platform")
    st.markdown("Build custom dashboards and chat with your data using AI")
    
    # Sidebar for navigation
    with st.sidebar:
        st.header("Navigation")
        page = st.selectbox("Choose a page:", [
            "📁 Data Upload",
            "📊 Dashboard Builder", 
            "🤖 AI Chat",
            "💾 Save/Load Dashboards",
            "📤 Export Reports"
        ])
    
    # Main content based on selected page
    if page == "📁 Data Upload":
        data_upload_page()
    elif page == "📊 Dashboard Builder":
        dashboard_builder_page()
    elif page == "🤖 AI Chat":
        ai_chat_page()
    elif page == "💾 Save/Load Dashboards":
        save_load_page()
    elif page == "📤 Export Reports":
        export_page()

def data_upload_page():
    st.header("📁 Data Upload")
    
    uploaded_file = st.file_uploader(
        "Choose a CSV or Excel file",
        type=['csv', 'xlsx', 'xls'],
        help="Upload your data file to get started with analysis"
    )
    
    if uploaded_file is not None:
        try:
            # Process the uploaded file
            df = data_handler.load_file(uploaded_file)
            st.session_state.uploaded_data = df
            
            st.success(f"✅ File uploaded successfully! Shape: {df.shape}")
            
            # Display data preview
            st.subheader("Data Preview")
            st.dataframe(df.head(100), use_container_width=True)
            
            # Display data info
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Dataset Info")
                st.write(f"**Rows:** {len(df)}")
                st.write(f"**Columns:** {len(df.columns)}")
                st.write(f"**Memory Usage:** {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
            
            with col2:
                st.subheader("Column Types")
                column_info = pd.DataFrame({
                    'Column': df.columns,
                    'Type': df.dtypes.astype(str),
                    'Non-Null': df.count(),
                    'Null Count': df.isnull().sum()
                })
                st.dataframe(column_info, use_container_width=True)
                
        except Exception as e:
            st.error(f"❌ Error processing file: {str(e)}")
    
    else:
        st.info("👆 Please upload a CSV or Excel file to get started")

def dashboard_builder_page():
    st.header("📊 Dashboard Builder")
    
    if st.session_state.uploaded_data is None:
        st.warning("⚠️ Please upload data first in the Data Upload page")
        return
    
    df = st.session_state.uploaded_data
    
    # Chart configuration section
    st.subheader("Add New Chart")
    
    col1, col2 = st.columns(2)
    
    with col1:
        chart_type = st.selectbox(
            "Chart Type",
            ["Bar Chart", "Line Chart", "Pie Chart", "Scatter Plot", "Histogram", "Box Plot"]
        )
        
        # Column selection based on chart type
        numeric_columns = df.select_dtypes(include=['number']).columns.tolist()
        categorical_columns = df.select_dtypes(include=['object', 'category']).columns.tolist()
        all_columns = df.columns.tolist()
        
        if chart_type in ["Bar Chart", "Line Chart"]:
            x_column = st.selectbox("X-axis", all_columns)
            y_column = st.selectbox("Y-axis", numeric_columns)
            color_column = st.selectbox("Color By (optional)", [None] + categorical_columns)
        elif chart_type == "Pie Chart":
            x_column = st.selectbox("Categories", categorical_columns)
            y_column = st.selectbox("Values", numeric_columns)
            color_column = None
        elif chart_type == "Scatter Plot":
            x_column = st.selectbox("X-axis", numeric_columns)
            y_column = st.selectbox("Y-axis", numeric_columns)
            color_column = st.selectbox("Color By (optional)", [None] + categorical_columns)
        elif chart_type == "Histogram":
            x_column = st.selectbox("Column", numeric_columns)
            y_column = None
            color_column = None
        elif chart_type == "Box Plot":
            x_column = st.selectbox("Category", categorical_columns)
            y_column = st.selectbox("Values", numeric_columns)
            color_column = None
    
    with col2:
        chart_title = st.text_input("Chart Title", f"{chart_type} - {x_column}")
        
        # Filtering options
        st.subheader("Filters")
        filters = {}
        
        for col in categorical_columns[:3]:  # Limit to 3 filters for UI space
            unique_values = df[col].dropna().unique()
            if len(unique_values) <= 20:  # Only show filter if reasonable number of options
                selected_values = st.multiselect(
                    f"Filter by {col}",
                    options=unique_values,
                    default=unique_values.tolist()
                )
                if len(selected_values) < len(unique_values):
                    filters[col] = selected_values
    
    # Add chart button
    if st.button("Add Chart to Dashboard", type="primary"):
        chart_config = {
            'type': chart_type,
            'x_column': x_column,
            'y_column': y_column,
            'color_column': color_column,
            'title': chart_title,
            'filters': filters
        }
        
        st.session_state.dashboard_config['charts'].append(chart_config)
        st.success("✅ Chart added to dashboard!")
        st.rerun()
    
    # Display current dashboard
    st.subheader("Current Dashboard")
    
    if st.session_state.dashboard_config['charts']:
        # Clear dashboard button
        if st.button("Clear Dashboard", type="secondary"):
            st.session_state.dashboard_config['charts'] = []
            st.rerun()
        
        # Display charts in a grid
        charts = st.session_state.dashboard_config['charts']
        
        for i, chart_config in enumerate(charts):
            with st.container():
                col1, col2 = st.columns([4, 1])
                
                with col1:
                    try:
                        fig = chart_builder.create_chart(df, chart_config)
                        st.plotly_chart(fig, use_container_width=True)
                    except Exception as e:
                        st.error(f"Error creating chart: {str(e)}")
                
                with col2:
                    if st.button(f"Remove", key=f"remove_{i}"):
                        st.session_state.dashboard_config['charts'].pop(i)
                        st.rerun()
    else:
        st.info("No charts added yet. Use the form above to add your first chart!")

def ai_chat_page():
    st.header("🤖 AI Data Chat")
    
    if st.session_state.uploaded_data is None:
        st.warning("⚠️ Please upload data first in the Data Upload page")
        return
    
    df = st.session_state.uploaded_data
    
    # Display data summary for context
    with st.expander("📋 Data Summary (for reference)"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Dataset Shape:**", df.shape)
            st.write("**Columns:**", ", ".join(df.columns.tolist()))
        
        with col2:
            st.write("**Numeric Columns:**", ", ".join(df.select_dtypes(include=['number']).columns.tolist()))
            st.write("**Categorical Columns:**", ", ".join(df.select_dtypes(include=['object', 'category']).columns.tolist()))
    
    # Chat interface
    st.subheader("Chat with your data")
    
    # Display chat history
    for i, message in enumerate(st.session_state.chat_history):
        if message['role'] == 'user':
            st.chat_message("user").write(message['content'])
        else:
            st.chat_message("assistant").write(message['content'])
    
    # Chat input
    user_question = st.chat_input("Ask a question about your data...")
    
    if user_question:
        # Add user message to history
        st.session_state.chat_history.append({
            'role': 'user',
            'content': user_question
        })
        
        # Display user message
        st.chat_message("user").write(user_question)
        
        # Get AI response
        with st.chat_message("assistant"):
            with st.spinner("Analyzing your data..."):
                try:
                    response = ai_chatbot.query_data(df, user_question)
                    st.write(response['text'])
                    
                    # Display any generated visualizations
                    if 'chart' in response:
                        st.plotly_chart(response['chart'], use_container_width=True)
                    
                    # Display any data results
                    if 'data' in response:
                        st.dataframe(response['data'], use_container_width=True)
                    
                    # Add assistant response to history
                    st.session_state.chat_history.append({
                        'role': 'assistant',
                        'content': response['text']
                    })
                    
                except Exception as e:
                    error_msg = f"I encountered an error while analyzing your data: {str(e)}"
                    st.error(error_msg)
                    st.session_state.chat_history.append({
                        'role': 'assistant',
                        'content': error_msg
                    })
    
    # Clear chat history button
    if st.session_state.chat_history:
        if st.button("Clear Chat History"):
            st.session_state.chat_history = []
            st.rerun()

def save_load_page():
    st.header("💾 Save/Load Dashboards")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Save Dashboard")
        
        if st.session_state.dashboard_config['charts']:
            dashboard_name = st.text_input("Dashboard Name", "My Dashboard")
            
            if st.button("Save Dashboard", type="primary"):
                try:
                    dashboard_manager.save_dashboard(dashboard_name, st.session_state.dashboard_config)
                    st.success(f"✅ Dashboard '{dashboard_name}' saved successfully!")
                except Exception as e:
                    st.error(f"❌ Error saving dashboard: {str(e)}")
        else:
            st.info("No charts in current dashboard to save")
    
    with col2:
        st.subheader("Load Dashboard")
        
        try:
            saved_dashboards = dashboard_manager.list_dashboards()
            
            if saved_dashboards:
                selected_dashboard = st.selectbox("Select Dashboard", saved_dashboards)
                
                if st.button("Load Dashboard", type="primary"):
                    try:
                        config = dashboard_manager.load_dashboard(selected_dashboard)
                        st.session_state.dashboard_config = config
                        st.success(f"✅ Dashboard '{selected_dashboard}' loaded successfully!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error loading dashboard: {str(e)}")
                
                # Delete dashboard option
                if st.button("Delete Dashboard", type="secondary"):
                    try:
                        dashboard_manager.delete_dashboard(selected_dashboard)
                        st.success(f"✅ Dashboard '{selected_dashboard}' deleted!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error deleting dashboard: {str(e)}")
            else:
                st.info("No saved dashboards found")
                
        except Exception as e:
            st.error(f"❌ Error accessing saved dashboards: {str(e)}")

def export_page():
    st.header("📤 Export Reports")
    
    if not st.session_state.dashboard_config['charts']:
        st.warning("⚠️ No charts in dashboard to export")
        return
    
    if st.session_state.uploaded_data is None:
        st.warning("⚠️ No data available for export")
        return
    
    st.subheader("Export Options")
    
    col1, col2 = st.columns(2)
    
    with col1:
        export_format = st.selectbox("Export Format", ["PDF", "PNG", "HTML"])
        report_title = st.text_input("Report Title", "Analytics Report")
        include_data_summary = st.checkbox("Include Data Summary", True)
    
    with col2:
        chart_width = st.slider("Chart Width (pixels)", 400, 1200, 800)
        chart_height = st.slider("Chart Height (pixels)", 300, 800, 500)
    
    if st.button("Generate Export", type="primary"):
        try:
            with st.spinner("Generating export..."):
                export_result = export_handler.export_dashboard(
                    st.session_state.uploaded_data,
                    st.session_state.dashboard_config,
                    export_format,
                    report_title,
                    include_data_summary,
                    chart_width,
                    chart_height
                )
                
                if export_format == "HTML":
                    st.success("✅ HTML report generated!")
                    st.download_button(
                        label="Download HTML Report",
                        data=export_result,
                        file_name=f"{report_title.replace(' ', '_')}.html",
                        mime="text/html"
                    )
                else:
                    st.success(f"✅ {export_format} report generated!")
                    st.download_button(
                        label=f"Download {export_format} Report",
                        data=export_result,
                        file_name=f"{report_title.replace(' ', '_')}.{export_format.lower()}",
                        mime=f"application/{export_format.lower()}"
                    )
                    
        except Exception as e:
            st.error(f"❌ Error generating export: {str(e)}")

if __name__ == "__main__":
    main()
