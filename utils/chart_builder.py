import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from utils.data_handler import DataHandler

class ChartBuilder:
    """Builds various types of charts using Plotly"""
    
    def __init__(self):
        self.data_handler = DataHandler()
    
    def create_chart(self, df, chart_config):
        """Create a chart based on configuration"""
        # Apply filters if any
        if chart_config.get('filters'):
            df = self.data_handler.apply_filters(df, chart_config['filters'])
        
        chart_type = chart_config['type']
        
        if chart_type == "Bar Chart":
            return self._create_bar_chart(df, chart_config)
        elif chart_type == "Line Chart":
            return self._create_line_chart(df, chart_config)
        elif chart_type == "Pie Chart":
            return self._create_pie_chart(df, chart_config)
        elif chart_type == "Scatter Plot":
            return self._create_scatter_plot(df, chart_config)
        elif chart_type == "Histogram":
            return self._create_histogram(df, chart_config)
        elif chart_type == "Box Plot":
            return self._create_box_plot(df, chart_config)
        else:
            raise ValueError(f"Unsupported chart type: {chart_type}")
    
    def _create_bar_chart(self, df, config):
        """Create a bar chart"""
        x_col = config['x_column']
        y_col = config['y_column']
        color_col = config.get('color_column')
        title = config.get('title', 'Bar Chart')
        
        # Aggregate data if needed
        if df[x_col].dtype in ['object', 'category'] and df[y_col].dtype in ['int64', 'float64']:
            # Categorical x-axis, aggregate y values
            agg_df = df.groupby(x_col)[y_col].sum().reset_index()
            
            fig = px.bar(
                agg_df,
                x=x_col,
                y=y_col,
                title=title,
                color=color_col if color_col and color_col in df.columns else None
            )
        else:
            fig = px.bar(
                df,
                x=x_col,
                y=y_col,
                title=title,
                color=color_col if color_col and color_col in df.columns else None
            )
        
        fig.update_layout(
            xaxis_title=x_col,
            yaxis_title=y_col,
            showlegend=bool(color_col)
        )
        
        return fig
    
    def _create_line_chart(self, df, config):
        """Create a line chart"""
        x_col = config['x_column']
        y_col = config['y_column']
        color_col = config.get('color_column')
        title = config.get('title', 'Line Chart')
        
        # Sort by x-axis for better line visualization
        df_sorted = df.sort_values(x_col)
        
        fig = px.line(
            df_sorted,
            x=x_col,
            y=y_col,
            title=title,
            color=color_col if color_col and color_col in df.columns else None
        )
        
        fig.update_layout(
            xaxis_title=x_col,
            yaxis_title=y_col,
            showlegend=bool(color_col)
        )
        
        return fig
    
    def _create_pie_chart(self, df, config):
        """Create a pie chart"""
        x_col = config['x_column']  # Categories
        y_col = config['y_column']  # Values
        title = config.get('title', 'Pie Chart')
        
        # Aggregate data by category
        agg_df = df.groupby(x_col)[y_col].sum().reset_index()
        
        fig = px.pie(
            agg_df,
            values=y_col,
            names=x_col,
            title=title
        )
        
        return fig
    
    def _create_scatter_plot(self, df, config):
        """Create a scatter plot"""
        x_col = config['x_column']
        y_col = config['y_column']
        color_col = config.get('color_column')
        title = config.get('title', 'Scatter Plot')
        
        fig = px.scatter(
            df,
            x=x_col,
            y=y_col,
            title=title,
            color=color_col if color_col and color_col in df.columns else None
        )
        
        fig.update_layout(
            xaxis_title=x_col,
            yaxis_title=y_col,
            showlegend=bool(color_col)
        )
        
        return fig
    
    def _create_histogram(self, df, config):
        """Create a histogram"""
        x_col = config['x_column']
        title = config.get('title', 'Histogram')
        
        fig = px.histogram(
            df,
            x=x_col,
            title=title,
            nbins=30
        )
        
        fig.update_layout(
            xaxis_title=x_col,
            yaxis_title='Count'
        )
        
        return fig
    
    def _create_box_plot(self, df, config):
        """Create a box plot"""
        x_col = config['x_column']  # Category
        y_col = config['y_column']  # Values
        title = config.get('title', 'Box Plot')
        
        fig = px.box(
            df,
            x=x_col,
            y=y_col,
            title=title
        )
        
        fig.update_layout(
            xaxis_title=x_col,
            yaxis_title=y_col
        )
        
        return fig
    
    def create_summary_chart(self, df, chart_type="overview"):
        """Create summary/overview charts"""
        if chart_type == "overview":
            # Create a correlation heatmap for numeric columns
            numeric_df = df.select_dtypes(include=['number'])
            
            if len(numeric_df.columns) >= 2:
                corr_matrix = numeric_df.corr()
                
                fig = px.imshow(
                    corr_matrix,
                    title="Correlation Matrix",
                    color_continuous_scale="RdBu",
                    aspect="auto"
                )
                
                return fig
            else:
                # If no numeric columns, create a simple info chart
                fig = go.Figure()
                fig.add_annotation(
                    text="No numeric columns available for correlation analysis",
                    xref="paper", yref="paper",
                    x=0.5, y=0.5, xanchor='center', yanchor='middle',
                    showarrow=False,
                    font=dict(size=16)
                )
                fig.update_layout(title="Data Overview")
                return fig
