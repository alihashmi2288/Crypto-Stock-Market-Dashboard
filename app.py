import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import sys

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data.fetcher import (
    fetch_stock_history, fetch_stock_quote, 
    fetch_crypto_history, fetch_crypto_quote,
    get_popular_stocks, get_popular_cryptos
)
from indicators import add_all_indicators
from ai.gemini_client import GeminiClient
from model.predict import PricePredictor
from ui.ui_components import (
    create_price_card, create_candlestick_chart, 
    create_prediction_chart, display_market_sentiment,
    create_portfolio_chart, create_metric_cards
)
from utils import (
    setup_logging, load_api_keys, format_currency, 
    calculate_portfolio_metrics, display_disclaimer
)

# Page config
st.set_page_config(
    page_title="Crypto & Stock Market Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Setup
setup_logging()

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
        background: linear-gradient(90deg, #1f77b4, #ff7f0e);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .stAlert > div {
        padding: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Header
    st.markdown('<h1 class="main-header">📈 Crypto & Stock Market Dashboard</h1>', unsafe_allow_html=True)
    
    # Load API keys
    api_keys = load_api_keys()
    
    # Initialize clients
    gemini_client = GeminiClient(api_keys.get('GOOGLE_API_KEY'))
    predictor = PricePredictor()
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Asset type selection
        asset_type = st.selectbox(
            "Select Asset Type",
            ["Stocks", "Crypto"],
            key="asset_type"
        )
        
        # Ticker selection
        if asset_type == "Stocks":
            popular_tickers = get_popular_stocks()
            default_ticker = "AAPL"
        else:
            popular_tickers = get_popular_cryptos()
            default_ticker = "bitcoin"
        
        selected_tickers = st.multiselect(
            "Select Tickers",
            options=popular_tickers,
            default=[default_ticker],
            key="tickers"
        )
        
        # Custom ticker input
        custom_ticker = st.text_input("Add Custom Ticker", key="custom_ticker")
        if custom_ticker and st.button("Add Ticker"):
            if custom_ticker not in selected_tickers:
                selected_tickers.append(custom_ticker)
                st.rerun()
        
        # Time period
        time_period = st.selectbox(
            "Time Period",
            ["1M", "3M", "6M", "1Y"],
            index=2,
            key="time_period"
        )
        
        # Technical indicators
        st.subheader("Technical Indicators")
        show_sma = st.checkbox("SMA (20)", value=True)
        show_ema = st.checkbox("EMA (50)", value=True)
        show_rsi = st.checkbox("RSI", value=True)
        show_macd = st.checkbox("MACD", value=False)
        
        # AI Analysis
        st.subheader("AI Analysis")
        enable_ai = st.checkbox("Enable Gemini Analysis", value=bool(api_keys.get('GOOGLE_API_KEY')))
        enable_predictions = st.checkbox("Enable LSTM Predictions", value=True)
        
        # API Key input if not set
        if not api_keys.get('GOOGLE_API_KEY'):
            api_key_input = st.text_input("Gemini API Key", type="password")
            if api_key_input:
                gemini_client = GeminiClient(api_key_input)
                enable_ai = True
        
        # Portfolio section
        st.subheader("📊 Portfolio Tracker")
        portfolio_data = {}
        
        if st.checkbox("Enable Portfolio Tracking"):
            num_holdings = st.number_input("Number of Holdings", min_value=1, max_value=10, value=3)
            
            for i in range(num_holdings):
                col1, col2 = st.columns(2)
                with col1:
                    holding_ticker = st.text_input(f"Asset {i+1}", key=f"holding_{i}")
                with col2:
                    holding_amount = st.number_input(f"Amount {i+1}", min_value=0.0, key=f"amount_{i}")
                
                if holding_ticker and holding_amount > 0:
                    portfolio_data[holding_ticker] = {"amount": holding_amount}
        
        display_disclaimer()
    
    # Main content
    if not selected_tickers:
        st.warning("Please select at least one ticker to analyze.")
        return
    
    # Create tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Market Analysis", "🔮 Predictions", "📊 Portfolio", "💬 AI Chat"])
    
    with tab1:
        st.header("Market Analysis")
        
        for ticker in selected_tickers:
            with st.expander(f"📊 {ticker.upper()}", expanded=True):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    # Fetch data
                    with st.spinner(f"Loading data for {ticker}..."):
                        if asset_type == "Stocks":
                            # Map period correctly for yfinance
                            period_map = {"1M": "1mo", "3M": "3mo", "6M": "6mo", "1Y": "1y"}
                            yf_period = period_map.get(time_period, "6mo")
                            df = fetch_stock_history(ticker, period=yf_period)
                            quote_data = fetch_stock_quote(ticker)
                        else:
                            days_map = {"1M": 30, "3M": 90, "6M": 180, "1Y": 365}
                            df = fetch_crypto_history(ticker, days=days_map.get(time_period, 180))
                            quote_data = fetch_crypto_quote(ticker)
                    
                    if df.empty:
                        st.error(f"No data available for {ticker}")
                        continue
                    
                    # Add technical indicators
                    df = add_all_indicators(df)
                    
                    # Create price card
                    current_price = quote_data.get('price', 0)
                    change_24h = quote_data.get('change_24h', 0)
                    volume = df['Volume'].iloc[-1] if 'Volume' in df.columns else None
                    
                    create_price_card(ticker, current_price, change_24h, volume)
                    
                    # Create chart
                    indicators = {
                        'sma': show_sma,
                        'ema': show_ema,
                        'rsi': show_rsi,
                        'macd': show_macd
                    }
                    
                    fig = create_candlestick_chart(df, ticker, indicators)
                    if fig:
                        st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    # Market metrics
                    if not df.empty:
                        latest_data = df.iloc[-1]
                        
                        metrics = {
                            "Current Price": {"value": f"${current_price:.2f}"},
                            "24h Change": {"value": f"{change_24h:.2f}%"},
                            "RSI": {"value": f"{latest_data.get('RSI', 0):.1f}"},
                            "Volume": {"value": format_currency(volume) if volume else "N/A"}
                        }
                        
                        for label, data in metrics.items():
                            st.metric(label, data["value"])
                    
                    # AI Analysis
                    if enable_ai and gemini_client.model:
                        st.subheader("🤖 AI Analysis")
                        
                        with st.spinner("Analyzing market sentiment..."):
                            analysis_data = {
                                'close': current_price,
                                'sma20': latest_data.get('SMA_20', 0),
                                'ema50': latest_data.get('EMA_50', 0),
                                'rsi14': latest_data.get('RSI', 0),
                                'change_24h': change_24h
                            }
                            
                            sentiment = gemini_client.analyze_market_sentiment(ticker, analysis_data)
                            display_market_sentiment(sentiment)
    
    with tab2:
        st.header("🔮 Price Predictions")
        
        if not enable_predictions:
            st.info("Enable LSTM Predictions in the sidebar to see forecasts.")
        else:
            for ticker in selected_tickers:
                with st.expander(f"🔮 {ticker.upper()} Forecast", expanded=True):
                    # Fetch data for prediction
                    if asset_type == "Stocks":
                        df = fetch_stock_history(ticker, period="1y")
                    else:
                        df = fetch_crypto_history(ticker, days=365)
                    
                    if df.empty:
                        st.error(f"Insufficient data for {ticker} predictions")
                        continue
                    
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        with st.spinner(f"Training model for {ticker}..."):
                            # Train or load model
                            model = predictor.train_model(ticker, df)
                            
                            if model:
                                # Make predictions
                                prediction_data = predictor.predict_prices(ticker, df, days=7)
                                
                                if prediction_data:
                                    # Create prediction chart
                                    fig = create_prediction_chart(df, prediction_data, ticker)
                                    st.plotly_chart(fig, use_container_width=True)
                                else:
                                    st.error("Failed to generate predictions")
                            else:
                                st.error("Failed to train prediction model")
                    
                    with col2:
                        if 'prediction_data' in locals() and prediction_data:
                            st.subheader("📊 Forecast Summary")
                            
                            current_price = prediction_data['current_price']
                            predicted_price = prediction_data['predictions'][-1]
                            predicted_change = prediction_data['predicted_change']
                            
                            st.metric(
                                "7-Day Forecast",
                                f"${predicted_price:.2f}",
                                f"{predicted_change:.2f}%"
                            )
                            
                            # AI explanation of forecast
                            if enable_ai and gemini_client.model:
                                with st.spinner("Generating AI explanation..."):
                                    forecast_explanation = gemini_client.explain_forecast(
                                        ticker,
                                        {
                                            'days': 7,
                                            'current_price': current_price,
                                            'predicted_price': predicted_price
                                        }
                                    )
                                    st.info(forecast_explanation)
    
    with tab3:
        st.header("📊 Portfolio Analysis")
        
        if not portfolio_data:
            st.info("Add holdings in the sidebar to track your portfolio.")
        else:
            # Calculate portfolio values
            total_value = 0
            portfolio_details = {}
            
            for ticker, holding in portfolio_data.items():
                if asset_type == "Stocks":
                    quote = fetch_stock_quote(ticker)
                else:
                    quote = fetch_crypto_quote(ticker)
                
                price = quote.get('price', 0)
                amount = holding['amount']
                value = price * amount
                change_24h = quote.get('change_24h', 0)
                
                portfolio_details[ticker] = {
                    'amount': amount,
                    'price': price,
                    'value': value,
                    'change_24h': change_24h
                }
                total_value += value
            
            # Portfolio metrics
            metrics = calculate_portfolio_metrics(portfolio_details)
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Value", format_currency(metrics['total_value']))
            with col2:
                st.metric("24h Change", f"{metrics['total_change_pct']:.2f}%")
            with col3:
                st.metric("Assets", metrics['num_assets'])
            with col4:
                st.metric("P&L", format_currency(metrics['total_change']))
            
            # Portfolio allocation chart
            if portfolio_details:
                fig = create_portfolio_chart(portfolio_details)
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
            
            # Holdings table
            st.subheader("Holdings Details")
            holdings_df = pd.DataFrame.from_dict(portfolio_details, orient='index')
            holdings_df['value'] = holdings_df['value'].apply(lambda x: f"${x:.2f}")
            holdings_df['price'] = holdings_df['price'].apply(lambda x: f"${x:.2f}")
            holdings_df['change_24h'] = holdings_df['change_24h'].apply(lambda x: f"{x:.2f}%")
            
            st.dataframe(holdings_df, use_container_width=True)
    
    with tab4:
        st.header("💬 AI Financial Assistant")
        
        if not enable_ai or not gemini_client.model:
            st.info("Configure Gemini API key in the sidebar to use AI chat.")
        else:
            # Chat interface
            if "messages" not in st.session_state:
                st.session_state.messages = []
            
            # Display chat messages
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
            
            # Chat input
            if prompt := st.chat_input("Ask about market analysis, indicators, or trading strategies..."):
                # Add user message
                st.session_state.messages.append({"role": "user", "content": prompt})
                with st.chat_message("user"):
                    st.markdown(prompt)
                
                # Generate AI response
                with st.chat_message("assistant"):
                    with st.spinner("Thinking..."):
                        # Create context-aware prompt
                        context_prompt = f"""You are a financial analysis assistant. The user is asking: "{prompt}"
                        
                        Current context:
                        - Selected tickers: {', '.join(selected_tickers)}
                        - Asset type: {asset_type}
                        - Time period: {time_period}
                        
                        Provide helpful, accurate financial information. Always include appropriate disclaimers about not providing financial advice."""
                        
                        response = gemini_client.generate_text(context_prompt)
                        st.markdown(response)
                        
                        # Add assistant response
                        st.session_state.messages.append({"role": "assistant", "content": response})

if __name__ == "__main__":
    main()