"""Curated prompts for Gemini AI analysis"""

MARKET_SENTIMENT_PROMPT = """You are a financial analyst assistant. Given the recent price series and technical indicators for {ticker}:
- Close price: ${close}
- SMA20: ${sma20}
- EMA50: ${ema50} 
- RSI14: {rsi14}
- 24h change: {change_24h}%

Provide:
1) A concise market sentiment (Bullish / Bearish / Neutral)
2) Key reasons (2-3) referencing indicators
3) Short-term outlook for next 7 days with confidence (Low/Med/High)

Return in JSON: {{"sentiment": "...", "reasons":[...], "outlook":"...", "confidence":"..."}}"""

INDICATOR_EXPLANATION_PROMPT = """Explain what an RSI of {rsi_value} means for {ticker} and whether it suggests overbought or oversold conditions. Keep answer <= 100 words."""

FORECAST_EXPLANATION_PROMPT = """We produced a numerical forecast for {ticker} for the next {n_days} days using an LSTM model. 
Current price: ${current_price}
Predicted price: ${predicted_price}

Explain in plain language:
1) How the model arrived at the prediction (inputs, lookback size)
2) What indicators support or contradict the forecast
3) Key caveats and potential market events to watch for

Keep it under 150 words."""

RISK_ANALYSIS_PROMPT = """Analyze the risk factors for {ticker} based on:
- Current price: ${price}
- Volatility: {volatility}%
- RSI: {rsi}
- Market trend: {trend}

Provide risk assessment (Low/Medium/High) and key risk factors to monitor."""

PORTFOLIO_ANALYSIS_PROMPT = """Analyze this portfolio:
{portfolio_data}

Total value: ${total_value}
24h change: {total_change}%

Provide:
1) Portfolio health assessment
2) Diversification analysis  
3) Risk level
4) Recommendations for rebalancing"""