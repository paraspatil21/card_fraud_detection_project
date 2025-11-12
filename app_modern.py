import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys
import os
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fraud_detection import fraud_system
from utils.data_preprocessor import DataPreprocessor

# Page configuration
st.set_page_config(
    page_title="Bank Fraud Analytics Dashboard",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern look
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: bold;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        text-align: center;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        margin: 0.5rem 0;
    }
    .metric-label {
        font-size: 1rem;
        opacity: 0.9;
    }
    .section-header {
        font-size: 1.5rem;
        color: #2c3e50;
        margin: 1.5rem 0 1rem 0;
        border-bottom: 2px solid #3498db;
        padding-bottom: 0.5rem;
    }
    .risk-high { background-color: #e74c3c; color: white; padding: 0.5rem; border-radius: 8px; }
    .risk-medium { background-color: #f39c12; color: white; padding: 0.5rem; border-radius: 8px; }
    .risk-low { background-color: #f1c40f; color: black; padding: 0.5rem; border-radius: 8px; }
    .risk-safe { background-color: #2ecc71; color: white; padding: 0.5rem; border-radius: 8px; }
</style>
""", unsafe_allow_html=True)

class ModernFraudDashboard:
    def __init__(self):
        self.preprocessor = DataPreprocessor()
        self.df = None
        self.load_data()
        
    def load_data(self):
        """Load and cache the transaction data"""
        try:
            data_path = r'C:\Users\paras\Desktop\card_fraud_detection_project\card_fraud_detection_project\data\bank_transactions.csv'
            self.df = self.preprocessor.load_data(data_path)
            # Basic preprocessing for dashboard
            self.df['TransactionDate'] = pd.to_datetime(self.df['TransactionDate'], format='%d/%m/%y', errors='coerce')
            self.df['TransactionAmount (INR)'] = pd.to_numeric(self.df['TransactionAmount (INR)'], errors='coerce')
            self.df['CustAccountBalance'] = pd.to_numeric(self.df['CustAccountBalance'], errors='coerce')
            st.sidebar.success("✅ Data loaded successfully")
        except Exception as e:
            st.sidebar.error(f"❌ Error loading data: {e}")
    
    def render_sidebar(self):
        """Render sidebar with filters"""
        st.sidebar.title("🔧 Dashboard Controls")
        
        # Date range filter
        st.sidebar.subheader("📅 Date Range")
        if self.df is not None:
            min_date = self.df['TransactionDate'].min()
            max_date = self.df['TransactionDate'].max()
            date_range = st.sidebar.date_input(
                "Select Date Range",
                [min_date, max_date],
                min_value=min_date,
                max_value=max_date
            )
        
        # Amount filter
        st.sidebar.subheader("💰 Amount Filter")
        if self.df is not None:
            min_amt = float(self.df['TransactionAmount (INR)'].min())
            max_amt = float(self.df['TransactionAmount (INR)'].max())
            amount_range = st.sidebar.slider(
                "Transaction Amount Range (INR)",
                min_amt,
                max_amt,
                (min_amt, max_amt)
            )
        
        # Location filter
        st.sidebar.subheader("📍 Location Filter")
        if self.df is not None:
            top_locations = self.df['CustLocation'].value_counts().head(10).index.tolist()
            selected_locations = st.sidebar.multiselect(
                "Select Locations",
                options=top_locations,
                default=top_locations[:3]
            )
        
        return {
            'date_range': date_range if 'date_range' in locals() else None,
            'amount_range': amount_range if 'amount_range' in locals() else None,
            'locations': selected_locations if 'selected_locations' in locals() else None
        }
    
    def render_kpi_metrics(self, filtered_df):
        """Render KPI metrics at the top"""
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_transactions = len(filtered_df)
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Total Transactions</div>
                <div class="metric-value">{total_transactions:,}</div>
                <div>All Time</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            total_amount = filtered_df['TransactionAmount (INR)'].sum()
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Total Amount</div>
                <div class="metric-value">₹{total_amount:,.0f}</div>
                <div>INR</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            avg_transaction = filtered_df['TransactionAmount (INR)'].mean()
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Avg Transaction</div>
                <div class="metric-value">₹{avg_transaction:,.0f}</div>
                <div>Per Transaction</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            unique_customers = filtered_df['CustomerID'].nunique()
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Unique Customers</div>
                <div class="metric-value">{unique_customers:,}</div>
                <div>Active Users</div>
            </div>
            """, unsafe_allow_html=True)
    
    def render_transaction_trends(self, filtered_df):
        """Render transaction trends charts"""
        st.markdown('<div class="section-header">📈 Transaction Trends Analysis</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Daily transaction volume
            daily_volume = filtered_df.groupby(filtered_df['TransactionDate'].dt.date).size().reset_index()
            daily_volume.columns = ['Date', 'Transaction Count']
            
            fig1 = px.line(
                daily_volume,
                x='Date',
                y='Transaction Count',
                title='📊 Daily Transaction Volume',
                template='plotly_white'
            )
            fig1.update_layout(height=400)
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            # Transaction amount distribution
            fig2 = px.histogram(
                filtered_df,
                x='TransactionAmount (INR)',
                nbins=50,
                title='💰 Transaction Amount Distribution',
                template='plotly_white'
            )
            fig2.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig2, use_container_width=True)
    
    def render_geographical_analysis(self, filtered_df):
        """Render geographical analysis"""
        st.markdown('<div class="section-header">🌍 Geographical Analysis</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Top locations by transaction count
            location_counts = filtered_df['CustLocation'].value_counts().head(15).reset_index()
            location_counts.columns = ['Location', 'Transaction Count']
            
            fig1 = px.bar(
                location_counts,
                x='Transaction Count',
                y='Location',
                orientation='h',
                title='🏙️ Top Locations by Transaction Count',
                template='plotly_white'
            )
            fig1.update_layout(height=500)
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            # Location by transaction amount
            location_amount = filtered_df.groupby('CustLocation')['TransactionAmount (INR)'].sum().nlargest(15).reset_index()
            location_amount.columns = ['Location', 'Total Amount']
            
            fig2 = px.pie(
                location_amount,
                values='Total Amount',
                names='Location',
                title='💵 Transaction Amount by Location',
                template='plotly_white'
            )
            fig2.update_layout(height=500)
            st.plotly_chart(fig2, use_container_width=True)
    
    def render_customer_analysis(self, filtered_df):
        """Render customer behavior analysis"""
        st.markdown('<div class="section-header">👥 Customer Behavior Analysis</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Gender distribution
            gender_dist = filtered_df['CustGender'].value_counts().reset_index()
            gender_dist.columns = ['Gender', 'Count']
            
            fig1 = px.pie(
                gender_dist,
                values='Count',
                names='Gender',
                title='🚻 Customer Gender Distribution',
                template='plotly_white'
            )
            fig1.update_layout(height=400)
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            # Account balance distribution
            fig2 = px.box(
                filtered_df,
                y='CustAccountBalance',
                title='💳 Account Balance Distribution',
                template='plotly_white'
            )
            fig2.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig2, use_container_width=True)
    
    def render_time_analysis(self, filtered_df):
        """Render time-based analysis"""
        st.markdown('<div class="section-header">⏰ Time-Based Analysis</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Hourly transaction pattern
            filtered_df['TransactionHour'] = pd.to_datetime(
                filtered_df['TransactionTime'].astype(str).str.zfill(6), 
                format='%H%M%S', 
                errors='coerce'
            ).dt.hour
            
            hourly_pattern = filtered_df['TransactionHour'].value_counts().sort_index().reset_index()
            hourly_pattern.columns = ['Hour', 'Transaction Count']
            
            fig1 = px.line(
                hourly_pattern,
                x='Hour',
                y='Transaction Count',
                title='🕒 Transactions by Hour of Day',
                template='plotly_white'
            )
            fig1.update_layout(height=400)
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            # Day of week pattern
            filtered_df['DayOfWeek'] = filtered_df['TransactionDate'].dt.day_name()
            day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            day_pattern = filtered_df['DayOfWeek'].value_counts().reindex(day_order).reset_index()
            day_pattern.columns = ['Day', 'Transaction Count']
            
            fig2 = px.bar(
                day_pattern,
                x='Day',
                y='Transaction Count',
                title='📅 Transactions by Day of Week',
                template='plotly_white'
            )
            fig2.update_layout(height=400)
            st.plotly_chart(fig2, use_container_width=True)
    
    def render_fraud_analysis(self, filtered_df):
        """Render fraud analysis section"""
        st.markdown('<div class="section-header">🔍 Fraud Risk Analysis</div>', unsafe_allow_html=True)
        
        try:
            # Load fraud detection system
            fraud_system.load_system()
            
            # Analyze sample transactions for fraud
            sample_size = min(100, len(filtered_df))
            sample_data = filtered_df.sample(sample_size, random_state=42)
            
            with st.spinner("Analyzing fraud risk..."):
                fraud_results = fraud_system.analyze_batch_transactions(sample_data)
            
            fraud_df = pd.DataFrame(fraud_results)
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Fraud risk distribution
                risk_counts = fraud_df['risk_level'].value_counts()
                fig1 = px.pie(
                    values=risk_counts.values,
                    names=risk_counts.index,
                    title='🎯 Fraud Risk Distribution',
                    template='plotly_white'
                )
                st.plotly_chart(fig1, use_container_width=True)
            
            with col2:
                # Fraud probability histogram
                fig2 = px.histogram(
                    fraud_df,
                    x='fraud_probability',
                    nbins=20,
                    title='📊 Fraud Probability Distribution',
                    template='plotly_white'
                )
                fig2.add_vline(x=0.7, line_dash="dash", line_color="red", annotation_text="Fraud Threshold")
                st.plotly_chart(fig2, use_container_width=True)
                
        except Exception as e:
            st.warning(f"Fraud analysis not available: {e}")
            st.info("Please train the fraud detection model first using 'python train_model_fixed.py'")
    
    def apply_filters(self, filters):
        """Apply filters to the dataframe"""
        if self.df is None:
            return pd.DataFrame()
        
        filtered_df = self.df.copy()
        
        # Date filter
        if filters['date_range'] and len(filters['date_range']) == 2:
            start_date, end_date = filters['date_range']
            filtered_df = filtered_df[
                (filtered_df['TransactionDate'] >= pd.Timestamp(start_date)) & 
                (filtered_df['TransactionDate'] <= pd.Timestamp(end_date))
            ]
        
        # Amount filter
        if filters['amount_range']:
            min_amt, max_amt = filters['amount_range']
            filtered_df = filtered_df[
                (filtered_df['TransactionAmount (INR)'] >= min_amt) & 
                (filtered_df['TransactionAmount (INR)'] <= max_amt)
            ]
        
        # Location filter
        if filters['locations']:
            filtered_df = filtered_df[filtered_df['CustLocation'].isin(filters['locations'])]
        
        return filtered_df
    
    def run(self):
        """Main dashboard runner"""
        # Header
        st.markdown('<div class="main-header">🏦 Bank Transaction Analytics Dashboard</div>', unsafe_allow_html=True)
        
        # Load data if not loaded
        if self.df is None:
            with st.spinner("Loading transaction data..."):
                self.load_data()
        
        if self.df is None:
            st.error("Failed to load data. Please check the data file path.")
            return
        
        # Sidebar filters
        filters = self.render_sidebar()
        
        # Apply filters
        filtered_df = self.apply_filters(filters)
        
        if len(filtered_df) == 0:
            st.warning("No data available for the selected filters.")
            return
        
        # Render all sections
        self.render_kpi_metrics(filtered_df)
        self.render_transaction_trends(filtered_df)
        self.render_geographical_analysis(filtered_df)
        self.render_customer_analysis(filtered_df)
        self.render_time_analysis(filtered_df)
        self.render_fraud_analysis(filtered_df)
        
        # Data preview
        st.markdown('<div class="section-header">📋 Transaction Data Preview</div>', unsafe_allow_html=True)
        st.dataframe(filtered_df.head(100), use_container_width=True)

if __name__ == "__main__":
    dashboard = ModernFraudDashboard()
    dashboard.run()
