import numpy as np
import pandas as pd
from .lstm_model import LSTMModel
import os
import logging

logger = logging.getLogger(__name__)

class PricePredictor:
    def __init__(self, model_dir="models"):
        self.model_dir = model_dir
        self.models = {}
        
    def get_model_path(self, ticker):
        """Get model file path for ticker"""
        return os.path.join(self.model_dir, f"{ticker}_lstm")
    
    def train_model(self, ticker, df, retrain=False):
        """Train or load model for ticker"""
        model_path = self.get_model_path(ticker)
        
        # Check if model exists and we don't want to retrain
        if not retrain and os.path.exists(f"{model_path}_model.h5"):
            model = LSTMModel()
            if model.load_model(model_path):
                self.models[ticker] = model
                logger.info(f"Loaded existing model for {ticker}")
                return model
        
        # Train new model
        logger.info(f"Training new model for {ticker}")
        model = LSTMModel(seq_len=60)
        
        try:
            training_results = model.train(df, epochs=50, batch_size=32)
            
            # Save model
            os.makedirs(self.model_dir, exist_ok=True)
            model.save_model(model_path)
            
            self.models[ticker] = model
            
            logger.info(f"Model trained for {ticker}. Test loss: {training_results['test_loss']}")
            return model
            
        except Exception as e:
            logger.error(f"Failed to train model for {ticker}: {e}")
            return None
    
    def predict_prices(self, ticker, df, days=7):
        """Predict future prices for ticker"""
        if ticker not in self.models:
            logger.warning(f"No model found for {ticker}")
            return None
        
        model = self.models[ticker]
        
        try:
            # Get recent price data
            if 'Close' not in df.columns:
                logger.error(f"No Close price data for {ticker}")
                return None
            
            recent_prices = df['Close'].values
            
            if len(recent_prices) < model.seq_len:
                logger.error(f"Not enough data for prediction. Need {model.seq_len}, got {len(recent_prices)}")
                return None
            
            # Make predictions
            predictions = model.predict_sequence(recent_prices, n_steps=days)
            
            # Create future dates
            last_date = df['timestamp'].iloc[-1] if 'timestamp' in df.columns else pd.Timestamp.now()
            future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=days, freq='D')
            
            # Calculate confidence intervals (simple approach using recent volatility)
            recent_returns = df['Close'].pct_change().dropna()
            volatility = recent_returns.std()
            
            confidence_upper = predictions * (1 + 2 * volatility)
            confidence_lower = predictions * (1 - 2 * volatility)
            
            return {
                'dates': future_dates,
                'predictions': predictions,
                'confidence_upper': confidence_upper,
                'confidence_lower': confidence_lower,
                'current_price': recent_prices[-1],
                'predicted_change': ((predictions[-1] / recent_prices[-1]) - 1) * 100
            }
            
        except Exception as e:
            logger.error(f"Error predicting prices for {ticker}: {e}")
            return None
    
    def backtest_model(self, ticker, df, test_days=30):
        """Backtest model performance"""
        if ticker not in self.models:
            return None
        
        model = self.models[ticker]
        
        try:
            # Split data for backtesting
            train_data = df.iloc[:-test_days]
            test_data = df.iloc[-test_days:]
            
            predictions = []
            actuals = []
            
            # Rolling predictions
            for i in range(len(test_data)):
                if i == 0:
                    recent_data = train_data['Close'].values
                else:
                    recent_data = df.iloc[:-(test_days-i)]['Close'].values
                
                if len(recent_data) >= model.seq_len:
                    pred = model.predict_sequence(recent_data, n_steps=1)[0]
                    predictions.append(pred)
                    actuals.append(test_data.iloc[i]['Close'])
            
            if len(predictions) > 0:
                # Calculate metrics
                mse = np.mean((np.array(predictions) - np.array(actuals)) ** 2)
                mae = np.mean(np.abs(np.array(predictions) - np.array(actuals)))
                mape = np.mean(np.abs((np.array(actuals) - np.array(predictions)) / np.array(actuals))) * 100
                
                return {
                    'predictions': predictions,
                    'actuals': actuals,
                    'mse': mse,
                    'mae': mae,
                    'mape': mape,
                    'rmse': np.sqrt(mse)
                }
            
        except Exception as e:
            logger.error(f"Error backtesting model for {ticker}: {e}")
        
        return None
    
    def get_model_info(self, ticker):
        """Get model information"""
        if ticker not in self.models:
            return None
        
        model = self.models[ticker]
        return {
            'is_trained': model.is_trained,
            'sequence_length': model.seq_len,
            'features': model.features
        }