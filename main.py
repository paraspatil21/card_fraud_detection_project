import streamlit as st
from app_enhanced_dashboard import FraudDashboard

def main():
    st.set_page_config(
        page_title="Financial Fraud Analytics Platform",
        page_icon="🔍",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Add custom CSS for enhanced styling
    st.markdown('''
    <style>
    .main-header {
        font-size: 4rem;
        background: linear-gradient(45deg, #FF6B6B, #4ECDC4, #45B7D1, #96CEB4, #FFEAA7);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
        text-shadow: 0 0 10px rgba(255,255,255,0.3);
    }
    
    .section-header {
        font-size: 2rem;
        color: #4ECDC4;
        border-bottom: 2px solid #4ECDC4;
        padding-bottom: 0.5rem;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 15px 0 rgba(0,0,0,0.2);
    }
    
    .stButton>button {
        background: linear-gradient(45deg, #FF6B6B, #4ECDC4);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.5rem 2rem;
        font-weight: bold;
    }
    </style>
    ''', unsafe_allow_html=True)
    
    # Initialize dashboard
    dashboard = FraudDashboard()
    dashboard.run()

if __name__ == "__main__":
    main()
