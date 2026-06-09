import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

# Configuración de página
st.set_page_config(layout="wide", page_title="Buscador de Activos - TFM")

# Cabecera Académica
st.markdown("""
    <div style="font-family: monospace; color: #8b949e; border-bottom: 1px solid #30363d; padding-bottom: 10px; margin-bottom: 20px;">
        TFM: Máster en Economía, Finanzas y Computación | <b>Alumno:</b> Juan Pablo Ortiz Acosta | <b>Tutor:</b> Luis Alberiko Gil Alaña
    </div>
    """, unsafe_allow_html=True)

st.title("🔍 Buscador de Activos Financieros")

# --- SIDEBAR ---
ticker = st.sidebar.text_input("Ticker del Activo", value="AAPL").upper()
start_date = st.sidebar.date_input("Desde", datetime.now() - timedelta(days=365))
end_date = st.sidebar.date_input("Hasta", datetime.now())
interval = st.sidebar.selectbox("Intervalo", ["1d", "1wk", "1mo"])

btn_mostrar = st.sidebar.button("📊 Mostrar en Terminal")

# --- LÓGICA DE DATOS ---
if btn_mostrar:
    with st.spinner(f'Consultando datos de {ticker}...'):
        try:
            df = yf.download(ticker, start=start_date, end=end_date, interval=interval, progress=False)
            
            # APLANAR MULTI-INDEX para evitar errores de Series
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

            if not df.empty:
                # Cálculos
                last_price = float(df['Close'].iloc[-1].item() if hasattr(df['Close'].iloc[-1], 'item') else df['Close'].iloc[-1])
                prev_price = float(df['Close'].iloc[-2].item() if hasattr(df['Close'].iloc[-2], 'item') else df['Close'].iloc[-2])
                delta = ((last_price - prev_price) / prev_price) * 100
                
                # KPIs SUPERIORES
                m1, m2, m3 = st.columns(3)
                m1.metric(f"PRECIO {ticker}", f"${last_price:,.2f}", f"{delta:+.2f}%")
                m2.metric("VOLUMEN", f"{int(df['Volume'].iloc[-1]):,}")
                m3.metric("MÁXIMO", f"${float(df['High'].max()):,.2f}")

                st.markdown("---")

                # --- AQUÍ AGREGAS LA ESTRUCTURA DE COLUMNAS (Gráfico + Tabla) ---
                col_chart, col_data = st.columns([2, 1]) 

                with col_chart:
                    st.subheader(f"Evolución de {ticker}")
                    st.line_chart(df['Close'])

                with col_data:
                    st.subheader("Datos Históricos")
                    # Ordenamos de más reciente a más antiguo
                    st.dataframe(df.sort_index(ascending=False), use_container_width=True)

                # --- DESCARGA ---
                st.markdown("---")
                csv = df.to_csv().encode('utf-8')
                st.download_button("📥 Descargar CSV completo", csv, f"{ticker}_datos.csv", "text/csv")
            
            else:
                st.error("No se encontraron datos. Revisa el Ticker.")
        except Exception as e:
            st.error(f"Error técnico: {e}")