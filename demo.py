#!/usr/bin/env python3
"""
Demo script to test core functionality of the Market Dashboard
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data.fetcher import fetch_stock_history, fetch_crypto_history, get_popular_stocks, get_popular_cryptos
from indicators import add_all_indicators
from ai.gemini_client import GeminiClient
import pandas as pd

def test_data_fetching():
    """Test data fetching functionality"""
    print("Testing Data Fetching...")
    
    # Test stock data
    print("  Fetching AAPL stock data...")
    stock_df = fetch_stock_history("AAPL", period="1mo")
    if not stock_df.empty:
        print(f"    Success: Got {len(stock_df)} days of AAPL data")
        print(f"    Latest close: ${float(stock_df['Close'].iloc[-1]):.2f}")
    else:
        print("    Failed to fetch AAPL data")
    
    # Test crypto data
    print("  Fetching Bitcoin data...")
    crypto_df = fetch_crypto_history("bitcoin", days=30)
    if not crypto_df.empty:
        print(f"    Success: Got {len(crypto_df)} days of Bitcoin data")
        print(f"    Latest close: ${float(crypto_df['Close'].iloc[-1]):.2f}")
    else:
        print("    Failed to fetch Bitcoin data")

def test_indicators():
    """Test technical indicators"""
    print("\nTesting Technical Indicators...")
    
    # Create sample data
    dates = pd.date_range('2023-01-01', periods=100, freq='D')
    prices = [100 + i * 0.5 for i in range(100)]  # Simple uptrend
    
    df = pd.DataFrame({
        'timestamp': dates,
        'Close': prices,
        'Open': [p * 0.99 for p in prices],
        'High': [p * 1.02 for p in prices],
        'Low': [p * 0.98 for p in prices],
        'Volume': [1000000] * 100
    })
    
    # Add indicators
    df_with_indicators = add_all_indicators(df)
    
    if 'RSI' in df_with_indicators.columns:
        latest_rsi = df_with_indicators['RSI'].iloc[-1]
        print(f"  RSI calculated: {latest_rsi:.2f}")
    
    if 'SMA_20' in df_with_indicators.columns:
        latest_sma = df_with_indicators['SMA_20'].iloc[-1]
        print(f"  SMA(20) calculated: ${latest_sma:.2f}")

def test_ai_client():
    """Test AI client (if API key available)"""
    print("\nTesting AI Client...")
    
    client = GeminiClient()
    if client.model:
        print("  Gemini client initialized successfully")
        
        # Test simple analysis
        test_data = {
            'close': 150.0,
            'sma20': 148.0,
            'ema50': 145.0,
            'rsi14': 65.0,
            'change_24h': 2.5
        }
        
        try:
            sentiment = client.analyze_market_sentiment("AAPL", test_data)
            print(f"  Sentiment analysis: {sentiment.get('sentiment', 'N/A')}")
        except Exception as e:
            print(f"  Sentiment analysis failed: {e}")
    else:
        print("  Gemini API key not configured - AI features disabled")

def main():
    """Run all tests"""
    print("Market Dashboard Demo")
    print("=" * 50)
    
    # Test core functionality
    test_data_fetching()
    test_indicators()
    test_ai_client()
    
    print("\n" + "=" * 50)
    print("Demo completed!")
    print("\nNext steps:")
    print("1. Set up your Gemini API key in .env file")
    print("2. Run: streamlit run app.py")
    print("3. Open http://localhost:8501 in your browser")
    print("\nPopular tickers to try:")
    print(f"   Stocks: {', '.join(get_popular_stocks()[:5])}")
    print(f"   Crypto: {', '.join(get_popular_cryptos()[:5])}")

if __name__ == "__main__":
    main()