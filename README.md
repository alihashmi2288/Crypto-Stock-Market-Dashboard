# 📈 Crypto & Stock Market Dashboard

A comprehensive real-time market analysis dashboard built with Streamlit, featuring live data, technical indicators, AI-powered insights, and LSTM price predictions.

## 🚀 Features

### 📊 Market Data
- **Live Stock Data**: Real-time prices via Yahoo Finance (yfinance)
- **Crypto Data**: Live cryptocurrency data via CoinGecko API
- **Historical Charts**: Candlestick charts with technical indicators
- **Multiple Timeframes**: 1M, 3M, 6M, 1Y analysis periods

### 📈 Technical Analysis
- **Moving Averages**: SMA(20), EMA(50)
- **Momentum Indicators**: RSI(14), MACD
- **Volatility**: Bollinger Bands
- **Volume Analysis**: Trading volume visualization

### 🤖 AI-Powered Insights
- **Market Sentiment**: Bullish/Bearish/Neutral analysis via Google Gemini
- **Indicator Explanations**: AI-powered explanations of technical indicators
- **Risk Assessment**: Automated risk analysis and recommendations

### 🔮 Price Predictions
- **LSTM Neural Networks**: Deep learning price forecasts
- **7-Day Predictions**: Short-term price predictions with confidence intervals
- **Model Backtesting**: Historical performance validation
- **Prediction Explanations**: AI explanations of forecast methodology

### 📊 Portfolio Tracking
- **Multi-Asset Portfolios**: Track stocks and crypto together
- **Real-time Valuation**: Live portfolio value updates
- **P&L Tracking**: 24h profit/loss calculations
- **Allocation Charts**: Visual portfolio distribution

### 💬 AI Chat Assistant
- **Financial Q&A**: Ask questions about markets and indicators
- **Context-Aware**: Responses based on your selected assets
- **Educational**: Learn about trading concepts and strategies

## 🛠️ Installation

### Prerequisites
- Python 3.10+
- Google Gemini API key (free from [Google AI Studio](https://makersuite.google.com/app/apikey))

### Quick Start

1. **Clone the repository**
```bash
git clone <repository-url>
cd market-dashboard
```

2. **Create virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

5. **Run the application**
```bash
streamlit run app.py
```

The dashboard will be available at `http://localhost:8501`

## 🔑 API Keys Setup

### Google Gemini API (Required for AI features)
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add to `.env` file: `GOOGLE_API_KEY=your_key_here`

### Data Sources (No API keys required)
- **Yahoo Finance**: Free via yfinance library
- **CoinGecko**: Free tier for crypto data

## 🐳 Docker Deployment

### Build and run with Docker
```bash
# Build image
docker build -t market-dashboard .

# Run container
docker run -p 8501:8501 -e GOOGLE_API_KEY=your_key_here market-dashboard
```

### Docker Compose
```yaml
version: '3.8'
services:
  dashboard:
    build: .
    ports:
      - "8501:8501"
    environment:
      - GOOGLE_API_KEY=your_key_here
    volumes:
      - ./models:/app/models
```

## 📁 Project Structure

```
market-dashboard/
├── app.py                    # Main Streamlit application
├── requirements.txt          # Python dependencies
├── Dockerfile               # Container configuration
├── README.md               # This file
├── .env.example            # Environment variables template
├── src/
│   ├── data/
│   │   └── fetcher.py      # Data fetching (yfinance, CoinGecko)
│   ├── indicators.py       # Technical indicators (SMA, RSI, MACD)
│   ├── model/
│   │   ├── lstm_model.py   # LSTM neural network implementation
│   │   └── predict.py      # Price prediction logic
│   ├── ai/
│   │   ├── gemini_client.py # Google Gemini API client
│   │   └── prompts.py      # AI prompt templates
│   ├── ui/
│   │   └── ui_components.py # Streamlit UI components
│   └── utils.py            # Utility functions
├── assets/                 # Static assets
├── tests/                  # Unit tests
└── models/                 # Saved LSTM models
```

## 🧪 Testing

Run unit tests:
```bash
python -m pytest tests/ -v
```

Test specific components:
```bash
# Test data fetching
python -m pytest tests/test_fetcher.py

# Test indicators
python -m pytest tests/test_indicators.py

# Test LSTM model
python -m pytest tests/test_lstm.py
```

## 📊 Usage Examples

### Basic Market Analysis
1. Select "Stocks" or "Crypto" in sidebar
2. Choose tickers (e.g., AAPL, TSLA for stocks or bitcoin, ethereum for crypto)
3. Select time period and technical indicators
4. View real-time charts and analysis

### AI-Powered Insights
1. Configure Gemini API key
2. Enable "Gemini Analysis" in sidebar
3. View sentiment analysis and explanations
4. Use AI chat for market questions

### Price Predictions
1. Enable "LSTM Predictions" in sidebar
2. Navigate to "Predictions" tab
3. View 7-day forecasts with confidence intervals
4. Read AI explanations of predictions

### Portfolio Tracking
1. Enable "Portfolio Tracking" in sidebar
2. Add your holdings (ticker + amount)
3. View real-time portfolio value and allocation
4. Monitor P&L and performance metrics

## ⚠️ Disclaimer

**This dashboard is for educational and informational purposes only.**

- Not financial advice
- Past performance doesn't guarantee future results
- Always do your own research
- Consult financial professionals before investing
- Use at your own risk

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Issues**: Report bugs via GitHub Issues
- **Documentation**: Check this README and code comments
- **API Limits**: Respect rate limits for free APIs

## 🔄 Updates

- **v1.0.0**: Initial release with core features
- **Future**: Real-time WebSocket data, more AI models, advanced portfolio analytics

---

**Built with ❤️ using Streamlit, TensorFlow, and Google Gemini AI**