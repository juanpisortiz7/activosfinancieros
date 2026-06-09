import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

# --- CONFIGURACIÓN ---
st.set_page_config(layout="wide", page_title="FinPulse Terminal")

st.markdown("""
    <style>
    .academic-header { font-family: monospace; color: #8b949e; border-bottom: 1px solid #30363d; padding-bottom: 10px; margin-bottom: 20px; }
    </style>
    """, unsafe_allow_html=True)

# --- CABECERA ---
st.markdown("""
    <div class="academic-header">
        TFM: Máster en Economía Finanzas y Computacíon | <b>Alumno:</b> Juan Pablo Ortiz Acosta | <b>Tutor:</b> Luis Alberiko Gil Alaña
    """, unsafe_allow_html=True)

st.title("🔍 Buscador de Activos Financieros")

# --- SIDEBAR ---
ticker = st.sidebar.text_input("Ticker del Activo", value="AAPL").upper()
start_date = st.sidebar.date_input("Desde", datetime.now() - timedelta(days=365))
end_date = st.sidebar.date_input("Hasta", datetime.now())
interval = st.sidebar.selectbox("Intervalo", ["1d", "1wk", "1mo"])

if st.sidebar.button("Mostrar en Terminal"):
    with st.spinner(f'Descargando datos de {ticker}...'):
        # CORRECCIÓN: Manejo robusto de la descarga
        df = yf.download(ticker, start=start_date, end=end_date, interval=interval, progress=False)
        
        if df.empty:
            st.error("No se encontraron datos. Intenta con otro rango de fechas o ticker.")
        else:
            # Cálculo seguro de métricas
            last_price = df['Close'].iloc[-1]
            
            # Si hay al menos 2 datos, calculamos la variación, si no, mostramos 0
            if len(df) > 1:
                prev_price = df['Close'].iloc[-2]
                delta = ((last_price - prev_price) / prev_price) * 100
            else:
                delta = 0.0

            # KPIs
            m1, m2, m3 = st.columns(3)
            m1.metric(f"PRECIO {ticker}", f"${float(last_price):,.2f}", f"{float(delta):+.2f}%")
            m2.metric("VOLUMEN", f"{int(df['Volume'].iloc[-1]):,}")
            
            # Gráfico
            st.line_chart(df['Close'])

            # Botón Descarga
            csv = df.to_csv().encode('utf-8')
            st.download_button("📥 Descargar CSV", csv, f"{ticker}_datos.csv", "text/csv")