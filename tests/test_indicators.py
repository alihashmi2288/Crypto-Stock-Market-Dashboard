import unittest
import pandas as pd
import numpy as np
from src.indicators import sma, ema, rsi, macd, bollinger_bands, add_all_indicators

class TestIndicators(unittest.TestCase):
    
    def setUp(self):
        """Set up test data"""
        # Create sample price data
        dates = pd.date_range('2023-01-01', periods=100, freq='D')
        np.random.seed(42)
        prices = 100 + np.cumsum(np.random.randn(100) * 0.5)
        
        self.df = pd.DataFrame({
            'timestamp': dates,
            'Close': prices,
            'Open': prices * 0.99,
            'High': prices * 1.02,
            'Low': prices * 0.98,
            'Volume': np.random.randint(1000, 10000, 100)
        })
    
    def test_sma(self):
        """Test Simple Moving Average"""
        sma_values = sma(self.df, period=20)
        
        self.assertIsInstance(sma_values, pd.Series)
        self.assertEqual(len(sma_values), len(self.df))
        
        # First 19 values should be NaN
        self.assertTrue(pd.isna(sma_values.iloc[:19]).all())
        
        # 20th value should not be NaN
        self.assertFalse(pd.isna(sma_values.iloc[19]))
    
    def test_ema(self):
        """Test Exponential Moving Average"""
        ema_values = ema(self.df, period=20)
        
        self.assertIsInstance(ema_values, pd.Series)
        self.assertEqual(len(ema_values), len(self.df))
        
        # EMA should have fewer NaN values than SMA
        self.assertFalse(pd.isna(ema_values.iloc[19]))
    
    def test_rsi(self):
        """Test Relative Strength Index"""
        rsi_values = rsi(self.df, period=14)
        
        self.assertIsInstance(rsi_values, pd.Series)
        self.assertEqual(len(rsi_values), len(self.df))
        
        # RSI should be between 0 and 100
        valid_rsi = rsi_values.dropna()
        self.assertTrue((valid_rsi >= 0).all())
        self.assertTrue((valid_rsi <= 100).all())
    
    def test_macd(self):
        """Test MACD indicator"""
        macd_data = macd(self.df)
        
        self.assertIsInstance(macd_data, pd.DataFrame)
        self.assertIn('MACD', macd_data.columns)
        self.assertIn('Signal', macd_data.columns)
        self.assertIn('Histogram', macd_data.columns)
        
        self.assertEqual(len(macd_data), len(self.df))
    
    def test_bollinger_bands(self):
        """Test Bollinger Bands"""
        bb_data = bollinger_bands(self.df, period=20)
        
        self.assertIsInstance(bb_data, pd.DataFrame)
        self.assertIn('BB_Upper', bb_data.columns)
        self.assertIn('BB_Middle', bb_data.columns)
        self.assertIn('BB_Lower', bb_data.columns)
        
        # Upper band should be higher than lower band
        valid_data = bb_data.dropna()
        self.assertTrue((valid_data['BB_Upper'] > valid_data['BB_Lower']).all())
    
    def test_add_all_indicators(self):
        """Test adding all indicators to dataframe"""
        df_with_indicators = add_all_indicators(self.df.copy())
        
        # Check that all indicators are added
        expected_columns = [
            'SMA_20', 'SMA_50', 'EMA_20', 'EMA_50', 'RSI',
            'MACD', 'Signal', 'Histogram',
            'BB_Upper', 'BB_Middle', 'BB_Lower'
        ]
        
        for col in expected_columns:
            self.assertIn(col, df_with_indicators.columns)
    
    def test_empty_dataframe(self):
        """Test handling of empty dataframe"""
        empty_df = pd.DataFrame()
        result = add_all_indicators(empty_df)
        
        self.assertTrue(result.empty)
    
    def test_missing_close_column(self):
        """Test handling of missing Close column"""
        df_no_close = self.df.drop('Close', axis=1)
        result = add_all_indicators(df_no_close)
        
        # Should return original dataframe without indicators
        self.assertEqual(len(result.columns), len(df_no_close.columns))

if __name__ == '__main__':
    unittest.main()