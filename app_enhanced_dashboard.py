import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Set page config must be first Streamlit command
st.set_page_config(
    page_title="Advanced Fraud Analytics Dashboard",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

class FraudDashboard:
    def __init__(self):
        self.data = None
        self.load_data()
        
    @st.cache_data(ttl=3600, show_spinner="Loading dataset...")
    def load_data(_self):
        try:
            data = pd.read_csv('data/bank_transactions.csv')
            st.success(f"✅ Successfully loaded {len(data):,} transactions")
            return _self.preprocess_data(data)
        except Exception as e:
            st.error(f"❌ Error loading data: {e}")
            st.info("📊 Creating sample data for demonstration...")
            return _self.create_sample_data()
    
    def preprocess_data(self, data):
        # Convert date columns
        data['TransactionDate'] = pd.to_datetime(data['TransactionDate'], errors='coerce')
        data['CustomerDOB'] = pd.to_datetime(data['CustomerDOB'], errors='coerce')
        
        # Handle missing values
        data['CustAccountBalance'] = data['CustAccountBalance'].fillna(0)
        data['TransactionAmount (INR)'] = data['TransactionAmount (INR)'].fillna(0)
        data['CustGender'] = data['CustGender'].fillna('Unknown')
        data['CustLocation'] = data['CustLocation'].fillna('Unknown')
        
        # Create additional features
        data['TransactionHour'] = (data['TransactionTime'] // 3600).astype(int)
        data['DayOfWeek'] = data['TransactionDate'].dt.day_name()
        data['Month'] = data['TransactionDate'].dt.month_name()
        data['Year'] = data['TransactionDate'].dt.year
        
        return data
    
    def create_sample_data(self):
        dates = pd.date_range('2023-01-01', '2024-12-31', freq='H')
        n_samples = 50000
        
        sample_data = {
            'TransactionID': [f'T{i:07d}' for i in range(n_samples)],
            'CustomerID': [f'C{np.random.randint(1000, 99999):06d}' for _ in range(n_samples)],
            'CustomerDOB': pd.to_datetime([f'{np.random.randint(1950, 2000)}-{np.random.randint(1, 13):02d}-{np.random.randint(1, 28):02d}' for _ in range(n_samples)]),
            'CustGender': np.random.choice(['M', 'F'], n_samples, p=[0.6, 0.4]),
            'CustLocation': np.random.choice(['MUMBAI', 'DELHI', 'BANGALORE', 'CHENNAI', 'KOLKATA', 'HYDERABAD', 'PUNE'], n_samples),
            'CustAccountBalance': np.random.exponential(50000, n_samples),
            'TransactionDate': np.random.choice(dates, n_samples),
            'TransactionTime': np.random.randint(0, 86400, n_samples),
            'TransactionAmount (INR)': np.random.exponential(5000, n_samples)
        }
        
        data = pd.DataFrame(sample_data)
        st.success(f"📊 Created sample dataset with {len(data):,} transactions")
        return self.preprocess_data(data)
    
    def render_sidebar(self):
        st.sidebar.title("🎛️ Dashboard Controls")
        st.sidebar.markdown("---")
        
        # Date range filter with safe defaults
        min_date = self.data['TransactionDate'].min()
        max_date = self.data['TransactionDate'].max()
        
        # Handle NaT values safely
        if pd.isna(min_date) or min_date is pd.NaT:
            min_date = datetime.now().date() - timedelta(days=365)
        else:
            min_date = min_date.date()
            
        if pd.isna(max_date) or max_date is pd.NaT:
            max_date = datetime.now().date()
        else:
            max_date = max_date.date()
        
        st.sidebar.markdown("**📅 Date Range**")
        col1, col2 = st.sidebar.columns(2)
        with col1:
            start_date = st.date_input("From", min_date, key="start_date")
        with col2:
            end_date = st.date_input("To", max_date, key="end_date")
        
        st.sidebar.markdown("**🔍 Filters**")
        # Location filter
        locations = ['All Locations'] + sorted(self.data['CustLocation'].unique().tolist())
        selected_location = st.sidebar.selectbox("📍 Location", locations, key="location")
        
        # Gender filter
        genders = ['All Genders'] + sorted(self.data['CustGender'].unique().tolist())
        selected_gender = st.sidebar.selectbox("👤 Gender", genders, key="gender")
        
        # Amount range
        min_amount = float(self.data['TransactionAmount (INR)'].min())
        max_amount = float(self.data['TransactionAmount (INR)'].max())
        amount_range = st.sidebar.slider(
            "💰 Amount Range (INR)",
            min_value=min_amount,
            max_value=max_amount,
            value=(min_amount, max_amount),
            key="amount_range"
        )
        
        return {
            'start_date': start_date,
            'end_date': end_date,
            'location': selected_location,
            'gender': selected_gender,
            'amount_range': amount_range
        }
    
    @st.cache_data(ttl=300)
    def apply_filters(_self, data, filters):
        filtered_data = data.copy()
        
        # Date filter
        mask = (filtered_data['TransactionDate'].dt.date >= filters['start_date']) & \
               (filtered_data['TransactionDate'].dt.date <= filters['end_date'])
        filtered_data = filtered_data[mask]
        
        # Location filter
        if filters['location'] != 'All Locations':
            filtered_data = filtered_data[filtered_data['CustLocation'] == filters['location']]
        
        # Gender filter
        if filters['gender'] != 'All Genders':
            filtered_data = filtered_data[filtered_data['CustGender'] == filters['gender']]
        
        # Amount filter
        amount_mask = (filtered_data['TransactionAmount (INR)'] >= filters['amount_range'][0]) & \
                     (filtered_data['TransactionAmount (INR)'] <= filters['amount_range'][1])
        filtered_data = filtered_data[amount_mask]
        
        return filtered_data
    
    def render_header(self):
        st.markdown("""
        <style>
        .main-header {
            font-size: 3rem;
            background: linear-gradient(45deg, #FF6B6B, #4ECDC4, #45B7D1);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-align: center;
            margin-bottom: 1rem;
            font-weight: bold;
        }
        .sub-header {
            text-align: center;
            color: #666;
            margin-bottom: 2rem;
        }
        </style>
        """, unsafe_allow_html=True)
        
        st.markdown('<h1 class="main-header">🚀 Financial Analytics Dashboard</h1>', unsafe_allow_html=True)
        st.markdown('<p class="sub-header">Advanced Transaction Analysis & Fraud Detection Insights</p>', unsafe_allow_html=True)
    
    def render_kpi_cards(self, data):
        st.markdown("### 📊 Performance Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_transactions = len(data)
            st.metric(
                "Total Transactions", 
                f"{total_transactions:,}",
                help="Number of transactions in selected period"
            )
        
        with col2:
            total_amount = data['TransactionAmount (INR)'].sum()
            st.metric(
                "Total Volume", 
                f"₹{total_amount:,.0f}",
                help="Total transaction amount in INR"
            )
        
        with col3:
            avg_transaction = data['TransactionAmount (INR)'].mean()
            st.metric(
                "Avg Transaction", 
                f"₹{avg_transaction:,.0f}",
                help="Average transaction amount"
            )
        
        with col4:
            unique_customers = data['CustomerID'].nunique()
            st.metric(
                "Unique Customers", 
                f"{unique_customers:,}",
                help="Number of distinct customers"
            )
    
    def render_transaction_analysis(self, data):
        st.markdown("### 📈 Transaction Trends")
        
        if data.empty:
            st.warning("No data available for the selected filters.")
            return
        
        # Daily trends
        daily_data = data.groupby(data['TransactionDate'].dt.date).agg({
            'TransactionID': 'count',
            'TransactionAmount (INR)': 'sum'
        }).reset_index()
        daily_data.columns = ['Date', 'Count', 'Amount']
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig1 = px.area(
                daily_data, 
                x='Date', 
                y='Count',
                title='Daily Transaction Count',
                template='plotly_white'
            )
            fig1.update_traces(line=dict(color='#4ECDC4', width=3), fillcolor='rgba(78, 205, 196, 0.2)')
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            fig2 = px.area(
                daily_data, 
                x='Date', 
                y='Amount',
                title='Daily Transaction Volume (INR)',
                template='plotly_white'
            )
            fig2.update_traces(line=dict(color='#FF6B6B', width=3), fillcolor='rgba(255, 107, 107, 0.2)')
            st.plotly_chart(fig2, use_container_width=True)
    
    def render_geographical_insights(self, data):
        st.markdown("### 🌍 Geographical Distribution")
        
        if data.empty:
            return
            
        location_data = data.groupby('CustLocation').agg({
            'TransactionID': 'count',
            'TransactionAmount (INR)': 'sum'
        }).reset_index()
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Top locations by count
            top_locations = location_data.nlargest(10, 'TransactionID')
            fig1 = px.bar(
                top_locations,
                x='TransactionID', 
                y='CustLocation',
                title='Top Locations by Transaction Count',
                orientation='h',
                color='TransactionID',
                color_continuous_scale='Viridis'
            )
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            # Location distribution
            fig2 = px.pie(
                location_data.nlargest(8, 'TransactionID'), 
                values='TransactionID', 
                names='CustLocation',
                title='Transaction Distribution by Location'
            )
            st.plotly_chart(fig2, use_container_width=True)
    
    def render_customer_insights(self, data):
        st.markdown("### 👥 Customer Analytics")
        
        if data.empty:
            return
            
        col1, col2 = st.columns(2)
        
        with col1:
            # Gender distribution - FIXED: Correct column names
            gender_data = data['CustGender'].value_counts().reset_index()
            gender_data.columns = ['Gender', 'Count']  # Proper column names
            
            fig1 = px.pie(
                gender_data, 
                values='Count', 
                names='Gender',
                title='Transaction Distribution by Gender',
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            # Transaction amount distribution
            fig2 = px.histogram(
                data, 
                x='TransactionAmount (INR)',
                title='Transaction Amount Distribution',
                nbins=50,
                color_discrete_sequence=['#45B7D1']
            )
            st.plotly_chart(fig2, use_container_width=True)
    
    def render_temporal_analysis(self, data):
        st.markdown("### ⏰ Time-based Analysis")
        
        if data.empty:
            return
            
        col1, col2 = st.columns(2)
        
        with col1:
            # Hourly pattern
            hourly_data = data.groupby('TransactionHour').agg({
                'TransactionID': 'count'
            }).reset_index()
            
            fig1 = px.line(
                hourly_data, 
                x='TransactionHour', 
                y='TransactionID',
                title='Hourly Transaction Pattern',
                template='plotly_white'
            )
            fig1.update_traces(line=dict(color='#FFA726', width=3))
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            # Day of week pattern - FIXED: Correct column names
            day_data = data['DayOfWeek'].value_counts().reset_index()
            day_data.columns = ['DayOfWeek', 'Count']  # Proper column names
            day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            day_data['DayOfWeek'] = pd.Categorical(day_data['DayOfWeek'], categories=day_order, ordered=True)
            day_data = day_data.sort_values('DayOfWeek')
            
            fig2 = px.bar(
                day_data, 
                x='DayOfWeek', 
                y='Count',
                title='Transactions by Day of Week',
                color='Count',
                color_continuous_scale='Blues'
            )
            st.plotly_chart(fig2, use_container_width=True)
    
    def render_advanced_analytics(self, data):
        st.markdown("### 🔍 Advanced Insights")
        
        if data.empty or len(data) < 100:
            st.info("Need more data for advanced analytics. Adjust filters to include more transactions.")
            return
            
        col1, col2 = st.columns(2)
        
        with col1:
            # Customer segmentation
            customer_stats = data.groupby('CustomerID').agg({
                'TransactionID': 'count',
                'TransactionAmount (INR)': ['sum', 'mean'],
                'CustAccountBalance': 'mean'
            }).round(2)
            customer_stats.columns = ['TransactionCount', 'TotalAmount', 'AvgAmount', 'AvgBalance']
            customer_stats = customer_stats.reset_index()
            
            fig1 = px.scatter(
                customer_stats,
                x='TransactionCount',
                y='TotalAmount',
                size='AvgBalance',
                color='AvgAmount',
                title='Customer Segmentation',
                hover_data=['CustomerID'],
                labels={
                    'TransactionCount': 'Number of Transactions',
                    'TotalAmount': 'Total Amount (INR)'
                }
            )
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            # Balance vs Transaction correlation
            sample_data = data.sample(min(1000, len(data)))
            fig2 = px.scatter(
                sample_data,
                x='CustAccountBalance',
                y='TransactionAmount (INR)',
                color='CustGender',
                title='Account Balance vs Transaction Amount',
                opacity=0.6
            )
            st.plotly_chart(fig2, use_container_width=True)
    
    def run(self):
        # Render header
        self.render_header()
        
        # Load data
        if self.data is None:
            self.data = self.load_data()
        
        # Render sidebar and get filters
        filters = self.render_sidebar()
        
        # Apply filters
        filtered_data = self.apply_filters(self.data, filters)
        
        # Show filter summary
        st.sidebar.markdown("---")
        st.sidebar.markdown(f"**📊 Filtered Results:** {len(filtered_data):,} transactions")
        
        if len(filtered_data) == 0:
            st.error("🚫 No transactions found for the selected criteria. Please adjust your filters.")
            return
        
        # Render all sections
        self.render_kpi_cards(filtered_data)
        self.render_transaction_analysis(filtered_data)
        self.render_geographical_insights(filtered_data)
        self.render_customer_insights(filtered_data)
        self.render_temporal_analysis(filtered_data)
        self.render_advanced_analytics(filtered_data)
        
        # Data preview
        with st.expander("📋 View Sample Data (First 500 transactions)"):
            st.dataframe(filtered_data.head(500), use_container_width=True)

def main():
    dashboard = FraudDashboard()
    dashboard.run()

if __name__ == "__main__":
    main()
