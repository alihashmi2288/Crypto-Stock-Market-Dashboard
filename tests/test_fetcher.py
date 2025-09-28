import unittest
import pandas as pd
from src.data.fetcher import (
    fetch_stock_history, fetch_stock_quote,
    fetch_crypto_history, fetch_crypto_quote,
    get_popular_stocks, get_popular_cryptos
)

class TestFetcher(unittest.TestCase):
    
    def test_fetch_stock_history(self):
        """Test stock history fetching"""
        df = fetch_stock_history("AAPL", period="1mo")
        
        self.assertIsInstance(df, pd.DataFrame)
        if not df.empty:
            self.assertIn('Close', df.columns)
            self.assertIn('timestamp', df.columns)
            self.assertGreater(len(df), 0)
    
    def test_fetch_stock_quote(self):
        """Test stock quote fetching"""
        quote = fetch_stock_quote("AAPL")
        
        self.assertIsInstance(quote, dict)
        self.assertIn('price', quote)
        self.assertIsInstance(quote['price'], (int, float))
    
    def test_fetch_crypto_history(self):
        """Test crypto history fetching"""
        df = fetch_crypto_history("bitcoin", days=30)
        
        self.assertIsInstance(df, pd.DataFrame)
        if not df.empty:
            self.assertIn('Close', df.columns)
            self.assertIn('timestamp', df.columns)
            self.assertGreater(len(df), 0)
    
    def test_fetch_crypto_quote(self):
        """Test crypto quote fetching"""
        quote = fetch_crypto_quote("bitcoin")
        
        self.assertIsInstance(quote, dict)
        self.assertIn('price', quote)
        self.assertIsInstance(quote['price'], (int, float))
    
    def test_get_popular_stocks(self):
        """Test popular stocks list"""
        stocks = get_popular_stocks()
        
        self.assertIsInstance(stocks, list)
        self.assertGreater(len(stocks), 0)
        self.assertIn('AAPL', stocks)
    
    def test_get_popular_cryptos(self):
        """Test popular cryptos list"""
        cryptos = get_popular_cryptos()
        
        self.assertIsInstance(cryptos, list)
        self.assertGreater(len(cryptos), 0)
        self.assertIn('bitcoin', cryptos)
    
    def test_invalid_ticker(self):
        """Test handling of invalid tickers"""
        df = fetch_stock_history("INVALID_TICKER_XYZ")
        self.assertTrue(df.empty)
        
        quote = fetch_stock_quote("INVALID_TICKER_XYZ")
        self.assertEqual(quote['price'], 0)

if __name__ == '__main__':
    unittest.main()