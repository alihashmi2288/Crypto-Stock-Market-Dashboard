import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

def create_price_card(ticker, price, change_24h, volume=None):
    """Create a price display card"""
    change_color = "green" if change_24h >= 0 else "red"
    change_symbol = "+" if change_24h >= 0 else ""
    
    with st.container():
        col1, col2, col3 = st.columns([2, 2, 1])
        
        with col1:
            st.metric(
                label=ticker.upper(),
                value=f"${price:,.2f}",
                delta=f"{change_symbol}{change_24h:.2f}%"
            )
        
        with col2:
            if volume:
                st.metric(
                    label="Volume",
                    value=f"${volume:,.0f}" if volume > 1000000 else f"${volume:,.2f}"
                )

def create_candlestick_chart(df, ticker, indicators=None):
    """Create candlestick chart with technical indicators"""
    if df.empty:
        st.error("No data available for chart")
        return
    
    # Create subplots
    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        subplot_titles=(f'{ticker} Price', 'Volume', 'RSI'),
        row_heights=[0.6, 0.2, 0.2]
    )
    
    # Candlestick chart
    if all(col in df.columns for col in ['Open', 'High', 'Low', 'Close']):
        fig.add_trace(
            go.Candlestick(
                x=df['timestamp'],
                open=df['Open'],
                high=df['High'],
                low=df['Low'],
                close=df['Close'],
                name='Price'
            ),
            row=1, col=1
        )
    else:
        # Line chart if OHLC not available
        fig.add_trace(
            go.Scatter(
                x=df['timestamp'],
                y=df['Close'],
                mode='lines',
                name='Price',
                line=dict(color='blue')
            ),
            row=1, col=1
        )
    
    # Add technical indicators
    if indicators:
        if 'SMA_20' in df.columns and indicators.get('sma'):
            fig.add_trace(
                go.Scatter(
                    x=df['timestamp'],
                    y=df['SMA_20'],
                    mode='lines',
                    name='SMA 20',
                    line=dict(color='orange', width=1)
                ),
                row=1, col=1
            )
        
        if 'EMA_50' in df.columns and indicators.get('ema'):
            fig.add_trace(
                go.Scatter(
                    x=df['timestamp'],
                    y=df['EMA_50'],
                    mode='lines',
                    name='EMA 50',
                    line=dict(color='purple', width=1)
                ),
                row=1, col=1
            )
    
    # Volume chart
    if 'Volume' in df.columns:
        fig.add_trace(
            go.Bar(
                x=df['timestamp'],
                y=df['Volume'],
                name='Volume',
                marker_color='lightblue'
            ),
            row=2, col=1
        )
    
    # RSI chart
    if 'RSI' in df.columns:
        fig.add_trace(
            go.Scatter(
                x=df['timestamp'],
                y=df['RSI'],
                mode='lines',
                name='RSI',
                line=dict(color='green')
            ),
            row=3, col=1
        )
        
        # RSI threshold lines
        fig.add_hline(y=70, line_dash="dash", line_color="red", row=3, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", row=3, col=1)
    
    # Update layout
    fig.update_layout(
        height=800,
        showlegend=True,
        xaxis_rangeslider_visible=False,
        title=f"{ticker} Technical Analysis"
    )
    
    return fig

def create_prediction_chart(df, prediction_data, ticker):
    """Create price prediction chart"""
    if not prediction_data:
        st.error("No prediction data available")
        return
    
    fig = go.Figure()
    
    # Historical prices
    fig.add_trace(
        go.Scatter(
            x=df['timestamp'],
            y=df['Close'],
            mode='lines',
            name='Historical Price',
            line=dict(color='blue')
        )
    )
    
    # Predictions
    fig.add_trace(
        go.Scatter(
            x=prediction_data['dates'],
            y=prediction_data['predictions'],
            mode='lines+markers',
            name='Predicted Price',
            line=dict(color='red', dash='dash')
        )
    )
    
    # Confidence intervals
    fig.add_trace(
        go.Scatter(
            x=prediction_data['dates'],
            y=prediction_data['confidence_upper'],
            mode='lines',
            name='Upper Confidence',
            line=dict(color='rgba(255,0,0,0.3)'),
            showlegend=False
        )
    )
    
    fig.add_trace(
        go.Scatter(
            x=prediction_data['dates'],
            y=prediction_data['confidence_lower'],
            mode='lines',
            name='Lower Confidence',
            line=dict(color='rgba(255,0,0,0.3)'),
            fill='tonexty',
            fillcolor='rgba(255,0,0,0.1)',
            showlegend=False
        )
    )
    
    fig.update_layout(
        title=f"{ticker} Price Prediction",
        xaxis_title="Date",
        yaxis_title="Price ($)",
        height=500
    )
    
    return fig

def create_portfolio_chart(portfolio_data):
    """Create portfolio allocation pie chart"""
    if not portfolio_data:
        return None
    
    labels = list(portfolio_data.keys())
    values = [data['value'] for data in portfolio_data.values()]
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.3
    )])
    
    fig.update_layout(
        title="Portfolio Allocation",
        height=400
    )
    
    return fig

def display_market_sentiment(sentiment_data):
    """Display market sentiment analysis"""
    if not sentiment_data:
        st.warning("No sentiment data available")
        return
    
    sentiment = sentiment_data.get('sentiment', 'Neutral')
    confidence = sentiment_data.get('confidence', 'Low')
    
    # Compact sentiment display
    sentiment_colors = {'Bullish': '🟢', 'Bearish': '🔴', 'Neutral': '🟡'}
    
    st.markdown(f"**{sentiment_colors.get(sentiment, '🟡')} {sentiment}** ({confidence} confidence)")
    
    reasons = sentiment_data.get('reasons', [])
    if reasons:
        st.write("**Reasons:** " + ", ".join(reasons[:2]))
    
    outlook = sentiment_data.get('outlook', '')
    if outlook:
        st.write(f"**Outlook:** {outlook[:100]}..." if len(outlook) > 100 else f"**Outlook:** {outlook}")

def create_indicator_explanation_box(indicator_name, value, explanation):
    """Create explanation box for technical indicators"""
    st.info(f"""
    **{indicator_name}: {value}**
    
    {explanation}
    """)

def display_loading_spinner(message="Loading..."):
    """Display loading spinner with message"""
    with st.spinner(message):
        return st.empty()

def create_metric_cards(metrics_data):
    """Create multiple metric cards in columns"""
    if not metrics_data:
        return
    
    cols = st.columns(len(metrics_data))
    
    for i, (label, data) in enumerate(metrics_data.items()):
        with cols[i]:
            st.metric(
                label=label,
                value=data.get('value', 'N/A'),
                delta=data.get('delta', None)
            )