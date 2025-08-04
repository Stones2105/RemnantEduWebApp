import pandas as pd
import streamlit as st
from io import StringIO, BytesIO

class DataHandler:
    """Handles data loading and processing operations"""
    
    def load_file(self, uploaded_file):
        """Load data from uploaded file"""
        try:
            file_extension = uploaded_file.name.split('.')[-1].lower()
            
            if file_extension == 'csv':
                # Try different encodings for CSV files
                try:
                    df = pd.read_csv(uploaded_file, encoding='utf-8')
                except UnicodeDecodeError:
                    uploaded_file.seek(0)
                    df = pd.read_csv(uploaded_file, encoding='latin-1')
                    
            elif file_extension in ['xlsx', 'xls']:
                df = pd.read_excel(uploaded_file)
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
            
            # Basic data cleaning
            df = self._clean_data(df)
            
            return df
            
        except Exception as e:
            raise Exception(f"Error loading file: {str(e)}")
    
    def _clean_data(self, df):
        """Perform basic data cleaning"""
        # Remove completely empty rows and columns
        df = df.dropna(how='all').dropna(axis=1, how='all')
        
        # Clean column names
        df.columns = df.columns.str.strip()
        
        # Convert object columns that should be numeric
        for col in df.columns:
            if df[col].dtype == 'object':
                # Try to convert to numeric if it looks like numbers
                numeric_series = pd.to_numeric(df[col], errors='coerce')
                if not numeric_series.isna().all():
                    # If less than 50% of values are NaN after conversion, keep as numeric
                    if numeric_series.isna().sum() / len(df) < 0.5:
                        df[col] = numeric_series
        
        # Convert datetime columns
        for col in df.columns:
            if df[col].dtype == 'object' and len(df) > 0:
                try:
                    # Sample a few values to check if they might be dates
                    sample = df[col].dropna().head(10)
                    if len(sample) > 0:
                        parsed_dates = pd.to_datetime(sample, errors='coerce')
                        if not parsed_dates.isna().all():
                            df[col] = pd.to_datetime(df[col], errors='coerce')
                except:
                    pass
        
        return df
    
    def get_column_info(self, df):
        """Get detailed information about columns"""
        info = []
        for col in df.columns:
            col_info = {
                'name': col,
                'type': str(df[col].dtype),
                'non_null_count': df[col].count(),
                'null_count': df[col].isna().sum(),
                'unique_count': df[col].nunique(),
                'memory_usage': df[col].memory_usage(deep=True)
            }
            
            if df[col].dtype in ['int64', 'float64']:
                col_info.update({
                    'min': df[col].min(),
                    'max': df[col].max(),
                    'mean': df[col].mean(),
                    'std': df[col].std()
                })
            
            info.append(col_info)
        
        return info
    
    def apply_filters(self, df, filters):
        """Apply filters to dataframe"""
        filtered_df = df.copy()
        
        for column, values in filters.items():
            if column in filtered_df.columns and values:
                filtered_df = filtered_df[filtered_df[column].isin(values)]
        
        return filtered_df
    
    def get_summary_stats(self, df):
        """Get summary statistics for the dataset"""
        summary = {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'memory_usage_mb': df.memory_usage(deep=True).sum() / 1024**2,
            'numeric_columns': len(df.select_dtypes(include=['number']).columns),
            'categorical_columns': len(df.select_dtypes(include=['object', 'category']).columns),
            'datetime_columns': len(df.select_dtypes(include=['datetime']).columns),
            'missing_data_percentage': (df.isna().sum().sum() / (len(df) * len(df.columns))) * 100
        }
        
        return summary
