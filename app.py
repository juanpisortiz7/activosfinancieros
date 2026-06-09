import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

# Configuración de página
st.set_page_config(layout="wide", page_title="Buscador de Activos - TFM")

# Cabecera Académica
st.markdown("""
    <div style="font-family: monospace; color: #8b949e; border-bottom: 1px solid #30363d; padding-bottom: 10px; margin-bottom: 20px;">
        TFM: Máster en Finanzas y Tecnología | <b>Alumno:</b> [Tu Nombre] | <b>Tutor:</b> [Nombre del Tutor]
    </div>
    """, unsafe_allow_html=True)

st.title("🔍 Buscador de Activos Financieros")

# --- SIDEBAR (Entradas) ---
st.sidebar.header("⚡ Terminal Control")
ticker = st.sidebar.text_input("Ticker del Activo", value="AAPL").upper()
start_date = st.sidebar.date_input("Desde", datetime.now() - timedelta(days=365))
end_date = st.sidebar.date_input("Hasta", datetime.now())
interval = st.sidebar.selectbox("Intervalo", ["1d", "1wk", "1mo"])

# Botones en el sidebar
btn_mostrar = st.sidebar.button("📊 Mostrar en Terminal")

# --- LÓGICA DE DATOS ---
# Usamos un contenedor para que el error no salte al inicio
if btn_mostrar:
    with st.spinner(f'Consultando datos de {ticker}...'):
        try:
            df = yf.download(ticker, start=start_date, end=end_date, interval=interval, progress=False)
            
            if not df.empty:
                # Cálculo de métricas
                last_price = float(df['Close'].iloc[-1])
                prev_price = float(df['Close'].iloc[-2]) if len(df) > 1 else last_price
                delta = ((last_price - prev_price) / prev_price) * 100
                
                # KPIs (Aquí ya no da error porque solo corre si hay datos)
                m1, m2, m3 = st.columns(3)
                m1.metric(f"PRECIO {ticker}", f"${last_price:,.2f}", f"{delta:+.2f}%")
                m2.metric("VOLUMEN", f"{int(df['Volume'].iloc[-1]):,}")
                
                # Gráfico
                st.line_chart(df['Close'])
                
                # BOTÓN DE DESCARGA CSV
                csv = df.to_csv().encode('utf-8')
                st.download_button(
                    label="📥 Descargar datos como CSV",
                    data=csv,
                    file_name=f"{ticker}_datos.csv",
                    mime="text/csv"
                )
            else:
                st.error("No se encontraron datos. Revisa el Ticker.")
        except Exception as e:
            st.error(f"Error al procesar los datos: {e}")
else:
    st.info("Configura los parámetros y pulsa 'Mostrar en Terminal' para visualizar.")