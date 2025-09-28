import yfinance as yf
from pycoingecko import CoinGeckoAPI
import pandas as pd
from cachetools import TTLCache, cached
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

cg = CoinGeckoAPI()
cache = TTLCache(maxsize=256, ttl=60)  # cache for 60 seconds

@cached(cache)
def fetch_stock_history(ticker: str, period="6mo", interval="1d") -> pd.DataFrame:
    """Fetch stock historical data using yfinance"""
    try:
        # Try different approaches for yfinance
        stock = yf.Ticker(ticker)
        df = stock.history(period=period, interval=interval, auto_adjust=True)
        
        if df.empty:
            # Fallback: try with different period format
            period_map = {"1M": "1mo", "3M": "3mo", "6M": "6mo", "1Y": "1y"}
            mapped_period = period_map.get(period, period)
            df = stock.history(period=mapped_period, auto_adjust=True)
        
        if df.empty:
            logger.warning(f"No data found for ticker {ticker}")
            return pd.DataFrame()
            
        df = df.reset_index()
        if 'Date' in df.columns:
            df = df.rename(columns={"Date": "timestamp"})
        elif 'Datetime' in df.columns:
            df = df.rename(columns={"Datetime": "timestamp"})
        else:
            df['timestamp'] = df.index
            
        return df
    except Exception as e:
        logger.error(f"Error fetching stock data for {ticker}: {e}")
        return pd.DataFrame()

@cached(cache)
def fetch_stock_quote(ticker: str):
    """Fetch latest stock price"""
    try:
        t = yf.Ticker(ticker)
        # Try multiple methods to get current price
        info = t.history(period="5d")  # Get more days for better data
        if info.empty:
            # Fallback to basic info
            basic_info = t.info
            if 'currentPrice' in basic_info:
                return {"price": basic_info['currentPrice'], "change_24h": 0}
            return {"price": 0, "change_24h": 0}
            
        current_price = float(info['Close'].iloc[-1])
        if len(info) > 1:
            prev_price = float(info['Close'].iloc[-2])
            change_24h = ((current_price - prev_price) / prev_price) * 100
        else:
            change_24h = 0
            
        return {"price": current_price, "change_24h": change_24h}
    except Exception as e:
        logger.error(f"Error fetching stock quote for {ticker}: {e}")
        return {"price": 0, "change_24h": 0}

@cached(cache)
def fetch_crypto_history(coin_id: str, vs_currency='usd', days=180):
    """Fetch crypto historical data using CoinGecko"""
    try:
        data = cg.get_coin_market_chart_by_id(id=coin_id, vs_currency=vs_currency, days=days)
        df = pd.DataFrame(data['prices'], columns=['timestamp', 'Close'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        
        # Add volume and market cap if available
        if 'total_volumes' in data:
            volumes = pd.DataFrame(data['total_volumes'], columns=['timestamp', 'Volume'])
            volumes['timestamp'] = pd.to_datetime(volumes['timestamp'], unit='ms')
            df = df.merge(volumes, on='timestamp', how='left')
        
        return df
    except Exception as e:
        logger.error(f"Error fetching crypto data for {coin_id}: {e}")
        return pd.DataFrame()

@cached(cache)
def fetch_crypto_quote(coin_id: str):
    """Fetch latest crypto price"""
    try:
        data = cg.get_price(ids=coin_id, vs_currencies='usd', include_24hr_change=True)
        if coin_id in data:
            return {
                "price": data[coin_id]['usd'],
                "change_24h": data[coin_id].get('usd_24h_change', 0)
            }
        return {"price": 0, "change_24h": 0}
    except Exception as e:
        logger.error(f"Error fetching crypto quote for {coin_id}: {e}")
        return {"price": 0, "change_24h": 0}

def get_popular_stocks():
    """Return list of popular stock tickers"""
    return ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX', 'AMD', 'INTC']

def get_popular_cryptos():
    """Return list of popular crypto coin IDs"""
    return ['bitcoin', 'ethereum', 'solana', 'cardano', 'polkadot', 'chainlink', 'litecoin', 'avalanche-2', 'polygon', 'uniswap']