import streamlit as st
import pandas as pd
import numpy as np
import sys
import os
from datetime import datetime, timedelta

# CONFIGURACIÓN DE PÁGINA PRIMERO
st.set_page_config(page_title="Trading Dashboard", page_icon="📊", layout="wide")

# MOSTRAR CONTENIDO INMEDIATAMENTE - SIN DEPENDENCIAS
st.title("📊 Trading Dashboard - BOOM 1000 & CRASH 500")
st.success("✅ Dashboard cargado exitosamente")

# Sidebar básico SIEMPRE visible
st.sidebar.header("⚙️ Configuración")
days = st.sidebar.slider("Días de histórico", 3, 30, 7)
view = st.sidebar.radio("Vista", ["📈 Precios", "📊 RSI", "📋 Datos", "🔧 Estado"])

# Progress bar que se actualiza inmediatamente
progress_bar = st.progress(0)
status_text = st.empty()

status_text.text("Inicializando sistema...")
progress_bar.progress(20)

# Funciones de datos sintéticos GARANTIZADOS
def create_synthetic_data(symbol, days=7):
    """Crear datos sintéticos que SIEMPRE funcionan"""
    end = datetime.now()
    start = end - timedelta(days=days)
    dates = pd.date_range(start=start, end=end, freq='1H')
    
    # Semilla diferente por símbolo para datos realistas
    np.random.seed(42 if symbol == "BOOM1000" else 123)
    base_price = 18000.0 if symbol == "BOOM1000" else 500.0
    
    # Crear datos realistas con volatilidad
    returns = np.random.normal(0, 0.02, len(dates))
    prices = base_price * np.exp(np.cumsum(returns))
    
    df = pd.DataFrame({
        'close_price': prices,
        'open_price': prices * np.random.uniform(0.995, 1.005, len(dates)),
        'high_price': prices * np.random.uniform(1.001, 1.010, len(dates)),
        'low_price': prices * np.random.uniform(0.990, 0.999, len(dates)),
        'volume': np.random.randint(100, 1000, len(dates))
    }, index=dates)
    
    return df

def calculate_simple_rsi(prices, period=14):
    """Calcular RSI básico que SIEMPRE funciona"""
    delta = pd.Series(prices).diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / (loss + 0.001)  # Evitar división por cero
    rsi = 100 - (100 / (1 + rs))
    return rsi

status_text.text("Configurando paths del sistema...")
progress_bar.progress(40)

# Setup de paths para imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

status_text.text("Intentando cargar módulos avanzados...")
progress_bar.progress(60)

# Intentar imports de módulos reales con fallback total
modules_loaded = False
real_data_available = False

try:
    # Múltiples intentos de import
    fetch_function = None
    rsi_function = None
    
    try:
        from data.fetch_api import fetch_historical_data
        from indicators.rsi import calculate_rsi_pandas
        fetch_function = fetch_historical_data
        rsi_function = calculate_rsi_pandas
        modules_loaded = True
    except ImportError:
        try:
            from src.data.fetch_api import fetch_historical_data
            from src.indicators.rsi import calculate_rsi_pandas
            fetch_function = fetch_historical_data
            rsi_function = calculate_rsi_pandas
            modules_loaded = True
        except ImportError:
            pass
    
    status_text.text("Probando conectividad API...")
    progress_bar.progress(80)
    
    # Probar conectividad real si tenemos los módulos
    if modules_loaded and fetch_function:
        try:
            test_data = fetch_function("BOOM1000", 
                                     (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'),
                                     datetime.now().strftime('%Y-%m-%d'), 
                                     3600)
            if test_data is not None and not test_data.empty:
                real_data_available = True
        except:
            pass

except Exception as e:
    st.warning(f"Módulos avanzados no disponibles: {e}")

progress_bar.progress(100)
status_text.text("¡Sistema listo!")

# Limpiar progress después de 1 segundo simulado
import time
time.sleep(0.1)
progress_bar.empty()
status_text.empty()

# MOSTRAR ESTADO DE CONECTIVIDAD
if real_data_available:
    st.success("🌐 Conectado a API de Deriv - Datos reales disponibles")
elif modules_loaded:
    st.info("⚙️ Módulos cargados - Usando datos de demostración")
else:
    st.info("📊 Modo básico - Mostrando datos sintéticos")

# FUNCIÓN PARA OBTENER DATOS (con fallback garantizado)
@st.cache_data(show_spinner=False)
def get_data_with_fallback(symbol, days):
    """Obtener datos con fallback completo - NUNCA falla"""
    
    # Intentar datos reales si disponible
    if real_data_available and modules_loaded:
        try:
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=days)
            df = fetch_function(symbol, start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d'), 3600)
            if df is not None and not df.empty:
                df.attrs['source'] = 'real'
                return df
        except:
            pass
    
    # Fallback SIEMPRE funciona
    df = create_synthetic_data(symbol, days)
    df.attrs['source'] = 'synthetic'
    return df

# CARGAR DATOS PRINCIPALES
boom_data = get_data_with_fallback("BOOM1000", days)
crash_data = get_data_with_fallback("CRASH500", days)

# MOSTRAR INTERFAZ PRINCIPAL
if view == "📈 Precios":
    st.header("📈 Análisis de Precios")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("BOOM 1000")
        if not boom_data.empty and 'close_price' in boom_data.columns:
            st.line_chart(boom_data['close_price'], height=400)
            
            current = boom_data['close_price'].iloc[-1]
            start_price = boom_data['close_price'].iloc[0]
            change = ((current / start_price) - 1) * 100
            
            st.metric(
                label="Precio Actual",
                value=f"{current:.2f}",
                delta=f"{change:.2f}%"
            )
            
            # Estadísticas adicionales
            st.write(f"**Máximo**: {boom_data['close_price'].max():.2f}")
            st.write(f"**Mínimo**: {boom_data['close_price'].min():.2f}")
        else:
            st.error("Error: Sin datos de BOOM1000")
    
    with col2:
        st.subheader("CRASH 500")
        if not crash_data.empty and 'close_price' in crash_data.columns:
            st.line_chart(crash_data['close_price'], height=400)
            
            current = crash_data['close_price'].iloc[-1]
            start_price = crash_data['close_price'].iloc[0]
            change = ((current / start_price) - 1) * 100
            
            st.metric(
                label="Precio Actual",
                value=f"{current:.2f}",
                delta=f"{change:.2f}%"
            )
            
            # Estadísticas adicionales
            st.write(f"**Máximo**: {crash_data['close_price'].max():.2f}")
            st.write(f"**Mínimo**: {crash_data['close_price'].min():.2f}")
        else:
            st.error("Error: Sin datos de CRASH500")

elif view == "📊 RSI":
    st.header("📊 RSI (Relative Strength Index)")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("BOOM 1000 RSI")
        if not boom_data.empty:
            # Usar función RSI disponible o fallback
            if modules_loaded and rsi_function:
                try:
                    rsi_boom = rsi_function(boom_data.rename(columns={'close_price': 'close'}), period=14)
                except:
                    rsi_boom = calculate_simple_rsi(boom_data['close_price'])
            else:
                rsi_boom = calculate_simple_rsi(boom_data['close_price'])
            
            if len(rsi_boom) > 0:
                st.line_chart(rsi_boom, height=300)
                current_rsi = rsi_boom.iloc[-1] if not pd.isna(rsi_boom.iloc[-1]) else 50
                
                # Color según valor
                if current_rsi > 70:
                    st.error(f"RSI: {current_rsi:.1f} - Sobrecompra")
                elif current_rsi < 30:
                    st.success(f"RSI: {current_rsi:.1f} - Sobreventa")
                else:
                    st.info(f"RSI: {current_rsi:.1f} - Neutral")
            else:
                st.info("Calculando RSI...")
        else:
            st.error("Sin datos para RSI")
    
    with col2:
        st.subheader("CRASH 500 RSI")
        if not crash_data.empty:
            # Usar función RSI disponible o fallback
            if modules_loaded and rsi_function:
                try:
                    rsi_crash = rsi_function(crash_data.rename(columns={'close_price': 'close'}), period=14)
                except:
                    rsi_crash = calculate_simple_rsi(crash_data['close_price'])
            else:
                rsi_crash = calculate_simple_rsi(crash_data['close_price'])
            
            if len(rsi_crash) > 0:
                st.line_chart(rsi_crash, height=300)
                current_rsi = rsi_crash.iloc[-1] if not pd.isna(rsi_crash.iloc[-1]) else 50
                
                # Color según valor
                if current_rsi > 70:
                    st.error(f"RSI: {current_rsi:.1f} - Sobrecompra")
                elif current_rsi < 30:
                    st.success(f"RSI: {current_rsi:.1f} - Sobreventa")
                else:
                    st.info(f"RSI: {current_rsi:.1f} - Neutral")
            else:
                st.info("Calculando RSI...")
        else:
            st.error("Sin datos para RSI")

elif view == "📋 Datos":
    st.header("📋 Datos Históricos")
    
    tab1, tab2 = st.tabs(["BOOM 1000", "CRASH 500"])
    
    with tab1:
        st.subheader("BOOM 1000 - Últimos Registros")
        if not boom_data.empty:
            # Mostrar tabla con formato
            display_data = boom_data.tail(20).copy()
            display_data.index = display_data.index.strftime('%Y-%m-%d %H:%M')
            st.dataframe(display_data, width='stretch')
            st.write(f"📊 **Total de registros**: {len(boom_data)}")
            st.write(f"🔄 **Fuente**: {boom_data.attrs.get('source', 'desconocida')}")
        else:
            st.error("Sin datos disponibles")
    
    with tab2:
        st.subheader("CRASH 500 - Últimos Registros")
        if not crash_data.empty:
            # Mostrar tabla con formato
            display_data = crash_data.tail(20).copy()
            display_data.index = display_data.index.strftime('%Y-%m-%d %H:%M')
            st.dataframe(display_data, width='stretch')
            st.write(f"📊 **Total de registros**: {len(crash_data)}")
            st.write(f"🔄 **Fuente**: {crash_data.attrs.get('source', 'desconocida')}")
        else:
            st.error("Sin datos disponibles")

elif view == "🔧 Estado":
    st.header("🔧 Estado del Sistema")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📦 Módulos y Conectividad")
        
        if modules_loaded:
            st.success("✅ Módulos de análisis cargados")
        else:
            st.warning("⚠️ Módulos básicos solamente")
        
        if real_data_available:
            st.success("✅ API de Deriv conectada")
        else:
            st.info("📊 Usando datos sintéticos")
        
        st.subheader("📈 Datos BOOM 1000")
        st.write(f"- **Registros**: {len(boom_data)}")
        st.write(f"- **Fuente**: {boom_data.attrs.get('source', 'unknown')}")
        st.write(f"- **Período**: {boom_data.index.min()} a {boom_data.index.max()}")
        
        st.subheader("📉 Datos CRASH 500")
        st.write(f"- **Registros**: {len(crash_data)}")
        st.write(f"- **Fuente**: {crash_data.attrs.get('source', 'unknown')}")
        st.write(f"- **Período**: {crash_data.index.min()} a {crash_data.index.max()}")
    
    with col2:
        st.subheader("💻 Información del Sistema")
        st.write(f"- **Python**: {sys.version.split()[0]}")
        st.write(f"- **Pandas**: {pd.__version__}")
        st.write(f"- **Streamlit**: {st.__version__}")
        st.write(f"- **NumPy**: {np.__version__}")
        st.write(f"- **Tiempo actual**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        st.subheader("🔄 Variables de Entorno")
        env_vars = ["DERIV_API_TOKEN", "DERIV_ACCOUNT_ID", "DERIV_USER_ID"]
        for var in env_vars:
            value = os.getenv(var, "No configurada")
            if value != "No configurada":
                st.success(f"✅ {var}: {value[:10]}...")
            else:
                st.warning(f"⚠️ {var}: No configurada")

# FOOTER SIEMPRE VISIBLE
st.divider()
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.caption(f"🕒 Última actualización: {datetime.now().strftime('%H:%M:%S')} | 🚀 Dashboard funcionando correctamente")

# BOTÓN DE ACTUALIZACIÓN
if st.button("🔄 Actualizar Datos", key="refresh_btn"):
    st.cache_data.clear()
    st.rerun()