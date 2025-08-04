import os
import base64
from io import BytesIO
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.io as pio
from utils.chart_builder import ChartBuilder
from utils.data_handler import DataHandler

class ExportHandler:
    """Handles exporting dashboards and reports"""
    
    def __init__(self):
        self.chart_builder = ChartBuilder()
        self.data_handler = DataHandler()
    
    def export_dashboard(self, df, dashboard_config, export_format, title, include_summary, width=800, height=500):
        """Export dashboard in specified format"""
        try:
            if export_format.upper() == "HTML":
                return self._export_html(df, dashboard_config, title, include_summary, width, height)
            elif export_format.upper() == "PNG":
                return self._export_png(df, dashboard_config, title, include_summary, width, height)
            elif export_format.upper() == "PDF":
                return self._export_pdf(df, dashboard_config, title, include_summary, width, height)
            else:
                raise ValueError(f"Unsupported export format: {export_format}")
                
        except Exception as e:
            raise Exception(f"Error exporting dashboard: {str(e)}")
    
    def _export_html(self, df, dashboard_config, title, include_summary, width, height):
        """Export dashboard as HTML"""
        charts = dashboard_config.get('charts', [])
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>{title}</title>
            <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    margin: 20px;
                    background-color: #f5f5f5;
                }}
                .header {{
                    text-align: center;
                    color: #333;
                    margin-bottom: 30px;
                    padding: 20px;
                    background-color: white;
                    border-radius: 8px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
                .summary {{
                    background-color: white;
                    padding: 20px;
                    margin-bottom: 30px;
                    border-radius: 8px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
                .chart-container {{
                    background-color: white;
                    margin-bottom: 30px;
                    padding: 20px;
                    border-radius: 8px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
                .chart {{
                    width: 100%;
                    height: {height}px;
                }}
                .summary-stats {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                    gap: 15px;
                    margin-top: 15px;
                }}
                .stat-item {{
                    background-color: #f8f9fa;
                    padding: 15px;
                    border-radius: 5px;
                    text-align: center;
                }}
                .stat-value {{
                    font-size: 24px;
                    font-weight: bold;
                    color: #007bff;
                }}
                .stat-label {{
                    color: #666;
                    margin-top: 5px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>{title}</h1>
                <p>Generated Analytics Report</p>
            </div>
        """
        
        # Add data summary if requested
        if include_summary:
            summary_stats = self.data_handler.get_summary_stats(df)
            html_content += f"""
            <div class="summary">
                <h2>Data Summary</h2>
                <div class="summary-stats">
                    <div class="stat-item">
                        <div class="stat-value">{summary_stats['total_rows']:,}</div>
                        <div class="stat-label">Total Rows</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{summary_stats['total_columns']}</div>
                        <div class="stat-label">Total Columns</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{summary_stats['numeric_columns']}</div>
                        <div class="stat-label">Numeric Columns</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{summary_stats['categorical_columns']}</div>
                        <div class="stat-label">Categorical Columns</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{summary_stats['memory_usage_mb']:.1f} MB</div>
                        <div class="stat-label">Memory Usage</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{summary_stats['missing_data_percentage']:.1f}%</div>
                        <div class="stat-label">Missing Data</div>
                    </div>
                </div>
            </div>
            """
        
        # Add charts
        for i, chart_config in enumerate(charts):
            try:
                fig = self.chart_builder.create_chart(df, chart_config)
                fig.update_layout(width=width, height=height)
                
                # Convert to HTML
                chart_html = pio.to_html(fig, include_plotlyjs=False, div_id=f"chart_{i}")
                
                html_content += f"""
                <div class="chart-container">
                    <h3>{chart_config.get('title', f'Chart {i+1}')}</h3>
                    {chart_html}
                </div>
                """
            except Exception as e:
                html_content += f"""
                <div class="chart-container">
                    <h3>{chart_config.get('title', f'Chart {i+1}')}</h3>
                    <p style="color: red;">Error generating chart: {str(e)}</p>
                </div>
                """
        
        html_content += """
        </body>
        </html>
        """
        
        return html_content
    
    def _export_png(self, df, dashboard_config, title, include_summary, width, height):
        """Export dashboard as PNG image"""
        charts = dashboard_config.get('charts', [])
        
        if not charts:
            raise ValueError("No charts to export")
        
        # Create a combined figure with subplots
        rows = (len(charts) + 1) // 2 if len(charts) > 1 else 1
        cols = 2 if len(charts) > 1 else 1
        
        subplot_titles = [chart.get('title', f'Chart {i+1}') for i, chart in enumerate(charts)]
        
        fig = make_subplots(
            rows=rows,
            cols=cols,
            subplot_titles=subplot_titles,
            vertical_spacing=0.08,
            horizontal_spacing=0.05
        )
        
        # Add each chart to the subplot
        for i, chart_config in enumerate(charts):
            try:
                chart_fig = self.chart_builder.create_chart(df, chart_config)
                
                row = (i // cols) + 1
                col = (i % cols) + 1
                
                # Add traces from the individual chart
                for trace in chart_fig.data:
                    fig.add_trace(trace, row=row, col=col)
                    
            except Exception as e:
                # Add error message as annotation
                fig.add_annotation(
                    text=f"Error: {str(e)}",
                    xref=f"x{i+1}", yref=f"y{i+1}",
                    x=0.5, y=0.5,
                    showarrow=False,
                    row=(i // cols) + 1,
                    col=(i % cols) + 1
                )
        
        # Update layout
        fig.update_layout(
            title=title,
            width=width,
            height=height * rows,
            showlegend=False
        )
        
        # Export as PNG
        img_bytes = pio.to_image(fig, format="png")
        return img_bytes
    
    def _export_pdf(self, df, dashboard_config, title, include_summary, width, height):
        """Export dashboard as PDF"""
        try:
            # For PDF export, we'll create an HTML version first and then convert
            # This is a simplified approach - in production you might want to use libraries like weasyprint
            html_content = self._export_html(df, dashboard_config, title, include_summary, width, height)
            
            # For this implementation, we'll return the HTML as bytes
            # In a real application, you would convert HTML to PDF using a library like weasyprint
            return html_content.encode('utf-8')
            
        except Exception as e:
            raise Exception(f"PDF export error: {str(e)}. PDF export requires additional libraries. Please use HTML or PNG export instead.")
    
    def export_single_chart(self, df, chart_config, export_format, width=800, height=600):
        """Export a single chart"""
        try:
            fig = self.chart_builder.create_chart(df, chart_config)
            fig.update_layout(width=width, height=height)
            
            if export_format.upper() == "PNG":
                return pio.to_image(fig, format="png")
            elif export_format.upper() == "HTML":
                return pio.to_html(fig, include_plotlyjs=True)
            elif export_format.upper() == "SVG":
                return pio.to_image(fig, format="svg")
            else:
                raise ValueError(f"Unsupported format for single chart: {export_format}")
                
        except Exception as e:
            raise Exception(f"Error exporting single chart: {str(e)}")
