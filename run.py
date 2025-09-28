#!/usr/bin/env python3
"""
Startup script for the Market Dashboard
"""

import os
import sys
import subprocess
from pathlib import Path

def check_requirements():
    """Check if all requirements are installed"""
    try:
        import streamlit
        import pandas
        import numpy
        import yfinance
        import pycoingecko
        import plotly
        import tensorflow
        import google.generativeai
        print("✅ All required packages are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing package: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def check_api_keys():
    """Check if API keys are configured"""
    from dotenv import load_dotenv
    load_dotenv()
    
    gemini_key = os.getenv("GOOGLE_API_KEY")
    if gemini_key:
        print("✅ Gemini API key found")
    else:
        print("⚠️ Gemini API key not found - AI features will be disabled")
        print("   Get your free API key from: https://makersuite.google.com/app/apikey")
        print("   Add it to .env file: GOOGLE_API_KEY=your_key_here")

def main():
    """Main startup function"""
    print("🚀 Starting Market Dashboard...")
    print("=" * 50)
    
    # Check requirements
    if not check_requirements():
        return
    
    # Check API keys
    check_api_keys()
    
    print("\n📊 Dashboard Features:")
    print("• Live stock and crypto data")
    print("• Technical indicators (SMA, EMA, RSI, MACD)")
    print("• AI-powered market sentiment analysis")
    print("• LSTM price predictions")
    print("• Portfolio tracking")
    print("• Interactive charts")
    
    print("\n🌐 Starting Streamlit server...")
    print("Dashboard will be available at: http://localhost:8501")
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Start Streamlit
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.port=8501",
            "--server.headless=false",
            "--browser.gatherUsageStats=false"
        ])
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped")

if __name__ == "__main__":
    main()