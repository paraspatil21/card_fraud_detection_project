import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import sys
import os

# Page configuration
st.set_page_config(
    page_title="Bank Analytics Dashboard",
    page_icon="🏦",
    layout="wide"
)

st.title("🏦 Bank Transaction Analytics Dashboard")
st.info("This dashboard shows comprehensive transaction analytics. Fraud detection will be available after model training.")

# Load data directly for analytics
@st.cache_data
def load_transaction_data():
    try:
        file_path = r'C:\Users\paras\Desktop\card_fraud_detection_project\card_fraud_detection_project\data\bank_transactions.csv'
        df = pd.read_csv(file_path)
        df['TransactionDate'] = pd.to_datetime(df['TransactionDate'], format='%d/%m/%y', errors='coerce')
        df['TransactionAmount (INR)'] = pd.to_numeric(df['TransactionAmount (INR)'], errors='coerce')
        df['CustAccountBalance'] = pd.to_numeric(df['CustAccountBalance'], errors='coerce')
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

df = load_transaction_data()

if not df.empty:
    # KPI Metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Transactions", f"{len(df):,}")
    with col2:
        st.metric("Total Amount", f"₹{df['TransactionAmount (INR)'].sum():,.0f}")
    with col3:
        st.metric("Avg Transaction", f"₹{df['TransactionAmount (INR)'].mean():,.0f}")
    with col4:
        st.metric("Unique Customers", f"{df['CustomerID'].nunique():,}")
    
    # Charts
    col1, col2 = st.columns(2)
    with col1:
        # Transaction trend
        daily = df.groupby(df['TransactionDate'].dt.date).size()
        fig1 = px.line(x=daily.index, y=daily.values, title="Daily Transaction Volume")
        st.plotly_chart(fig1, use_container_width=True)
    
    with col2:
        # Location analysis
        loc_counts = df['CustLocation'].value_counts().head(10)
        fig2 = px.bar(x=loc_counts.values, y=loc_counts.index, orientation='h', title="Top Locations")
        st.plotly_chart(fig2, use_container_width=True)
    
    # More charts...
    st.success("Dashboard loaded successfully! Train the fraud model to enable fraud detection features.")
else:
    st.error("No data available. Please check the data file path.")
