import json
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from openai import OpenAI

class AIChatbot:
    """AI-powered chatbot for natural language data queries"""
    
    def __init__(self):
        # the newest OpenAI model is "gpt-4o" which was released May 13, 2024.
        # do not change this unless explicitly requested by the user
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "")
        if self.openai_api_key:
            self.client = OpenAI(api_key=self.openai_api_key)
        else:
            self.client = None
    
    def query_data(self, df, user_question):
        """Process natural language query about the data"""
        if not self.client:
            return {
                'text': "OpenAI API key not found. Please set the OPENAI_API_KEY environment variable to use the AI chatbot feature.",
                'chart': None,
                'data': None
            }
        
        try:
            # Get data context
            data_context = self._get_data_context(df)
            
            # Create the prompt
            prompt = self._create_analysis_prompt(data_context, user_question)
            
            # Get AI response
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a data analyst AI assistant. Analyze the provided dataset and respond to user queries with insights, suggested visualizations, and data analysis. Always respond in JSON format."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"}
            )
            
            ai_response = json.loads(response.choices[0].message.content)
            
            # Process the AI response and generate visualizations if suggested
            result = self._process_ai_response(df, ai_response, user_question)
            
            return result
            
        except Exception as e:
            return {
                'text': f"I encountered an error while analyzing your question: {str(e)}. Please try rephrasing your question or check if your data is properly loaded.",
                'chart': None,
                'data': None
            }
    
    def _get_data_context(self, df):
        """Generate context about the dataset for the AI"""
        numeric_columns = df.select_dtypes(include=['number']).columns.tolist()
        categorical_columns = df.select_dtypes(include=['object', 'category']).columns.tolist()
        datetime_columns = df.select_dtypes(include=['datetime']).columns.tolist()
        
        # Get sample data
        sample_data = df.head(3).to_dict('records')
        
        # Get basic statistics
        stats = {}
        for col in numeric_columns[:5]:  # Limit to prevent token overflow
            stats[col] = {
                'min': float(df[col].min()) if pd.notna(df[col].min()) else None,
                'max': float(df[col].max()) if pd.notna(df[col].max()) else None,
                'mean': float(df[col].mean()) if pd.notna(df[col].mean()) else None,
                'count': int(df[col].count())
            }
        
        context = {
            'shape': df.shape,
            'columns': {
                'numeric': numeric_columns,
                'categorical': categorical_columns,
                'datetime': datetime_columns
            },
            'sample_data': sample_data,
            'basic_stats': stats,
            'missing_data': df.isnull().sum().to_dict()
        }
        
        return context
    
    def _create_analysis_prompt(self, data_context, user_question):
        """Create the prompt for AI analysis"""
        prompt = f"""
        I have a dataset with the following characteristics:
        
        Dataset Shape: {data_context['shape'][0]} rows, {data_context['shape'][1]} columns
        
        Columns:
        - Numeric: {', '.join(data_context['columns']['numeric'])}
        - Categorical: {', '.join(data_context['columns']['categorical'])}
        - DateTime: {', '.join(data_context['columns']['datetime'])}
        
        Sample Data (first 3 rows):
        {json.dumps(data_context['sample_data'], indent=2)}
        
        Basic Statistics for numeric columns:
        {json.dumps(data_context['basic_stats'], indent=2)}
        
        User Question: "{user_question}"
        
        Please analyze this question in the context of the dataset and provide:
        1. A natural language response answering the user's question
        2. Suggested data analysis or calculations
        3. Recommended visualization type if applicable
        4. Specific columns to use for analysis
        
        Respond in JSON format with the following structure:
        {{
            "response": "Natural language response to the user",
            "analysis_type": "description/correlation/aggregation/visualization/etc",
            "suggested_calculation": "What calculation or analysis to perform",
            "visualization": {{
                "type": "bar/line/scatter/pie/histogram/box/none",
                "x_column": "column name or null",
                "y_column": "column name or null",
                "color_column": "column name or null",
                "title": "suggested chart title"
            }},
            "filter_suggestion": "any suggested filters to apply",
            "columns_to_show": ["list", "of", "relevant", "columns"]
        }}
        """
        
        return prompt
    
    def _process_ai_response(self, df, ai_response, original_question):
        """Process AI response and generate visualizations/data if needed"""
        result = {
            'text': ai_response.get('response', 'I analyzed your question but couldn\'t generate a specific response.'),
            'chart': None,
            'data': None
        }
        
        try:
            # Generate visualization if suggested
            viz_config = ai_response.get('visualization', {})
            if viz_config and viz_config.get('type') != 'none':
                chart = self._create_ai_suggested_chart(df, viz_config)
                if chart:
                    result['chart'] = chart
            
            # Show relevant data if columns are suggested
            columns_to_show = ai_response.get('columns_to_show', [])
            if columns_to_show:
                # Filter to only existing columns
                valid_columns = [col for col in columns_to_show if col in df.columns]
                if valid_columns:
                    # Show a sample of relevant data
                    relevant_data = df[valid_columns].head(10)
                    result['data'] = relevant_data
            
            # Perform suggested calculations
            analysis_type = ai_response.get('analysis_type', '')
            if analysis_type == 'aggregation':
                agg_result = self._perform_aggregation(df, ai_response)
                if agg_result is not None:
                    result['data'] = agg_result
            
        except Exception as e:
            # If visualization/data generation fails, just return the text response
            result['text'] += f"\n\nNote: I couldn't generate the suggested visualization due to: {str(e)}"
        
        return result
    
    def _create_ai_suggested_chart(self, df, viz_config):
        """Create chart based on AI suggestion"""
        try:
            chart_type = viz_config.get('type')
            x_col = viz_config.get('x_column')
            y_col = viz_config.get('y_column')
            color_col = viz_config.get('color_column')
            title = viz_config.get('title', f'{chart_type.title()} Chart')
            
            # Validate columns exist
            if x_col and x_col not in df.columns:
                x_col = None
            if y_col and y_col not in df.columns:
                y_col = None
            if color_col and color_col not in df.columns:
                color_col = None
            
            if chart_type == 'bar' and x_col and y_col:
                if df[x_col].dtype in ['object', 'category']:
                    agg_df = df.groupby(x_col)[y_col].sum().reset_index()
                    return px.bar(agg_df, x=x_col, y=y_col, title=title)
                else:
                    return px.bar(df, x=x_col, y=y_col, title=title, color=color_col)
            
            elif chart_type == 'line' and x_col and y_col:
                df_sorted = df.sort_values(x_col)
                return px.line(df_sorted, x=x_col, y=y_col, title=title, color=color_col)
            
            elif chart_type == 'scatter' and x_col and y_col:
                return px.scatter(df, x=x_col, y=y_col, title=title, color=color_col)
            
            elif chart_type == 'pie' and x_col and y_col:
                agg_df = df.groupby(x_col)[y_col].sum().reset_index()
                return px.pie(agg_df, values=y_col, names=x_col, title=title)
            
            elif chart_type == 'histogram' and x_col:
                return px.histogram(df, x=x_col, title=title)
            
            elif chart_type == 'box' and x_col and y_col:
                return px.box(df, x=x_col, y=y_col, title=title)
            
        except Exception as e:
            print(f"Error creating AI suggested chart: {e}")
            return None
        
        return None
    
    def _perform_aggregation(self, df, ai_response):
        """Perform data aggregation based on AI suggestion"""
        try:
            suggested_calc = ai_response.get('suggested_calculation', '')
            columns_to_show = ai_response.get('columns_to_show', [])
            
            # Simple aggregations based on text analysis
            if 'sum' in suggested_calc.lower() and columns_to_show:
                numeric_cols = [col for col in columns_to_show if col in df.columns and df[col].dtype in ['int64', 'float64']]
                if numeric_cols:
                    return df[numeric_cols].sum().to_frame('Sum').T
            
            elif 'mean' in suggested_calc.lower() or 'average' in suggested_calc.lower():
                numeric_cols = [col for col in columns_to_show if col in df.columns and df[col].dtype in ['int64', 'float64']]
                if numeric_cols:
                    return df[numeric_cols].mean().to_frame('Mean').T
            
            elif 'count' in suggested_calc.lower():
                if columns_to_show:
                    valid_cols = [col for col in columns_to_show if col in df.columns]
                    return df[valid_cols].count().to_frame('Count').T
            
        except Exception as e:
            print(f"Error performing aggregation: {e}")
            return None
        
        return None
