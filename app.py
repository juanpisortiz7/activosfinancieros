import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

# Configuración de página estilo Dashboard
st.set_page_config(layout="wide", page_title="FinPulse Terminal")
st.title("⚡ FinPulse Terminal")

# Sidebar - Controles
st.sidebar.header("Parámetros")
ticker = st.sidebar.text_input("Ticker", "AAPL")
period = st.sidebar.selectbox("Periodo", ["1mo", "3mo", "6mo", "1y"])

# Lógica de datos
@st.cache_data
def get_data(ticker, period):
    df = yf.Ticker(ticker).history(period=period)
    return df

if st.sidebar.button("Cargar Datos"):
    df = get_data(ticker, period)
    
    # KPIs estilo Bloomberg
    col1, col2, col3 = st.columns(3)
    col1.metric("Precio Cierre", f"{df['Close'].iloc[-1]:.2f}")
    col2.metric("Volumen", f"{df['Volume'].iloc[-1]:,}")
    
    # Gráfico profesional
    fig = go.Figure(data=[go.Candlestick(x=df.index,
                    open=df['Open'], high=df['High'],
                    low=df['Low'], close=df['Close'])])
    fig.update_layout(template="plotly_dark", title=f"Evolución {ticker}")
    st.plotly_chart(fig, use_container_width=True)

    # Botón Descargar
    csv = df.to_csv().encode('utf-8')
    st.download_button("Descargar CSV", csv, f"{ticker}_data.csv", "text/csv")