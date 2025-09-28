import os
import streamlit as st
from dotenv import load_dotenv
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging

# Load environment variables
load_dotenv()

def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

def load_api_keys():
    """Load API keys from environment or Streamlit secrets"""
    api_keys = {}
    
    # Try to get from Streamlit secrets first
    try:
        api_keys['GOOGLE_API_KEY'] = st.secrets.get("GOOGLE_API_KEY", os.getenv("GOOGLE_API_KEY"))
    except:
        api_keys['GOOGLE_API_KEY'] = os.getenv("GOOGLE_API_KEY")
    
    return api_keys

def format_currency(value, currency="USD"):
    """Format currency values"""
    if value is None or pd.isna(value):
        return "N/A"
    
    if abs(value) >= 1e9:
        return f"${value/1e9:.2f}B"
    elif abs(value) >= 1e6:
        return f"${value/1e6:.2f}M"
    elif abs(value) >= 1e3:
        return f"${value/1e3:.2f}K"
    else:
        return f"${value:.2f}"

def format_percentage(value):
    """Format percentage values"""
    if value is None or pd.isna(value):
        return "N/A"
    return f"{value:.2f}%"

def calculate_portfolio_metrics(portfolio_data):
    """Calculate portfolio metrics"""
    if not portfolio_data:
        return {}
    
    total_value = sum(item.get('value', 0) for item in portfolio_data.values())
    total_change = sum(item.get('change_24h', 0) * item.get('value', 0) for item in portfolio_data.values())
    
    if total_value > 0:
        total_change_pct = (total_change / total_value) * 100
    else:
        total_change_pct = 0
    
    return {
        'total_value': total_value,
        'total_change': total_change,
        'total_change_pct': total_change_pct,
        'num_assets': len(portfolio_data)
    }

def validate_ticker(ticker, asset_type):
    """Validate ticker format"""
    if not ticker:
        return False
    
    ticker = ticker.strip().upper()
    
    if asset_type == "stocks":
        # Basic stock ticker validation
        return len(ticker) <= 5 and ticker.isalpha()
    elif asset_type == "crypto":
        # Crypto IDs are usually lowercase with hyphens
        return len(ticker) > 0
    
    return False

def get_date_range(period):
    """Get date range for given period"""
    end_date = datetime.now()
    
    if period == "1M":
        start_date = end_date - timedelta(days=30)
    elif period == "3M":
        start_date = end_date - timedelta(days=90)
    elif period == "6M":
        start_date = end_date - timedelta(days=180)
    elif period == "1Y":
        start_date = end_date - timedelta(days=365)
    else:
        start_date = end_date - timedelta(days=180)  # Default
    
    return start_date, end_date

def safe_divide(a, b, default=0):
    """Safe division with default value"""
    try:
        if b == 0:
            return default
        return a / b
    except:
        return default

def calculate_volatility(prices, window=30):
    """Calculate price volatility"""
    if len(prices) < window:
        return 0
    
    returns = pd.Series(prices).pct_change().dropna()
    return returns.rolling(window=window).std().iloc[-1] * np.sqrt(252) * 100  # Annualized

def detect_trend(prices, window=20):
    """Detect price trend"""
    if len(prices) < window:
        return "Neutral"
    
    recent_prices = prices[-window:]
    slope = np.polyfit(range(len(recent_prices)), recent_prices, 1)[0]
    
    if slope > 0.01:
        return "Uptrend"
    elif slope < -0.01:
        return "Downtrend"
    else:
        return "Sideways"

def create_sample_data():
    """Create sample data for demo mode"""
    dates = pd.date_range(start='2023-01-01', end='2024-01-01', freq='D')
    
    # Generate sample price data
    np.random.seed(42)
    prices = 100 + np.cumsum(np.random.randn(len(dates)) * 0.5)
    
    df = pd.DataFrame({
        'timestamp': dates,
        'Close': prices,
        'Open': prices * (1 + np.random.randn(len(dates)) * 0.01),
        'High': prices * (1 + np.abs(np.random.randn(len(dates))) * 0.02),
        'Low': prices * (1 - np.abs(np.random.randn(len(dates))) * 0.02),
        'Volume': np.random.randint(1000000, 10000000, len(dates))
    })
    
    return df

def cache_key_generator(*args, **kwargs):
    """Generate cache key from arguments"""
    key_parts = []
    for arg in args:
        key_parts.append(str(arg))
    for k, v in sorted(kwargs.items()):
        key_parts.append(f"{k}={v}")
    return "_".join(key_parts)

def handle_api_error(error, context="API call"):
    """Handle API errors gracefully"""
    error_msg = str(error)
    
    if "rate limit" in error_msg.lower():
        st.warning(f"Rate limit exceeded for {context}. Please try again later.")
    elif "api key" in error_msg.lower():
        st.error(f"Invalid API key for {context}. Please check your configuration.")
    elif "not found" in error_msg.lower():
        st.error(f"Data not found for {context}. Please check the ticker symbol.")
    else:
        st.error(f"Error in {context}: {error_msg}")

def display_disclaimer():
    """Display financial disclaimer"""
    st.sidebar.markdown("""
    ---
    **⚠️ Disclaimer**
    
    This dashboard is for educational and informational purposes only. 
    It does not constitute financial advice. Always do your own research 
    and consult with financial professionals before making investment decisions.
    
    Past performance does not guarantee future results.
    """)

@st.cache_data(ttl=300)  # Cache for 5 minutes
def cached_api_call(func, *args, **kwargs):
    """Generic cached API call wrapper"""
    return func(*args, **kwargs)