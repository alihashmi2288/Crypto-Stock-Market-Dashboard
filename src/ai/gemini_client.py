import os
import google.generativeai as genai
import json
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class GeminiClient:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY") or "AIzaSyDAxCrEHjdCZ7tgQaTYLS6qF2SvIHZq8xY"
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        else:
            self.model = None
            logger.warning("No Gemini API key provided")

    def generate_text(self, prompt: str, max_tokens: int = 512) -> str:
        """Generate text using Gemini API"""
        if not self.model:
            return "Gemini API not configured. Please provide GOOGLE_API_KEY."
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=max_tokens,
                    temperature=0.7,
                )
            )
            return response.text
        except Exception as e:
            logger.error(f"Error generating text with Gemini: {e}")
            return f"Error: {str(e)}"

    def analyze_market_sentiment(self, ticker: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze market sentiment for a given ticker"""
        prompt = f"""Analyze {ticker} with this data:
- Price: ${data.get('close', 0):.2f}
- SMA20: ${data.get('sma20', 0):.2f}
- RSI: {data.get('rsi14', 50):.1f}
- 24h change: {data.get('change_24h', 0):.2f}%

Respond with valid JSON only:
{{
  "sentiment": "Bullish",
  "reasons": ["reason 1", "reason 2"],
  "outlook": "7-day outlook",
  "confidence": "High"
}}"""

        response = self.generate_text(prompt, max_tokens=300)
        
        try:
            clean_response = response.strip()
            if clean_response.startswith('```json'):
                clean_response = clean_response.replace('```json', '').replace('```', '').strip()
            
            result = json.loads(clean_response)
            return result
                
        except (json.JSONDecodeError, ValueError):
            if 'bullish' in response.lower():
                sentiment = 'Bullish'
            elif 'bearish' in response.lower():
                sentiment = 'Bearish'
            else:
                sentiment = 'Neutral'
                
            return {
                "sentiment": sentiment,
                "reasons": [f"RSI: {data.get('rsi14', 50):.1f}", f"24h change: {data.get('change_24h', 0):.2f}%"],
                "outlook": f"Based on current indicators for {ticker}",
                "confidence": "Medium"
            }

    def explain_indicator(self, indicator_name: str, value: float, ticker: str) -> str:
        """Explain what an indicator value means"""
        prompt = f"""Explain what a {indicator_name} of {value} means for {ticker}. 
Keep the explanation under 100 words and focus on practical implications for traders."""
        
        return self.generate_text(prompt, max_tokens=150)

    def explain_forecast(self, ticker: str, forecast_data: Dict[str, Any]) -> str:
        """Explain LSTM model forecast"""
        prompt = f"""We produced a numerical forecast for {ticker} for the next {forecast_data.get('days', 7)} days using an LSTM model.
Current price: ${forecast_data.get('current_price', 'N/A')}
Predicted price: ${forecast_data.get('predicted_price', 'N/A')}

Explain in plain language:
1) How the model works (inputs, lookback)
2) Key caveats and risks
3) What traders should watch for

Keep it under 150 words."""
        
        return self.generate_text(prompt, max_tokens=200)