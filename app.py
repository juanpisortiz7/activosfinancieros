import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(
    layout="wide", 
    page_title="Buscador de Activos - TFM",
    page_icon="⚡"
)

# --- ESTILO CSS PERSONALIZADO (UI/UX BLOOMBERG) ---
st.markdown("""
    <style>
    .main {
        background-color: #0b0e14;
    }
    .stMetric {
        background-color: #161b22;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #30363d;
    }
    .academic-header {
        font-family: 'Courier New', Courier, monospace;
        color: #8b949e;
        font-size: 14px;
        border-bottom: 1px solid #30363d;
        padding-bottom: 10px;
        margin-bottom: 20px;
    }
    .title-main {
        color: #00d4ff;
        font-weight: 700;
        letter-spacing: -1px;
    }
    </style>
    """, unsafe_allow_html=True)

# --- ENCABEZADO ACADÉMICO ---
st.markdown(f"""
    <div class="academic-header">
        TFM: Máster en Finanzas y Tecnología <br>
        <b>Alumno:</b> Tu Nombre Aquí &nbsp;&nbsp; | &nbsp;&nbsp; <b>Tutor:</b> Nombre del Tutor
    </div>
    """, unsafe_allow_html=True)

st.markdown('<h1 class="title-main">🔍 Buscador de Activos Financieros</h1>', unsafe_allow_html=True)

# --- SIDEBAR (PARÁMETROS) ---
st.sidebar.header("⚡ Terminal Control")
ticker = st.sidebar.text_input("Ticker del Activo", value="AAPL").upper()

# Selector de fechas Desde / Hasta
col_fecha_1, col_fecha_2 = st.sidebar.columns(2)
with col_fecha_1:
    start_date = st.date_input("Desde", datetime.now() - timedelta(days=365))
with col_fecha_2:
    end_date = st.date_input("Hasta", datetime.now())

interval = st.sidebar.selectbox("Intervalo", ["1d", "1wk", "1mo", "1h"])

st.sidebar.markdown("---")
# Botones de Acción
btn_mostrar = st.sidebar.button("📊 Mostrar en Terminal", use_container_width=True)
btn_ia = st.sidebar.button("🤖 IA Predictor (Fase 2)", use_container_width=True, disabled=True)

# --- LÓGICA DE DESCARGA DE DATOS ---
@st.cache_data
def load_data(symbol, start, end, intv):
    data = yf.download(symbol, start=start, end=end, interval=intv)
    return data

if btn_mostrar:
    if ticker:
        with st.spinner(f'Consultando Yahoo Finance para {ticker}...'):
            df = load_data(ticker, start_date, end_date, interval)
            
            if not df.empty:
                # KPIs SUPERIORES
                last_price = df['Close'].iloc[-1]
                prev_price = df['Close'].iloc[-2]
                delta = ((last_price - prev_price) / prev_price) * 100
                
                m1, m2, m3 = st.columns(3)
                m1.metric(f"PRECIO {ticker}", f"${last_price:,.2f}", f"{delta:+.2f}%")
                m2.metric("VOLUMEN", f"{df['Volume'].iloc[-1]:,}")
                m3.metric("RANGO MÁX/MÍN", f"${df['High'].max():,.2f} / ${df['Low'].min():,.2f}")

                # GRÁFICO DE VELAS PROFESIONAL
                fig = go.Figure(data=[go.Candlestick(
                    x=df.index,
                    open=df['Open'],
                    high=df['High'],
                    low=df['Low'],
                    close=df['Close'],
                    name=ticker
                )])

                fig.update_layout(
                    template="plotly_dark",
                    xaxis_rangeslider_visible=False,
                    height=500,
                    margin=dict(l=10, r=10, t=30, b=10),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)'
                )
                
                st.plotly_chart(fig, use_container_width=True)

                # SECCIÓN DE DESCARGA
                st.markdown("---")
                col_dl_1, col_dl_2 = st.columns([1, 4])
                with col_dl_1:
                    csv = df.to_csv().encode('utf-8')
                    st.download_button(
                        label="📥 Descargar CSV",
                        data=csv,
                        file_name=f"{ticker}_historial.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                with col_dl_2:
                    st.info(f"Mostrando datos históricos para **{ticker}** desde {start_date} hasta {end_date}.")
            else:
                st.error("No se encontraron datos. Verifica el Ticker o el rango de fechas.")
    else:
        st.warning("Por favor, introduce un Ticker válido.")

else:
    st.info("Configura los parámetros en el panel izquierdo y pulsa 'Mostrar en Terminal' para comenzar.")