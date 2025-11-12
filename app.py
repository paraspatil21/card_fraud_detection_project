import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Bank Fraud Analytics Dashboard",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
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
</style>
""", unsafe_allow_html=True)

class BankAnalyticsDashboard:
    def __init__(self):
        self.df = None
        self.load_data()
    
    def load_data(self):
        """Load the transaction data"""
        try:
            # Use the correct path from diagnostic
            data_path = r"C:\Users\paras\Desktop\card_fraud_detection_project\data\bank_transactions.csv"
            
            with st.spinner("Loading transaction data..."):
                self.df = pd.read_csv(data_path)
            
            # Basic preprocessing
            self.df['TransactionDate'] = pd.to_datetime(
                self.df['TransactionDate'], 
                format='%d/%m/%y', 
                errors='coerce'
            )
            self.df['TransactionAmount (INR)'] = pd.to_numeric(
                self.df['TransactionAmount (INR)'], 
                errors='coerce'
            )
            self.df['CustAccountBalance'] = pd.to_numeric(
                self.df['CustAccountBalance'], 
                errors='coerce'
            )
            
            st.sidebar.success(f"✅ Loaded {len(self.df):,} transactions")
            
        except Exception as e:
            st.error(f"Error loading data: {e}")
    
    def render_header(self):
        """Render dashboard header"""
        st.markdown('<div class="main-header">🏦 Bank Transaction Analytics Dashboard</div>', unsafe_allow_html=True)
        
        # Quick stats
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_tx = len(self.df)
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Total Transactions</div>
                <div class="metric-value">{total_tx:,}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            total_amount = self.df['TransactionAmount (INR)'].sum()
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Total Amount</div>
                <div class="metric-value">₹{total_amount:,.0f}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            avg_tx = self.df['TransactionAmount (INR)'].mean()
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Avg Transaction</div>
                <div class="metric-value">₹{avg_tx:,.0f}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            unique_customers = self.df['CustomerID'].nunique()
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Unique Customers</div>
                <div class="metric-value">{unique_customers:,}</div>
            </div>
            """, unsafe_allow_html=True)
    
    def render_transaction_analysis(self):
        """Render transaction analysis charts"""
        st.markdown('<div class="section-header">📈 Transaction Analysis</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Daily transaction volume
            daily_tx = self.df.groupby(self.df['TransactionDate'].dt.date).size().reset_index()
            daily_tx.columns = ['Date', 'Transaction Count']
            
            fig1 = px.line(
                daily_tx,
                x='Date',
                y='Transaction Count',
                title='Daily Transaction Volume',
                template='plotly_white'
            )
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            # Transaction amount distribution
            fig2 = px.histogram(
                self.df,
                x='TransactionAmount (INR)',
                nbins=50,
                title='Transaction Amount Distribution',
                template='plotly_white'
            )
            st.plotly_chart(fig2, use_container_width=True)
    
    def render_geographical_analysis(self):
        """Render geographical analysis"""
        st.markdown('<div class="section-header">🌍 Geographical Analysis</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Top locations by transaction count
            location_counts = self.df['CustLocation'].value_counts().head(15).reset_index()
            location_counts.columns = ['Location', 'Transaction Count']
            
            fig1 = px.bar(
                location_counts,
                x='Transaction Count',
                y='Location',
                orientation='h',
                title='Top Locations by Transaction Count',
                template='plotly_white'
            )
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            # Location by transaction amount
            location_amount = self.df.groupby('CustLocation')['TransactionAmount (INR)'].sum().nlargest(15).reset_index()
            location_amount.columns = ['Location', 'Total Amount']
            
            fig2 = px.pie(
                location_amount,
                values='Total Amount',
                names='Location',
                title='Transaction Amount by Location',
                template='plotly_white'
            )
            st.plotly_chart(fig2, use_container_width=True)
    
    def render_customer_analysis(self):
        """Render customer analysis"""
        st.markdown('<div class="section-header">👥 Customer Analysis</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Gender distribution
            gender_dist = self.df['CustGender'].value_counts().reset_index()
            gender_dist.columns = ['Gender', 'Count']
            
            fig1 = px.pie(
                gender_dist,
                values='Count',
                names='Gender',
                title='Customer Gender Distribution',
                template='plotly_white'
            )
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            # Account balance analysis
            fig2 = px.box(
                self.df,
                y='CustAccountBalance',
                title='Account Balance Distribution',
                template='plotly_white'
            )
            st.plotly_chart(fig2, use_container_width=True)
    
    def render_time_analysis(self):
        """Render time-based analysis"""
        st.markdown('<div class="section-header">⏰ Time-Based Analysis</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Convert transaction time to hours
            self.df['TransactionHour'] = pd.to_datetime(
                self.df['TransactionTime'].astype(str).str.zfill(6), 
                format='%H%M%S', 
                errors='coerce'
            ).dt.hour
            
            hourly_pattern = self.df['TransactionHour'].value_counts().sort_index().reset_index()
            hourly_pattern.columns = ['Hour', 'Transaction Count']
            
            fig1 = px.line(
                hourly_pattern,
                x='Hour',
                y='Transaction Count',
                title='Transactions by Hour of Day',
                template='plotly_white'
            )
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            # Day of week pattern
            self.df['DayOfWeek'] = self.df['TransactionDate'].dt.day_name()
            day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            day_pattern = self.df['DayOfWeek'].value_counts().reindex(day_order).reset_index()
            day_pattern.columns = ['Day', 'Transaction Count']
            
            fig2 = px.bar(
                day_pattern,
                x='Day',
                y='Transaction Count',
                title='Transactions by Day of Week',
                template='plotly_white'
            )
            st.plotly_chart(fig2, use_container_width=True)
    
    def render_data_preview(self):
        """Render data preview and statistics"""
        st.markdown('<div class="section-header">📋 Data Overview</div>', unsafe_allow_html=True)
        
        # Data preview
        st.subheader("Sample Data (First 50 rows)")
        st.dataframe(self.df.head(50), use_container_width=True)
        
        # Data statistics
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Numerical Statistics")
            numerical_stats = self.df[['TransactionAmount (INR)', 'CustAccountBalance']].describe()
            st.dataframe(numerical_stats, use_container_width=True)
        
        with col2:
            st.subheader("Categorical Statistics")
            st.write(f"**Total Locations:** {self.df['CustLocation'].nunique()}")
            st.write(f"**Gender Distribution:**")
            st.write(self.df['CustGender'].value_counts())
    
    def run(self):
        """Run the complete dashboard"""
        self.render_header()
        self.render_transaction_analysis()
        self.render_geographical_analysis()
        self.render_customer_analysis()
        self.render_time_analysis()
        self.render_data_preview()

if __name__ == "__main__":
    dashboard = BankAnalyticsDashboard()
    dashboard.run()
