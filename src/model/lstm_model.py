import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error
import joblib
import os
import logging

logger = logging.getLogger(__name__)

class LSTMModel:
    def __init__(self, seq_len=60, features=1):
        self.seq_len = seq_len
        self.features = features
        self.model = None
        self.scaler = MinMaxScaler()
        self.is_trained = False
        
    def build_model(self):
        """Build LSTM model architecture"""
        model = tf.keras.Sequential([
            tf.keras.layers.Input(shape=(self.seq_len, self.features)),
            tf.keras.layers.LSTM(128, return_sequences=True, dropout=0.2),
            tf.keras.layers.LSTM(64, dropout=0.2),
            tf.keras.layers.Dense(32, activation='relu'),
            tf.keras.layers.Dense(1)
        ])
        
        model.compile(
            optimizer='adam',
            loss='mse',
            metrics=['mae']
        )
        
        self.model = model
        return model
    
    def create_sequences(self, data, seq_len=None):
        """Create sequences for LSTM training"""
        if seq_len is None:
            seq_len = self.seq_len
            
        X, y = [], []
        for i in range(len(data) - seq_len):
            X.append(data[i:i + seq_len])
            y.append(data[i + seq_len])
        
        return np.array(X), np.array(y)
    
    def prepare_data(self, df, price_col='Close', train_size=0.8):
        """Prepare data for training"""
        if df.empty or price_col not in df.columns:
            raise ValueError(f"DataFrame is empty or missing {price_col} column")
        
        # Extract price data
        prices = df[price_col].values.reshape(-1, 1)
        
        # Scale the data
        scaled_prices = self.scaler.fit_transform(prices)
        
        # Create sequences
        X, y = self.create_sequences(scaled_prices.flatten())
        
        if len(X) == 0:
            raise ValueError("Not enough data to create sequences")
        
        # Split data
        split_idx = int(len(X) * train_size)
        
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        
        # Reshape for LSTM
        X_train = X_train.reshape((X_train.shape[0], X_train.shape[1], 1))
        X_test = X_test.reshape((X_test.shape[0], X_test.shape[1], 1))
        
        return X_train, X_test, y_train, y_test
    
    def train(self, df, price_col='Close', epochs=50, batch_size=32, validation_split=0.1):
        """Train the LSTM model"""
        try:
            # Prepare data
            X_train, X_test, y_train, y_test = self.prepare_data(df, price_col)
            
            # Build model if not exists
            if self.model is None:
                self.build_model()
            
            # Callbacks
            early_stopping = tf.keras.callbacks.EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True
            )
            
            reduce_lr = tf.keras.callbacks.ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.2,
                patience=5,
                min_lr=0.0001
            )
            
            # Train model
            history = self.model.fit(
                X_train, y_train,
                epochs=epochs,
                batch_size=batch_size,
                validation_split=validation_split,
                callbacks=[early_stopping, reduce_lr],
                verbose=0
            )
            
            # Evaluate on test set
            test_loss = self.model.evaluate(X_test, y_test, verbose=0)
            
            self.is_trained = True
            
            return {
                'history': history,
                'test_loss': test_loss,
                'train_samples': len(X_train),
                'test_samples': len(X_test)
            }
            
        except Exception as e:
            logger.error(f"Error training LSTM model: {e}")
            raise
    
    def predict_sequence(self, recent_data, n_steps=7):
        """Predict future prices"""
        if not self.is_trained or self.model is None:
            raise ValueError("Model must be trained before making predictions")
        
        # Scale recent data
        scaled_data = self.scaler.transform(recent_data.reshape(-1, 1)).flatten()
        
        # Get last sequence
        if len(scaled_data) < self.seq_len:
            raise ValueError(f"Need at least {self.seq_len} data points for prediction")
        
        sequence = scaled_data[-self.seq_len:]
        predictions = []
        
        # Rolling prediction
        for _ in range(n_steps):
            # Reshape for prediction
            X = sequence[-self.seq_len:].reshape(1, self.seq_len, 1)
            
            # Predict next value
            pred = self.model.predict(X, verbose=0)[0, 0]
            predictions.append(pred)
            
            # Update sequence
            sequence = np.append(sequence, pred)
        
        # Inverse transform predictions
        predictions = np.array(predictions).reshape(-1, 1)
        predictions = self.scaler.inverse_transform(predictions).flatten()
        
        return predictions
    
    def save_model(self, filepath):
        """Save model and scaler"""
        if self.model is None:
            raise ValueError("No model to save")
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # Save model
        self.model.save(f"{filepath}_model.h5")
        
        # Save scaler
        joblib.dump(self.scaler, f"{filepath}_scaler.pkl")
        
        # Save metadata
        metadata = {
            'seq_len': self.seq_len,
            'features': self.features,
            'is_trained': self.is_trained
        }
        joblib.dump(metadata, f"{filepath}_metadata.pkl")
    
    def load_model(self, filepath):
        """Load model and scaler"""
        try:
            # Load model
            self.model = tf.keras.models.load_model(f"{filepath}_model.h5")
            
            # Load scaler
            self.scaler = joblib.load(f"{filepath}_scaler.pkl")
            
            # Load metadata
            metadata = joblib.load(f"{filepath}_metadata.pkl")
            self.seq_len = metadata['seq_len']
            self.features = metadata['features']
            self.is_trained = metadata['is_trained']
            
            return True
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False