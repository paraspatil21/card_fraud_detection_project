import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import datetime
from datetime import timedelta
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="Financial Fraud Detection Dashboard",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        background: linear-gradient(45deg, #FF6B6B, #4ECDC4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .metric-card {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 1rem;
        border-left: 4px solid #4ECDC4;
        margin: 0.5rem 0;
    }
    .fraud-alert {
        background: linear-gradient(45deg, #FF6B6B, #FF8E53);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        font-weight: bold;
    }
    .safe-transaction {
        background: linear-gradient(45deg, #4ECDC4, #44A08D);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

class FraudDetectionDashboard:
    def __init__(self):
        self.df = None
        self.load_data()
    
    def load_data(self):
        """Load and preprocess the transaction data"""
        try:
            # Load the dataset
            self.df = pd.read_csv('data/bank_transactions.csv')
            
            # Data preprocessing
            self.preprocess_data()
            
        except Exception as e:
            st.error(f"Error loading data: {str(e)}")
            # Create sample data for demonstration
            self.create_sample_data()
    
    def preprocess_data(self):
        """Preprocess the transaction data"""
        # Convert date columns
        self.df['TransactionDate'] = pd.to_datetime(self.df['TransactionDate'], format='%d-%m-%Y', errors='coerce')
        
        # Handle missing values
        self.df['CustAccountBalance'] = self.df['CustAccountBalance'].fillna(0)
        self.df['TransactionAmount (INR)'] = self.df['TransactionAmount (INR)'].fillna(0)
        
        # Extract features from datetime
        self.df['TransactionHour'] = self.df['TransactionTime'] // 10000
        self.df['TransactionDayOfWeek'] = self.df['TransactionDate'].dt.dayofweek
        self.df['TransactionMonth'] = self.df['TransactionDate'].dt.month
        
        # Create fraud indicators (simulated for demo)
        np.random.seed(42)
        self.df['IsFraud'] = np.random.choice([0, 1], size=len(self.df), p=[0.98, 0.02])
        
        # Calculate transaction velocity
        self.df['TransactionVelocity'] = self.df.groupby('CustomerID')['TransactionAmount (INR)'].transform('count')
        
    def create_sample_data(self):
        """Create sample data if file not found"""
        dates = pd.date_range(start='2024-01-01', end='2024-12-31', freq='H')
        n_samples = 10000
        
        sample_data = {
            'TransactionID': [f'T{i}' for i in range(n_samples)],
            'CustomerID': [f'C{np.random.randint(1000, 9999)}' for _ in range(n_samples)],
            'TransactionDate': np.random.choice(dates, n_samples),
            'TransactionTime': [np.random.randint(0, 235959) for _ in range(n_samples)],
            'TransactionAmount (INR)': np.random.exponential(1000, n_samples),
            'CustAccountBalance': np.random.lognormal(10, 1, n_samples),
            'CustGender': np.random.choice(['M', 'F'], n_samples, p=[0.6, 0.4]),
            'CustLocation': np.random.choice(['MUMBAI', 'DELHI', 'BANGALORE', 'CHENNAI', 'KOLKATA'], n_samples),
            'IsFraud': np.random.choice([0, 1], n_samples, p=[0.98, 0.02])
        }
        
        self.df = pd.DataFrame(sample_data)
        self.preprocess_data()
    
    def render_sidebar(self):
        """Render the sidebar with filters"""
        st.sidebar.title("🔍 Dashboard Controls")
        
        # Date range filter
        min_date = self.df['TransactionDate'].min()
        max_date = self.df['TransactionDate'].max()
        
        col1, col2 = st.sidebar.columns(2)
        with col1:
            start_date = st.date_input("Start Date", min_date)
        with col2:
            end_date = st.date_input("End Date", max_date)
        
        # Amount filters
        min_amount = float(self.df['TransactionAmount (INR)'].min())
        max_amount = float(self.df['TransactionAmount (INR)'].max())
        amount_range = st.sidebar.slider(
            "Transaction Amount Range (INR)",
            min_amount, max_amount, (min_amount, max_amount)
        )
        
        # Location filter
        locations = ['All'] + list(self.df['CustLocation'].unique())
        selected_location = st.sidebar.selectbox("Select Location", locations)
        
        # Gender filter
        genders = ['All'] + list(self.df['CustGender'].unique())
        selected_gender = st.sidebar.selectbox("Select Gender", genders)
        
        return {
            'start_date': start_date,
            'end_date': end_date,
            'amount_range': amount_range,
            'location': selected_location,
            'gender': selected_gender
        }
    
    def apply_filters(self, filters):
        """Apply filters to the dataset"""
        filtered_df = self.df.copy()
        
        # Date filter
        filtered_df = filtered_df[
            (filtered_df['TransactionDate'] >= pd.Timestamp(filters['start_date'])) &
            (filtered_df['TransactionDate'] <= pd.Timestamp(filters['end_date']))
        ]
        
        # Amount filter
        filtered_df = filtered_df[
            (filtered_df['TransactionAmount (INR)'] >= filters['amount_range'][0]) &
            (filtered_df['TransactionAmount (INR)'] <= filters['amount_range'][1])
        ]
        
        # Location filter
        if filters['location'] != 'All':
            filtered_df = filtered_df[filtered_df['CustLocation'] == filters['location']]
        
        # Gender filter
        if filters['gender'] != 'All':
            filtered_df = filtered_df[filtered_df['CustGender'] == filters['gender']]
        
        return filtered_df
    
    def render_header_metrics(self, filtered_df):
        """Render header metrics"""
        st.markdown('<h1 class="main-header">💰 AI-Powered Financial Fraud Detection System</h1>', unsafe_allow_html=True)
        
        total_transactions = len(filtered_df)
        total_amount = filtered_df['TransactionAmount (INR)'].sum()
        fraud_count = filtered_df['IsFraud'].sum()
        fraud_percentage = (fraud_count / total_transactions * 100) if total_transactions > 0 else 0
        avg_transaction = filtered_df['TransactionAmount (INR)'].mean()
        
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric("Total Transactions", f"{total_transactions:,}")
        with col2:
            st.metric("Total Amount", f"₹{total_amount:,.2f}")
        with col3:
            st.metric("Fraud Cases", f"{fraud_count}")
        with col4:
            st.metric("Fraud Rate", f"{fraud_percentage:.2f}%")
        with col5:
            st.metric("Avg Transaction", f"₹{avg_transaction:,.2f}")
    
    def render_charts(self, filtered_df):
        """Render interactive charts"""
        # First row of charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Transaction amount distribution
            fig1 = px.histogram(
                filtered_df, 
                x='TransactionAmount (INR)',
                title='Transaction Amount Distribution',
                color='IsFraud',
                color_discrete_map={0: '#4ECDC4', 1: '#FF6B6B'},
                nbins=50
            )
            fig1.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            # Fraud by location
            fraud_by_location = filtered_df[filtered_df['IsFraud'] == 1].groupby('CustLocation').size().reset_index(name='FraudCount')
            fig2 = px.pie(
                fraud_by_location,
                values='FraudCount',
                names='CustLocation',
                title='Fraud Distribution by Location',
                hole=0.4
            )
            fig2.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig2, use_container_width=True)
        
        # Second row of charts
        col3, col4 = st.columns(2)
        
        with col3:
            # Daily transaction trend
            daily_trend = filtered_df.groupby(filtered_df['TransactionDate'].dt.date).agg({
                'TransactionID': 'count',
                'IsFraud': 'sum',
                'TransactionAmount (INR)': 'sum'
            }).reset_index()
            
            fig3 = go.Figure()
            fig3.add_trace(go.Scatter(
                x=daily_trend['TransactionDate'],
                y=daily_trend['TransactionID'],
                name='Total Transactions',
                line=dict(color='#4ECDC4')
            ))
            fig3.add_trace(go.Scatter(
                x=daily_trend['TransactionDate'],
                y=daily_trend['IsFraud'],
                name='Fraud Cases',
                line=dict(color='#FF6B6B')
            ))
            fig3.update_layout(
                title='Daily Transaction Trend',
                xaxis_title='Date',
                yaxis_title='Count',
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig3, use_container_width=True)
        
        with col4:
            # Hourly fraud pattern
            hourly_fraud = filtered_df.groupby('TransactionHour').agg({
                'TransactionID': 'count',
                'IsFraud': 'sum'
            }).reset_index()
            hourly_fraud['FraudRate'] = (hourly_fraud['IsFraud'] / hourly_fraud['TransactionID']) * 100
            
            fig4 = px.bar(
                hourly_fraud,
                x='TransactionHour',
                y='FraudRate',
                title='Hourly Fraud Rate Pattern',
                color='FraudRate',
                color_continuous_scale='Viridis'
            )
            fig4.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig4, use_container_width=True)
        
        # Third row of charts
        col5, col6 = st.columns(2)
        
        with col5:
            # Gender-wise fraud analysis
            gender_fraud = filtered_df.groupby('CustGender').agg({
                'TransactionID': 'count',
                'IsFraud': 'sum'
            }).reset_index()
            gender_fraud['FraudRate'] = (gender_fraud['IsFraud'] / gender_fraud['TransactionID']) * 100
            
            fig5 = px.bar(
                gender_fraud,
                x='CustGender',
                y='FraudRate',
                title='Fraud Rate by Gender',
                color='CustGender',
                color_discrete_map={'M': '#4ECDC4', 'F': '#FF6B6B'}
            )
            fig5.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig5, use_container_width=True)
        
        with col6:
            # Account balance vs fraud
            fig6 = px.scatter(
                filtered_df.sample(min(1000, len(filtered_df))),
                x='CustAccountBalance',
                y='TransactionAmount (INR)',
                color='IsFraud',
                size='TransactionAmount (INR)',
                title='Account Balance vs Transaction Amount',
                color_discrete_map={0: '#4ECDC4', 1: '#FF6B6B'},
                opacity=0.7
            )
            fig6.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            st.plotly_chart(fig6, use_container_width=True)
    
    def render_fraud_alerts(self, filtered_df):
        """Render real-time fraud alerts"""
        st.markdown("### 🚨 Real-time Fraud Alerts")
        
        recent_frauds = filtered_df[filtered_df['IsFraud'] == 1].tail(10)
        
        if not recent_frauds.empty:
            for _, fraud in recent_frauds.iterrows():
                alert_col1, alert_col2, alert_col3 = st.columns([2, 2, 1])
                with alert_col1:
                    st.markdown(f"**Transaction ID:** {fraud['TransactionID']}")
                with alert_col2:
                    st.markdown(f"**Amount:** ₹{fraud['TransactionAmount (INR)']:,.2f}")
                with alert_col3:
                    st.markdown(f"**Location:** {fraud['CustLocation']}")
                st.markdown('<div class="fraud-alert">🚨 HIGH RISK TRANSACTION DETECTED</div>', unsafe_allow_html=True)
                st.markdown("---")
        else:
            st.markdown('<div class="safe-transaction">✅ No fraud alerts in selected period</div>', unsafe_allow_html=True)
    
    def run(self):
        """Run the dashboard"""
        # Render sidebar and get filters
        filters = self.render_sidebar()
        
        # Apply filters
        filtered_df = self.apply_filters(filters)
        
        # Render main content
        self.render_header_metrics(filtered_df)
        
        # Render charts
        self.render_charts(filtered_df)
        
        # Render fraud alerts
        self.render_fraud_alerts(filtered_df)

def main():
    # Initialize dashboard
    dashboard = FraudDetectionDashboard()
    
    # Run dashboard
    dashboard.run()

if __name__ == "__main__":
    main()