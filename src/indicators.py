import pandas as pd
import numpy as np

def sma(df, period=20, price_col='Close'):
    """Simple Moving Average"""
    return df[price_col].rolling(period).mean()

def ema(df, period=20, price_col='Close'):
    """Exponential Moving Average"""
    return df[price_col].ewm(span=period, adjust=False).mean()

def rsi(df, period=14, price_col='Close'):
    """Relative Strength Index"""
    delta = df[price_col].diff()
    up = delta.clip(lower=0)
    down = -1 * delta.clip(upper=0)
    ma_up = up.ewm(com=period-1, adjust=False).mean()
    ma_down = down.ewm(com=period-1, adjust=False).mean()
    rs = ma_up / ma_down
    return 100 - (100 / (1 + rs))

def macd(df, fast=12, slow=26, signal=9, price_col='Close'):
    """MACD (Moving Average Convergence Divergence)"""
    ema_fast = df[price_col].ewm(span=fast).mean()
    ema_slow = df[price_col].ewm(span=slow).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal).mean()
    histogram = macd_line - signal_line
    
    return pd.DataFrame({
        'MACD': macd_line,
        'Signal': signal_line,
        'Histogram': histogram
    })

def bollinger_bands(df, period=20, std_dev=2, price_col='Close'):
    """Bollinger Bands"""
    sma_val = df[price_col].rolling(period).mean()
    std_val = df[price_col].rolling(period).std()
    
    return pd.DataFrame({
        'BB_Upper': sma_val + (std_val * std_dev),
        'BB_Middle': sma_val,
        'BB_Lower': sma_val - (std_val * std_dev)
    })

def add_all_indicators(df, price_col='Close'):
    """Add all technical indicators to dataframe"""
    if df.empty or price_col not in df.columns:
        return df
    
    # Moving averages
    df['SMA_20'] = sma(df, 20, price_col)
    df['SMA_50'] = sma(df, 50, price_col)
    df['EMA_20'] = ema(df, 20, price_col)
    df['EMA_50'] = ema(df, 50, price_col)
    
    # RSI
    df['RSI'] = rsi(df, 14, price_col)
    
    # MACD
    macd_data = macd(df, price_col=price_col)
    df = pd.concat([df, macd_data], axis=1)
    
    # Bollinger Bands
    bb_data = bollinger_bands(df, price_col=price_col)
    df = pd.concat([df, bb_data], axis=1)
    
    return df