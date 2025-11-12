import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Enhanced Bank Analytics",
    page_icon="🏦",
    layout="wide"
)

# Load data
@st.cache_data
def load_data():
    data_path = r"C:\Users\paras\Desktop\card_fraud_detection_project\data\bank_transactions.csv"
    df = pd.read_csv(data_path)
    
    # Preprocessing
    df['TransactionDate'] = pd.to_datetime(df['TransactionDate'], format='%d/%m/%y', errors='coerce')
    df['TransactionAmount (INR)'] = pd.to_numeric(df['TransactionAmount (INR)'], errors='coerce')
    df['CustAccountBalance'] = pd.to_numeric(df['CustAccountBalance'], errors='coerce')
    
    return df

df = load_data()

# Sidebar filters
st.sidebar.title("Filters")
date_range = st.sidebar.date_input(
    "Date Range",
    [df['TransactionDate'].min(), df['TransactionDate'].max()]
)

# Main dashboard
st.title("🏦 Enhanced Bank Analytics Dashboard")

# KPI Row
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Transactions", f"{len(df):,}")
col2.metric("Total Amount", f"₹{df['TransactionAmount (INR)'].sum():,.0f}")
col3.metric("Avg Transaction", f"₹{df['TransactionAmount (INR)'].mean():,.0f}")
col4.metric("Unique Customers", f"{df['CustomerID'].nunique():,}")

# Charts
tab1, tab2, tab3, tab4 = st.tabs(["Trends", "Geography", "Customers", "Details"])

with tab1:
    col1, col2 = st.columns(2)
    with col1:
        daily = df.groupby(df['TransactionDate'].dt.date).size()
        fig = px.line(x=daily.index, y=daily.values, title="Daily Transactions")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.histogram(df, x='TransactionAmount (INR)', title="Amount Distribution")
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        loc_counts = df['CustLocation'].value_counts().head(10)
        fig = px.bar(x=loc_counts.values, y=loc_counts.index, orientation='h', title="Top Locations")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        loc_amount = df.groupby('CustLocation')['TransactionAmount (INR)'].sum().nlargest(10)
        fig = px.pie(values=loc_amount.values, names=loc_amount.index, title="Amount by Location")
        st.plotly_chart(fig, use_container_width=True)

with tab3:
    col1, col2 = st.columns(2)
    with col1:
        gender = df['CustGender'].value_counts()
        fig = px.pie(values=gender.values, names=gender.index, title="Gender Distribution")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.box(df, y='CustAccountBalance', title="Account Balances")
        st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.dataframe(df.head(100), use_container_width=True)
    st.write(f"Dataset shape: {df.shape}")
