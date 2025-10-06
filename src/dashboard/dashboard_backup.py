import streamlit as st
import pandas as pd
import numpy as np
import sys
import os
from datetime import datetime, timedelta

# Configuración de página (debe ser el primer comando de Streamlit)
st.set_page_config(page_title="Trading Dashboard", page_icon="📊", layout="wide")

# Mostrar inmediatamente que la página está cargando
st.title("📊 Trading Dashboard - BOOM 1000 & CRASH 500")
st.write("🔄 Inicializando dashboard...")

# Agregar el directorio raíz del proyecto al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from data.fetch_api import fetch_historical_data
    from data.mysql_connector import MySQLConnector
    from indicators.rsi import calculate_rsi_pandas
    from indicators.atr import atr_from_dataframe
    from indicators.volume import get_volume_metrics
    import config
except ImportError as e:
    st.error(f"Error importando módulos: {e}")
    # Funciones dummy para evitar errores
    def fetch_historical_data(symbol, start_date, end_date, granularity=60):
        return pd.DataFrame()
    def calculate_rsi_pandas(data, period=14, price_col='close_price'):
        return pd.Series(dtype=float)
    def atr_from_dataframe(df, period=14, high_col='high_price', low_col='low_price', close_col='close_price'):
        return pd.Series(dtype=float)
    def chaikin_money_flow(high, low, close, volume, period=21):
        return []
    def get_volume_metrics(price_data):
        return {"tick_volume": [], "average_volume": 0, "high_volume_threshold": 0, "low_volume_threshold": 0}
    class config:
        DB_HOST = 'localhost'
        DB_PORT = 3306
        DB_USER = 'root'
        DB_PASSWORD = ''
        DB_NAME = 'quant_trading_deriv'

@st.cache_data(show_spinner=False)
def _load_sample_historical(symbol: str, days: int = 7, granularity: int = 300) -> pd.DataFrame:
    """Carga datos históricos recientes para mostrar el dashboard rápidamente."""
    end = datetime.utcnow().date()
    start = end - timedelta(days=days)
    df = fetch_historical_data(symbol, start.strftime('%Y-%m-%d'), end.strftime('%Y-%m-%d'), granularity)
    if df is None or df.empty:
        # Fallback: generar datos sintéticos para permitir visualizar el dashboard
        rng = pd.date_range(start=start, end=end, freq=f"{granularity}s")
        if len(rng) == 0:
            return pd.DataFrame(columns=['open_price','high_price','low_price','close_price'])
        import numpy as np
        np.random.seed(42)
        returns = np.random.normal(0, 0.0015, len(rng))
        price = 100 * np.exp(np.cumsum(returns))
        df = pd.DataFrame({
            'open_price': price,
            'high_price': price * (1 + np.random.uniform(0.0005, 0.002, len(price))),
            'low_price': price * (1 - np.random.uniform(0.0005, 0.002, len(price))),
            'close_price': price,
        }, index=rng)
        df.index.name = 'timestamp'
        df["__synthetic__"] = True
        st.info(f"Mostrando datos sintéticos para {symbol} (sin conexión a API)")
        return df
    return df


def display_dashboard():
    # Limpiar mensaje de carga
    placeholder = st.empty()
    
    try:
        st.title("📊 Trading Dashboard — Boom 1000 & Crash 500")

        # Sidebar
        st.sidebar.header("Parámetros")
        days = st.sidebar.slider("Días de histórico", 3, 60, 7)
        gran = st.sidebar.selectbox("Granularidad (seg)", [60, 300, 900], index=1)
        rsi_period = st.sidebar.selectbox("Período RSI", [14, 21, 28], index=0)
        page = st.sidebar.radio("Vista", ["Resumen", "Indicadores", "Volumen", "Base de Datos"], index=0)

        # Data - mostrar spinner mientras carga
        with st.spinner("Cargando datos..."):
            boom_df = _load_sample_historical("BOOM1000", days=days, granularity=gran)
            crash_df = _load_sample_historical("CRASH500", days=days, granularity=gran)

        # Verificar que tenemos datos para mostrar
        if boom_df.empty and crash_df.empty:
            st.error("No se pudieron cargar datos. Generando datos de demostración...")
            # Generar datos mínimos para que algo se vea
            dates = pd.date_range(start=datetime.now()-timedelta(days=7), end=datetime.now(), freq='1H')
            boom_df = pd.DataFrame({
                'close_price': 100 + np.cumsum(np.random.randn(len(dates)) * 0.1),
                'open_price': 100 + np.cumsum(np.random.randn(len(dates)) * 0.1),
                'high_price': 100 + np.cumsum(np.random.randn(len(dates)) * 0.1),
                'low_price': 100 + np.cumsum(np.random.randn(len(dates)) * 0.1),
            }, index=dates)
            crash_df = boom_df.copy()

        # Common transforms con manejo de errores
        def _rsi(df):
            try:
                if df.empty:
                    return pd.Series(dtype=float)
                return calculate_rsi_pandas(df.rename(columns={'close_price': 'close'}), period=rsi_period)
            except Exception as e:
                st.warning(f"Error calculando RSI: {e}")
                return pd.Series(dtype=float)

        def _atr(df):
            try:
                if df.empty:
                    return pd.Series(dtype=float)
                return atr_from_dataframe(df, period=14)
            except Exception as e:
                st.warning(f"Error calculando ATR: {e}")
                return pd.Series(dtype=float)

        if page == "Resumen":
            try:
                c1, c2 = st.columns(2)
                with c1:
                    st.subheader("BOOM1000 — Precio de Cierre")
                    if not boom_df.empty and 'close_price' in boom_df.columns:
                        st.line_chart(boom_df[['close_price']])
                    else:
                        st.info("Sin datos de BOOM1000")
                        
                with c2:
                    st.subheader("CRASH500 — Precio de Cierre")
                    if not crash_df.empty and 'close_price' in crash_df.columns:
                        st.line_chart(crash_df[['close_price']])
                    else:
                        st.info("Sin datos de CRASH500")

                # KPI con manejo de errores
                try:
                    brsi, crsi = _rsi(boom_df), _rsi(crash_df)
                    batr, catr = _atr(boom_df), _atr(crash_df)
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("RSI BOOM1000", f"{brsi.iloc[-1]:.2f}" if not brsi.empty and pd.notna(brsi.iloc[-1]) else "N/A")
                    m2.metric("ATR BOOM1000", f"{batr.iloc[-1]:.5f}" if not batr.empty and pd.notna(batr.iloc[-1]) else "N/A")
                    m3.metric("RSI CRASH500", f"{crsi.iloc[-1]:.2f}" if not crsi.empty and pd.notna(crsi.iloc[-1]) else "N/A")
                    m4.metric("ATR CRASH500", f"{catr.iloc[-1]:.5f}" if not catr.empty and pd.notna(catr.iloc[-1]) else "N/A")
                except Exception as e:
                    st.warning(f"Error calculando métricas: {e}")
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("RSI BOOM1000", "Error")
                    m2.metric("ATR BOOM1000", "Error")
                    m3.metric("RSI CRASH500", "Error")
                    m4.metric("ATR CRASH500", "Error")

                st.divider()
                st.caption("Muestras de datos")
                c3, c4 = st.columns(2)
                with c3:
                    if not boom_df.empty:
                        st.dataframe(boom_df.tail(15))
                    else:
                        st.info("Sin datos BOOM1000")
                with c4:
                    if not crash_df.empty:
                        st.dataframe(crash_df.tail(15))
                    else:
                        st.info("Sin datos CRASH500")
                        
            except Exception as e:
                st.error(f"Error en vista Resumen: {e}")
                st.write("Mostrando vista básica...")
                st.write("BOOM1000 datos disponibles:", not boom_df.empty)
                st.write("CRASH500 datos disponibles:", not crash_df.empty)
                        
        elif page == "Indicadores":
            try:
                st.subheader("RSI")
        brsi, crsi = _rsi(boom_df), _rsi(crash_df)
        c1, c2 = st.columns(2)
        with c1:
            st.line_chart(brsi.rename("RSI BOOM1000"))
        with c2:
            st.line_chart(crsi.rename("RSI CRASH500"))

        st.subheader("ATR")
        batr, catr = _atr(boom_df), _atr(crash_df)
        c3, c4 = st.columns(2)
        with c3:
            st.line_chart(batr.rename("ATR BOOM1000"))
        with c4:
            st.line_chart(catr.rename("ATR CRASH500"))

    elif page == "Volumen":
        st.subheader("Métricas de Volumen por Ticks (estimado)")
        import numpy as np
        def vol_df(df):
            if df.empty:
                return None, {}
            metrics = get_volume_metrics(df['close_price'].astype(float).to_numpy())
            tv = metrics.get('tick_volume', [])
            vol_series = pd.Series(tv, name='tick_volume')
            return vol_series, metrics

        bvol_series, bmetrics = vol_df(boom_df)
        cvol_series, cmetrics = vol_df(crash_df)
        c1, c2 = st.columns(2)
        with c1:
            st.caption("BOOM1000")
            if bvol_series is not None and not bvol_series.empty:
                st.area_chart(bvol_series)
                st.write({k: round(v, 4) if isinstance(v, (int, float)) else v for k, v in bmetrics.items() if k != 'tick_volume'})
            else:
                st.info("Sin datos")
        with c2:
            st.caption("CRASH500")
            if cvol_series is not None and not cvol_series.empty:
                st.area_chart(cvol_series)
                st.write({k: round(v, 4) if isinstance(v, (int, float)) else v for k, v in cmetrics.items() if k != 'tick_volume'})
            else:
                st.info("Sin datos")

    elif page == "Base de Datos":
        st.subheader("Estado de la Base de Datos")
        try:
            db = MySQLConnector(
                host=getattr(config, 'DB_HOST', 'localhost'),
                port=getattr(config, 'DB_PORT', 3306),
                user=getattr(config, 'DB_USER', 'root'),
                password=getattr(config, 'DB_PASSWORD', ''),
                database=getattr(config, 'DB_NAME', 'quant_trading_deriv')
            )
            health = db.health_check()
            st.json(health)
            st.success("Conexión a DB verificada")
        except Exception as e:
            st.error(f"Error de conexión a la base de datos: {e}")

# En Streamlit, el script se ejecuta para renderizar la UI; llamamos siempre a la función principal
display_dashboard()