import streamlit as st
import pandas as pd
import numpy as np
import sys
import os
from datetime import datetime, timedelta

# IMPORTANTE: Configuración DEBE ser lo primero
st.set_page_config(page_title="Trading Dashboard", page_icon="📊", layout="wide")

# Mostrar INMEDIATAMENTE que estamos funcionando
st.title("📊 Trading Dashboard - BOOM 1000 & CRASH 500")
st.write("✅ Dashboard cargado correctamente")

# Progress para mostrar que está funcionando
progress = st.progress(0)
status = st.empty()

# Setup paths
try:
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    status.text("Cargando módulos...")
    progress.progress(25)
    
    # Try imports with fallback
    try:
        # Intentar múltiples rutas de import
        try:
            from data.fetch_api import fetch_historical_data
            from indicators.rsi import calculate_rsi_pandas
        except ImportError:
            from src.data.fetch_api import fetch_historical_data
            from src.indicators.rsi import calculate_rsi_pandas
        
        import config
        modules_ok = True
        status.text("Módulos cargados ✅")
    except Exception as e:
        modules_ok = False
        status.text(f"Usando fallbacks para módulos: {e}")
        
        # Simple fallbacks
        def fetch_historical_data(symbol, start_date, end_date, granularity=60):
            return pd.DataFrame()
        def calculate_rsi_pandas(data, period=14, price_col='close'):
            if data.empty or price_col not in data.columns:
                return pd.Series(dtype=float)
            return pd.Series(50.0, index=data.index)

    progress.progress(50)
    
    def create_demo_data(symbol, days=7):
        """Crear datos de demo SIEMPRE"""
        end = datetime.now()
        start = end - timedelta(days=days)
        dates = pd.date_range(start=start, end=end, freq='1H')
        
        # Seed diferente por símbolo
        np.random.seed(42 if symbol == "BOOM1000" else 123)
        base_price = 100.0 if symbol == "BOOM1000" else 80.0
        
        # Random walk
        returns = np.random.normal(0, 0.01, len(dates))
        prices = base_price * np.exp(np.cumsum(returns))
        
        df = pd.DataFrame({
            'close_price': prices,
            'open_price': prices * np.random.uniform(0.999, 1.001, len(dates)),
            'high_price': prices * np.random.uniform(1.001, 1.005, len(dates)),
            'low_price': prices * np.random.uniform(0.995, 0.999, len(dates)),
        }, index=dates)
        
        return df

    @st.cache_data(show_spinner=False)
    def get_data(symbol, days, granularity):
        """Obtener datos con fallback garantizado"""
        try:
            # Intentar API primero
            end = datetime.now().date()
            start = end - timedelta(days=days)
            df = fetch_historical_data(symbol, start.strftime('%Y-%m-%d'), end.strftime('%Y-%m-%d'), granularity)
            
            if df is None or df.empty:
                # Fallback a datos demo
                df = create_demo_data(symbol, days)
                df.attrs['source'] = 'demo'
                return df
            else:
                df.attrs['source'] = 'api'
                return df
        except:
            # Emergency fallback
            df = create_demo_data(symbol, days)
            df.attrs['source'] = 'fallback'
            return df

    progress.progress(75)
    status.text("Configurando interfaz...")
    
    # Sidebar siempre visible
    st.sidebar.header("⚙️ Configuración")
    days = st.sidebar.slider("Días de histórico", 3, 30, 7)
    view = st.sidebar.radio("Vista", ["📈 Precios", "📊 RSI", "📋 Datos", "🔧 Estado"])
    
    progress.progress(90)
    status.text("Cargando datos...")
    
    # Cargar datos SIEMPRE
    boom_data = get_data("BOOM1000", days, 3600)
    crash_data = get_data("CRASH500", days, 3600)
    
    progress.progress(100)
    status.text("¡Listo!")
    
    # Limpiar progress
    progress.empty()
    status.empty()
    
    # Mostrar fuente de datos
    boom_source = boom_data.attrs.get('source', 'unknown')
    crash_source = crash_data.attrs.get('source', 'unknown')
    
    if boom_source == 'api' or crash_source == 'api':
        st.success("🔗 Conectado a API de Deriv")
    else:
        st.info("📊 Mostrando datos de demostración")
    
    # UI PRINCIPAL
    if view == "📈 Precios":
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("BOOM1000")
            if not boom_data.empty and 'close_price' in boom_data.columns:
                st.line_chart(boom_data['close_price'])
                
                current = boom_data['close_price'].iloc[-1]
                start_price = boom_data['close_price'].iloc[0]
                change = ((current / start_price) - 1) * 100
                
                st.metric(
                    label="Precio Actual",
                    value=f"{current:.2f}",
                    delta=f"{change:.2f}%"
                )
            else:
                st.error("Sin datos")
        
        with col2:
            st.subheader("CRASH500")
            if not crash_data.empty and 'close_price' in crash_data.columns:
                st.line_chart(crash_data['close_price'])
                
                current = crash_data['close_price'].iloc[-1]
                start_price = crash_data['close_price'].iloc[0]
                change = ((current / start_price) - 1) * 100
                
                st.metric(
                    label="Precio Actual",
                    value=f"{current:.2f}",
                    delta=f"{change:.2f}%"
                )
            else:
                st.error("Sin datos")

    elif view == "📊 RSI":
        st.subheader("RSI (Relative Strength Index)")
        
        try:
            boom_rsi = calculate_rsi_pandas(boom_data.rename(columns={'close_price': 'close'}), period=14)
            crash_rsi = calculate_rsi_pandas(crash_data.rename(columns={'close_price': 'close'}), period=14)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**BOOM1000 RSI**")
                if not boom_rsi.empty:
                    st.line_chart(boom_rsi)
                    current_rsi = boom_rsi.iloc[-1] if pd.notna(boom_rsi.iloc[-1]) else 0
                    st.metric("RSI Actual", f"{current_rsi:.1f}")
                else:
                    st.info("Calculando RSI...")
            
            with col2:
                st.write("**CRASH500 RSI**")
                if not crash_rsi.empty:
                    st.line_chart(crash_rsi)
                    current_rsi = crash_rsi.iloc[-1] if pd.notna(crash_rsi.iloc[-1]) else 0
                    st.metric("RSI Actual", f"{current_rsi:.1f}")
                else:
                    st.info("Calculando RSI...")
                    
        except Exception as e:
            st.error(f"Error calculando RSI: {e}")
            st.write("Los módulos de indicadores pueden necesitar configuración.")

    elif view == "📋 Datos":
        st.subheader("Datos Históricos")
        
        tab1, tab2 = st.tabs(["BOOM1000", "CRASH500"])
        
        with tab1:
            if not boom_data.empty:
                st.dataframe(boom_data.tail(50), width='stretch')
                st.write(f"Total de registros: {len(boom_data)}")
            else:
                st.info("Sin datos disponibles")
        
        with tab2:
            if not crash_data.empty:
                st.dataframe(crash_data.tail(50), width='stretch')
                st.write(f"Total de registros: {len(crash_data)}")
            else:
                st.info("Sin datos disponibles")

    elif view == "🔧 Estado":
        st.subheader("Estado del Sistema")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Módulos**")
            if modules_ok:
                st.success("✅ Módulos principales cargados")
            else:
                st.warning("⚠️ Usando funciones básicas")
            
            st.write("**Datos BOOM1000**")
            st.write(f"- Registros: {len(boom_data)}")
            st.write(f"- Fuente: {boom_data.attrs.get('source', 'unknown')}")
            
            st.write("**Datos CRASH500**")
            st.write(f"- Registros: {len(crash_data)}")
            st.write(f"- Fuente: {crash_data.attrs.get('source', 'unknown')}")
        
        with col2:
            st.write("**Sistema**")
            st.write(f"- Python: {sys.version.split()[0]}")
            st.write(f"- Pandas: {pd.__version__}")
            st.write(f"- Streamlit: {st.__version__}")
            st.write(f"- Tiempo: {datetime.now().strftime('%H:%M:%S')}")

    # Footer
    st.divider()
    st.caption(f"Dashboard ejecutándose correctamente - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

except Exception as e:
    st.error(f"ERROR FATAL: {e}")
    st.write("**Información de debug:**")
    st.write(f"Python: {sys.version}")
    st.write(f"Directorio: {os.getcwd()}")
    st.write("**Python path:**")
    for i, path in enumerate(sys.path[:3]):
        st.write(f"{i+1}. {path}")
    
    # Mostrar algo básico al menos
    st.subheader("Dashboard básico")
    dates = pd.date_range(start=datetime.now()-timedelta(days=7), end=datetime.now(), freq='1H')
    basic_data = pd.DataFrame({
        'precio': 100 + np.cumsum(np.random.randn(len(dates)) * 0.5)
    }, index=dates)
    st.line_chart(basic_data)
    st.write("Este gráfico demuestra que Streamlit está funcionando correctamente.")