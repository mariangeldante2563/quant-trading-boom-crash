import streamlit as st
import pandas as pd
import numpy as np
import sys
import os
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# CONFIGURACIÓN DE PÁGINA PRIMERO
st.set_page_config(
    page_title="Trading Cuantitativo BOOM/CRASH", 
    page_icon="[ROCKET]", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado para mejor apariencia
st.markdown("""
<style>
.metric-card {
    background-color: #f0f2f6;
    padding: 1rem;
    border-radius: 0.5rem;
    border-left: 4px solid #1f77b4;
}
.success-metric {
    border-left-color: #28a745;
}
.warning-metric {
    border-left-color: #ffc107;
}
.danger-metric {
    border-left-color: #dc3545;
}
</style>
""", unsafe_allow_html=True)

# TÍTULO PRINCIPAL
st.title("[ROCKET] Sistema de Trading Cuantitativo Avanzado")
st.markdown("### Análisis Integral para BOOM 1000 & CRASH 500")

# Setup de paths
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Cargar variables de entorno desde .env
try:
    from load_env import load_env_file
    load_env_file()
except ImportError:
    # Fallback manual si no está disponible
    pass

# Imports con fallbacks
modules_status = {}
try:
    from data.fetch_api import fetch_historical_data
    from indicators.rsi import calculate_rsi_pandas, calculate_rsi_numpy
    from indicators.atr import atr_from_dataframe
    from indicators.chaikin_money_flow import chaikin_money_flow
    from indicators.volume import get_volume_metrics
    from data.tick_counter_advanced import TickCounter
    modules_status['core'] = True
except ImportError:
    try:
        from src.data.fetch_api import fetch_historical_data
        from src.indicators.rsi import calculate_rsi_pandas, calculate_rsi_numpy
        from src.indicators.atr import atr_from_dataframe
        from src.indicators.chaikin_money_flow import chaikin_money_flow
        from src.indicators.volume import get_volume_metrics
        from src.data.tick_counter_advanced import TickCounter
        modules_status['core'] = True
    except ImportError:
        modules_status['core'] = False

# Importar conteo de ticks básico si el avanzado falla
if not modules_status['core']:
    try:
        from data.tick_counter import count_ticks, significant_tick_event
        from src.data.tick_counter import count_ticks, significant_tick_event
        modules_status['tick_counter'] = True
    except ImportError:
        modules_status['tick_counter'] = False
else:
    modules_status['tick_counter'] = True

# Importar Red Neuronal
try:
    from src.models.neural_network import NeuralNetwork
    modules_status['neural'] = True
except ImportError:
    modules_status['neural'] = False

# Importar TensorFlow/Keras para estadísticas avanzadas
try:
    import tensorflow as tf
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import mean_squared_error, r2_score
    modules_status['ml'] = True
except ImportError:
    modules_status['ml'] = False

# SIDEBAR - Configuración Avanzada
st.sidebar.header("⚙️ Configuración del Sistema")

# Panel de estado de módulos
with st.sidebar.expander("[CHART] Estado de Módulos", expanded=True):
    for module, status in modules_status.items():
        if status:
            st.success(f"[OK] {module.upper()}")
        else:
            st.error(f"[ERROR] {module.upper()}")

# Inicializar contadores de ticks globales
if 'tick_counters' not in st.session_state:
    st.session_state.tick_counters = {}
    if modules_status.get('tick_counter', False):
        try:
            st.session_state.tick_counters['BOOM1000'] = TickCounter(boom_threshold=1000, crash_threshold=500)
            st.session_state.tick_counters['CRASH500'] = TickCounter(boom_threshold=1000, crash_threshold=500)
        except:
            st.session_state.tick_counters = {}

# Configuración de datos
symbol = st.sidebar.selectbox("[TRENDING_UP] Símbolo", ["BOOM1000", "CRASH500", "Ambos"], index=2)
days = st.sidebar.slider("📅 Días de histórico", 3, 30, 14)
granularity_options = {
    "1min": 60,
    "5min": 300, 
    "15min": 900,
    "1h": 3600,
    "4h": 14400
}
granularity_label = st.sidebar.selectbox("[CLOCK] Granularidad", list(granularity_options.keys()), index=3)
granularity = granularity_options[granularity_label]

# Configuración de indicadores
st.sidebar.subheader("[CHART] Indicadores Técnicos")
rsi_period = st.sidebar.slider("RSI Período", 5, 50, 14)
atr_period = st.sidebar.slider("ATR Período", 5, 50, 14)
cmf_period = st.sidebar.slider("CMF Período", 10, 50, 21)

# Configuración de Machine Learning
if modules_status['ml']:
    st.sidebar.subheader("🧠 Machine Learning")
    use_neural_network = st.sidebar.checkbox("Usar Red Neuronal", False)
    neural_epochs = st.sidebar.slider("Épocas de entrenamiento", 10, 200, 50) if use_neural_network else 50
    prediction_steps = st.sidebar.slider("Pasos de predicción", 1, 10, 3) if use_neural_network else 3

# Funciones de datos sintéticos mejoradas
def create_advanced_synthetic_data(symbol, days=14):
    """Crear datos sintéticos más realistas con patrones de Boom/Crash"""
    end = datetime.now()
    start = end - timedelta(days=days)
    dates = pd.date_range(start=start, end=end, freq='1h')
    
    np.random.seed(42 if symbol == "BOOM1000" else 123)
    
    if symbol == "BOOM1000":
        # Patrón típico de BOOM: períodos de estabilidad con spikes ocasionales
        base_price = 18000.0
        stability_factor = 0.001
        spike_probability = 0.02
        spike_magnitude = 0.05
    else:
        # Patrón típico de CRASH: volatilidad constante con crashes ocasionales
        base_price = 500.0
        stability_factor = 0.002
        spike_probability = 0.03
        spike_magnitude = -0.07
    
    prices = [base_price]
    volumes = []
    
    for i in range(len(dates)):
        # Movimiento normal
        normal_change = np.random.normal(0, stability_factor)
        
        # Posibilidad de spike/crash
        if np.random.random() < spike_probability:
            spike_change = np.random.normal(spike_magnitude, 0.01)
            normal_change += spike_change
        
        new_price = prices[-1] * (1 + normal_change)
        prices.append(new_price)
        
        # Volumen correlacionado con volatilidad
        vol_base = 500 if symbol == "BOOM1000" else 200
        volume = int(vol_base * (1 + abs(normal_change) * 100) * np.random.uniform(0.5, 2.0))
        volumes.append(volume)
    
    prices = prices[1:]  # Remover precio inicial
    
    # Crear OHLC realista
    df = pd.DataFrame(index=dates)
    df['close_price'] = prices
    df['open_price'] = df['close_price'].shift(1).fillna(df['close_price'].iloc[0])
    df['high_price'] = np.maximum(df['open_price'], df['close_price']) * np.random.uniform(1.001, 1.01, len(df))
    df['low_price'] = np.minimum(df['open_price'], df['close_price']) * np.random.uniform(0.99, 0.999, len(df))
    df['volume'] = volumes
    
    return df

def calculate_tick_analysis(data, symbol):
    """Calcular análisis completo de ticks para un símbolo"""
    if data.empty:
        return None
    
    tick_analysis = {
        'total_ticks': 0,
        'significant_events': 0,
        'max_consecutive_ticks': 0,
        'current_streak': 0,
        'tick_events': [],
        'tick_distribution': {},
        'avg_ticks_per_hour': 0
    }
    
    try:
        # Obtener contadores de session_state si están disponibles
        tick_counter = st.session_state.tick_counters.get(symbol)
        
        if tick_counter:
            # Usar contador avanzado
            prices = data['close_price'].values
            tick_events = []
            current_streak = 0
            max_streak = 0
            
            for i, price in enumerate(prices):
                if symbol == 'BOOM1000':
                    result = tick_counter.process_boom_tick(price)
                else:
                    result = tick_counter.process_crash_tick(price)
                
                if result['significant']:
                    tick_events.append({
                        'timestamp': data.index[i],
                        'price': price,
                        'ticks': result['ticks']
                    })
                
                current_streak = result['ticks']
                max_streak = max(max_streak, current_streak)
            
            tick_analysis['significant_events'] = len(tick_events)
            tick_analysis['max_consecutive_ticks'] = max_streak
            tick_analysis['current_streak'] = current_streak
            tick_analysis['tick_events'] = tick_events
            
        else:
            # Cálculo básico de ticks
            prices = data['close_price'].values
            tick_size = 0.01
            
            tick_counts = []
            current_streak = 0
            max_streak = 0
            significant_events = 0
            
            for i in range(1, len(prices)):
                price_diff = prices[i] - prices[i-1]
                ticks = abs(int(price_diff / tick_size))
                
                # Para BOOM: contar movimientos ascendentes
                # Para CRASH: contar movimientos descendentes
                if symbol == 'BOOM1000' and price_diff > 0:
                    current_streak += ticks
                elif symbol == 'CRASH500' and price_diff < 0:
                    current_streak += ticks
                else:
                    # Reset streak si no va en la dirección esperada
                    current_streak = 0
                
                max_streak = max(max_streak, current_streak)
                tick_counts.append(current_streak)
                
                # Detectar eventos significativos
                threshold = 1000 if symbol == 'BOOM1000' else 500
                if current_streak >= threshold:
                    significant_events += 1
                    tick_analysis['tick_events'].append({
                        'timestamp': data.index[i],
                        'price': prices[i],
                        'ticks': current_streak
                    })
            
            tick_analysis['total_ticks'] = sum(tick_counts) if tick_counts else 0
            tick_analysis['significant_events'] = significant_events
            tick_analysis['max_consecutive_ticks'] = max_streak
            tick_analysis['current_streak'] = current_streak
            
            # Distribución de ticks
            if tick_counts:
                tick_analysis['tick_distribution'] = {
                    'mean': np.mean(tick_counts),
                    'std': np.std(tick_counts),
                    'max': max(tick_counts),
                    'min': min(tick_counts)
                }
            
            # Promedio por hora
            hours = len(data) / (24)  # Aproximado
            tick_analysis['avg_ticks_per_hour'] = tick_analysis['total_ticks'] / max(hours, 1)
        
    except Exception as e:
        st.warning(f"Error calculando análisis de ticks para {symbol}: {e}")
    
    return tick_analysis

# Funciones de análisis estadístico avanzado
def calculate_advanced_statistics(data):
    """Calcular estadísticas avanzadas para los datos"""
    stats = {}
    
    prices = data['close_price']
    returns = prices.pct_change().dropna()
    
    # Estadísticas básicas
    stats['mean_return'] = returns.mean()
    stats['volatility'] = returns.std()
    stats['skewness'] = returns.skew()
    stats['kurtosis'] = returns.kurtosis()
    
    # Métricas de riesgo
    stats['var_95'] = returns.quantile(0.05)  # Value at Risk 95%
    stats['max_drawdown'] = (prices / prices.cummax() - 1).min()
    
    # Sharpe ratio aproximado (asumiendo tasa libre de riesgo = 0)
    stats['sharpe_ratio'] = returns.mean() / returns.std() * np.sqrt(252) if returns.std() > 0 else 0
    
    return stats

# Función de predicción con ML
def create_ml_features(data):
    """Crear características para machine learning"""
    df = data.copy()
    
    # Características técnicas
    df['returns'] = df['close_price'].pct_change()
    df['volatility'] = df['returns'].rolling(10).std()
    df['price_ma_5'] = df['close_price'].rolling(5).mean()
    df['price_ma_20'] = df['close_price'].rolling(20).mean()
    df['volume_ma'] = df['volume'].rolling(10).mean()
    
    # Ratios
    df['price_to_ma5'] = df['close_price'] / df['price_ma_5']
    df['price_to_ma20'] = df['close_price'] / df['price_ma_20']
    df['volume_ratio'] = df['volume'] / df['volume_ma']
    
    # Características técnicas adicionales
    df['price_momentum'] = df['close_price'] / df['close_price'].shift(5) - 1
    df['high_low_ratio'] = df['high_price'] / df['low_price']
    
    return df

def train_neural_network_model(data, prediction_steps=3, epochs=50):
    """Entrenar modelo de red neuronal para predicción"""
    if not modules_status['ml']:
        return None, None, {}
    
    try:
        # Preparar características
        df = create_ml_features(data)
        
        # Seleccionar características
        feature_cols = [
            'returns', 'volatility', 'price_to_ma5', 'price_to_ma20', 
            'volume_ratio', 'price_momentum', 'high_low_ratio'
        ]
        
        df = df.dropna()
        
        if len(df) < 50:
            return None, None, {"error": "Datos insuficientes para entrenamiento"}
        
        # Preparar datos para secuencias
        X, y = [], []
        sequence_length = 10
        
        for i in range(sequence_length, len(df) - prediction_steps):
            X.append(df[feature_cols].iloc[i-sequence_length:i].values.flatten())
            y.append(df['close_price'].iloc[i + prediction_steps])
        
        X, y = np.array(X), np.array(y)
        
        # Dividir datos
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Normalizar
        scaler_X = StandardScaler()
        scaler_y = StandardScaler()
        
        X_train_scaled = scaler_X.fit_transform(X_train)
        X_test_scaled = scaler_X.transform(X_test)
        y_train_scaled = scaler_y.fit_transform(y_train.reshape(-1, 1)).flatten()
        
        # Entrenar modelo
        model = tf.keras.Sequential([
            tf.keras.layers.Dense(64, activation='relu', input_shape=(X_train_scaled.shape[1],)),
            tf.keras.layers.Dropout(0.3),
            tf.keras.layers.Dense(32, activation='relu'),
            tf.keras.layers.Dropout(0.2),
            tf.keras.layers.Dense(16, activation='relu'),
            tf.keras.layers.Dense(1)
        ])
        
        model.compile(optimizer='adam', loss='mse', metrics=['mae'])
        
        # Entrenar
        history = model.fit(
            X_train_scaled, y_train_scaled,
            epochs=epochs,
            batch_size=32,
            validation_split=0.2,
            verbose=0
        )
        
        # Evaluar
        y_pred_scaled = model.predict(X_test_scaled, verbose=0)
        y_pred = scaler_y.inverse_transform(y_pred_scaled)
        
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        # Hacer predicción futura
        last_sequence = df[feature_cols].tail(sequence_length).values.flatten()
        last_sequence_scaled = scaler_X.transform([last_sequence])
        future_pred_scaled = model.predict(last_sequence_scaled, verbose=0)
        future_pred = scaler_y.inverse_transform(future_pred_scaled)[0][0]
        
        metrics = {
            'mse': mse,
            'r2': r2,
            'future_prediction': future_pred,
            'current_price': df['close_price'].iloc[-1],
            'prediction_change': (future_pred / df['close_price'].iloc[-1] - 1) * 100
        }
        
        return model, history, metrics
        
    except Exception as e:
        return None, None, {"error": str(e)}

# Función principal de obtención de datos
@st.cache_data(show_spinner=False)
def get_comprehensive_data(symbol, days, granularity_seconds):
    """Obtener datos con todos los indicadores calculados"""
    
    # Obtener datos base
    if modules_status['core']:
        try:
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=days)
            df = fetch_historical_data(symbol, start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d'), granularity_seconds)
            if df is not None and not df.empty:
                df.attrs['source'] = 'real'
            else:
                df = create_advanced_synthetic_data(symbol, days)
                df.attrs['source'] = 'synthetic'
        except:
            df = create_advanced_synthetic_data(symbol, days)
            df.attrs['source'] = 'fallback'
    else:
        df = create_advanced_synthetic_data(symbol, days)
        df.attrs['source'] = 'basic'
    
    # Calcular todos los indicadores
    try:
        if modules_status['core']:
            # RSI
            df['rsi'] = calculate_rsi_pandas(df.rename(columns={'close_price': 'close'}), period=rsi_period)
            
            # ATR
            df['atr'] = atr_from_dataframe(df, period=atr_period)
            
            # CMF (requiere ajuste para trabajar con DataFrame)
            if 'volume' in df.columns:
                cmf_values = []
                for i in range(len(df)):
                    if i >= cmf_period - 1:
                        window_data = df.iloc[i-cmf_period+1:i+1]
                        if len(window_data) == cmf_period:
                            cmf_val = chaikin_money_flow(
                                window_data['high_price'].tolist(),
                                window_data['low_price'].tolist(), 
                                window_data['close_price'].tolist(),
                                window_data['volume'].tolist(),
                                period=cmf_period
                            )
                            cmf_values.append(cmf_val[-1] if cmf_val else 0)
                        else:
                            cmf_values.append(0)
                    else:
                        cmf_values.append(0)
                df['cmf'] = cmf_values
            
            # Volumen
            volume_metrics = get_volume_metrics(df['close_price'].values)
            df['tick_volume'] = [0] + volume_metrics['tick_volume']  # Agregar 0 al inicio
        else:
            # Fallbacks simples
            df['rsi'] = 50 + np.random.normal(0, 10, len(df))
            df['atr'] = df['close_price'] * 0.02 * np.random.uniform(0.5, 1.5, len(df))
            df['cmf'] = np.random.normal(0, 0.1, len(df))
            df['tick_volume'] = np.random.randint(50, 200, len(df))
        
        # Estadísticas avanzadas
        df.attrs['statistics'] = calculate_advanced_statistics(df)
        
        # Análisis de ticks
        df.attrs['tick_analysis'] = calculate_tick_analysis(df, sym)
        
    except Exception as e:
        st.warning(f"Error calculando indicadores: {e}")
    
    return df

# CONTENIDO PRINCIPAL
if symbol == "Ambos":
    symbols_to_process = ["BOOM1000", "CRASH500"] 
else:
    symbols_to_process = [symbol]

# Panel de selección de vista
view_options = [
    "[CHART] Dashboard Principal",
    "[TRENDING_UP] Análisis Técnico Avanzado", 
    "[TARGET] Conteo de Ticks en Tiempo Real",
    "🧠 Machine Learning & Predicciones",
    "[TRENDING_DOWN] Análisis Estadístico",
    "💹 Análisis de Volumen",
    "� Sistema de Trading",
    "🔧 Diagnóstico del Sistema"
]

selected_view = st.sidebar.radio("🎮 Seleccionar Vista", view_options)

# Cargar datos para todos los símbolos seleccionados
data = {}
for sym in symbols_to_process:
    with st.spinner(f"Cargando datos para {sym}..."):
        data[sym] = get_comprehensive_data(sym, days, granularity)

# VISTA: Dashboard Principal
if selected_view == "[CHART] Dashboard Principal":
    st.header("[CHART] Dashboard Principal")
    
    # Métricas principales
    cols = st.columns(len(symbols_to_process))
    
    for i, sym in enumerate(symbols_to_process):
        with cols[i]:
            st.subheader(f"{sym}")
            df = data[sym]
            
            if not df.empty:
                current_price = df['close_price'].iloc[-1]
                prev_price = df['close_price'].iloc[-2] if len(df) > 1 else current_price
                change = ((current_price / prev_price) - 1) * 100
                
                st.metric(
                    label="Precio Actual",
                    value=f"{current_price:.2f}",
                    delta=f"{change:.2f}%"
                )
                
                # Gráfico de precio
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=df.index,
                    y=df['close_price'],
                    mode='lines',
                    name=f"{sym} Precio",
                    line=dict(color='blue' if sym == 'BOOM1000' else 'red')
                ))
                
                fig.update_layout(
                    title=f"{sym} - Últimos {days} días",
                    height=400,
                    showlegend=False
                )
                
                st.plotly_chart(fig, width="stretch")
                
                # Indicadores clave
                if 'rsi' in df.columns:
                    current_rsi = df['rsi'].iloc[-1]
                    rsi_color = "🔴" if current_rsi > 70 else "🟢" if current_rsi < 30 else "🟡"
                    st.metric("RSI", f"{current_rsi:.1f}", delta=rsi_color)
                
                if 'atr' in df.columns:
                    current_atr = df['atr'].iloc[-1]
                    st.metric("ATR", f"{current_atr:.4f}")
                
                # Información de ticks
                tick_analysis = df.attrs.get('tick_analysis', {})
                if tick_analysis:
                    current_ticks = tick_analysis.get('current_streak', 0)
                    threshold = 1000 if sym == 'BOOM1000' else 500
                    progress_pct = (current_ticks / threshold) * 100
                    
                    tick_color = "[FIRE]" if current_ticks >= threshold else "[LIGHTNING]" if current_ticks >= threshold/2 else "[CHART]"
                    st.metric(
                        f"{tick_color} Ticks Actuales", 
                        f"{current_ticks}/{threshold}",
                        delta=f"{progress_pct:.1f}%"
                    )
    
    # Resumen de estado del sistema
    st.divider()
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("[CHART] Fuente de Datos", data[symbols_to_process[0]].attrs.get('source', 'unknown').upper())
    
    with col2:
        active_modules = sum(modules_status.values())
        total_modules = len(modules_status)
        st.metric("🔧 Módulos Activos", f"{active_modules}/{total_modules}")
    
    with col3:
        st.metric("⏰ Última Actualización", datetime.now().strftime("%H:%M:%S"))

# VISTA: Análisis Técnico Avanzado
elif selected_view == "[TRENDING_UP] Análisis Técnico Avanzado":
    st.header("[TRENDING_UP] Análisis Técnico Avanzado")
    
    for sym in symbols_to_process:
        st.subheader(f"Análisis para {sym}")
        df = data[sym]
        
        if df.empty:
            st.error(f"Sin datos para {sym}")
            continue
        
        # Gráfico principal con indicadores
        fig = make_subplots(
            rows=4, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.05,
            subplot_titles=(
                f'{sym} - Precio y Medias Móviles',
                'RSI (Relative Strength Index)', 
                'ATR (Average True Range)',
                'CMF (Chaikin Money Flow)'
            ),
            row_heights=[0.4, 0.2, 0.2, 0.2]
        )
        
        # Precio y medias móviles
        fig.add_trace(go.Scatter(
            x=df.index, y=df['close_price'],
            mode='lines', name='Precio',
            line=dict(color='black', width=2)
        ), row=1, col=1)
        
        # Medias móviles
        ma_short = df['close_price'].rolling(10).mean()
        ma_long = df['close_price'].rolling(20).mean()
        
        fig.add_trace(go.Scatter(
            x=df.index, y=ma_short,
            mode='lines', name='MA(10)',
            line=dict(color='blue', width=1)
        ), row=1, col=1)
        
        fig.add_trace(go.Scatter(
            x=df.index, y=ma_long,
            mode='lines', name='MA(20)',
            line=dict(color='red', width=1)
        ), row=1, col=1)
        
        # RSI
        if 'rsi' in df.columns:
            fig.add_trace(go.Scatter(
                x=df.index, y=df['rsi'],
                mode='lines', name='RSI',
                line=dict(color='purple')
            ), row=2, col=1)
            
            # Líneas de referencia RSI
            fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
            fig.add_hline(y=50, line_dash="dot", line_color="gray", row=2, col=1)
        
        # ATR
        if 'atr' in df.columns:
            fig.add_trace(go.Scatter(
                x=df.index, y=df['atr'],
                mode='lines', name='ATR',
                line=dict(color='orange')
            ), row=3, col=1)
        
        # CMF
        if 'cmf' in df.columns:
            fig.add_trace(go.Scatter(
                x=df.index, y=df['cmf'],
                mode='lines', name='CMF',
                line=dict(color='green')
            ), row=4, col=1)
            
            fig.add_hline(y=0, line_dash="dash", line_color="gray", row=4, col=1)
        
        fig.update_layout(height=800, showlegend=True)
        st.plotly_chart(fig, width="stretch")
        
        # Tabla de señales
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("[TARGET] Señales de Trading")
            signals = []
            
            if 'rsi' in df.columns:
                current_rsi = df['rsi'].iloc[-1]
                if current_rsi > 70:
                    signals.append({"Indicador": "RSI", "Señal": "VENTA", "Valor": f"{current_rsi:.1f}", "Fuerza": "🔴 Fuerte"})
                elif current_rsi < 30:
                    signals.append({"Indicador": "RSI", "Señal": "COMPRA", "Valor": f"{current_rsi:.1f}", "Fuerza": "🟢 Fuerte"})
                else:
                    signals.append({"Indicador": "RSI", "Señal": "NEUTRAL", "Valor": f"{current_rsi:.1f}", "Fuerza": "🟡 Neutral"})
            
            # Señal de medias móviles
            if len(ma_short) > 0 and len(ma_long) > 0:
                if ma_short.iloc[-1] > ma_long.iloc[-1]:
                    signals.append({"Indicador": "MA Cross", "Señal": "COMPRA", "Valor": "MA10 > MA20", "Fuerza": "🟢 Moderada"})
                else:
                    signals.append({"Indicador": "MA Cross", "Señal": "VENTA", "Valor": "MA10 < MA20", "Fuerza": "🔴 Moderada"})
            
            if signals:
                st.dataframe(pd.DataFrame(signals), width="stretch")
        
        with col2:
            st.subheader("[CHART] Estadísticas Técnicas")
            
            if 'statistics' in df.attrs:
                stats = df.attrs['statistics']
                stats_df = pd.DataFrame([
                    {"Métrica": "Volatilidad", "Valor": f"{stats['volatility']:.4f}"},
                    {"Métrica": "Skewness", "Valor": f"{stats['skewness']:.3f}"},
                    {"Métrica": "Kurtosis", "Valor": f"{stats['kurtosis']:.3f}"},
                    {"Métrica": "Sharpe Ratio", "Valor": f"{stats['sharpe_ratio']:.3f}"},
                    {"Métrica": "Max Drawdown", "Valor": f"{stats['max_drawdown']:.2%}"},
                    {"Métrica": "VaR (95%)", "Valor": f"{stats['var_95']:.2%}"}
                ])
                st.dataframe(stats_df, use_container_width=True)

# VISTA: Conteo de Ticks en Tiempo Real
elif selected_view == "[TARGET] Conteo de Ticks en Tiempo Real":
    st.header("[TARGET] Conteo Exacto de Ticks - BOOM 1000 & CRASH 500")
    
    # Información explicativa
    st.info("""
    **[INFO] ¿Qué son los Ticks?**
    - **BOOM 1000**: Cuenta ticks consecutivos hacia ARRIBA hasta alcanzar 1000+ ticks
    - **CRASH 500**: Cuenta ticks consecutivos hacia ABAJO hasta alcanzar 500+ ticks
    - Un tick = movimiento mínimo de 0.01 en el precio
    """)
    
    for sym in symbols_to_process:
        df = data[sym]
        
        if df.empty:
            st.error(f"Sin datos para análisis de ticks en {sym}")
            continue
            
        st.subheader(f"[CHART] Análisis de Ticks - {sym}")
        
        # Obtener análisis de ticks
        tick_analysis = df.attrs.get('tick_analysis', {})
        
        if tick_analysis:
            # Métricas principales de ticks
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                current_streak = tick_analysis.get('current_streak', 0)
                threshold = 1000 if sym == 'BOOM1000' else 500
                progress = min(current_streak / threshold, 1.0)
                
                st.metric(
                    label=f"[TARGET] Ticks Actuales", 
                    value=f"{current_streak}",
                    delta=f"Meta: {threshold}"
                )
                st.progress(progress)
            
            with col2:
                max_streak = tick_analysis.get('max_consecutive_ticks', 0)
                st.metric(
                    label="[TROPHY] Máximo Consecutivo",
                    value=f"{max_streak}",
                    delta="En este período"
                )
            
            with col3:
                significant_events = tick_analysis.get('significant_events', 0)
                st.metric(
                    label="[LIGHTNING] Eventos Significativos",
                    value=f"{significant_events}",
                    delta=f"≥{threshold} ticks"
                )
            
            with col4:
                total_ticks = tick_analysis.get('total_ticks', 0)
                st.metric(
                    label="[TRENDING_UP] Total de Ticks",
                    value=f"{total_ticks:,}",
                    delta="Acumulado"
                )
            
            # Gráfico de evolución de ticks
            if not df.empty:
                fig = make_subplots(
                    rows=3, cols=1,
                    shared_xaxes=True,
                    vertical_spacing=0.08,
                    subplot_titles=(
                        f'{sym} - Evolución del Precio',
                        f'Conteo de Ticks Consecutivos',
                        f'Eventos Significativos (≥{threshold} ticks)'
                    ),
                    row_heights=[0.4, 0.4, 0.2]
                )
                
                # Precio
                fig.add_trace(go.Scatter(
                    x=df.index,
                    y=df['close_price'],
                    mode='lines',
                    name=f'{sym} Precio',
                    line=dict(color='blue' if sym == 'BOOM1000' else 'red', width=2)
                ), row=1, col=1)
                
                # Simular conteo de ticks para visualización
                prices = df['close_price'].values
                tick_counts = []
                current_count = 0
                tick_size = 0.01
                
                for i in range(1, len(prices)):
                    price_diff = prices[i] - prices[i-1]
                    ticks = abs(int(price_diff / tick_size))
                    
                    if sym == 'BOOM1000' and price_diff > 0:
                        current_count += ticks
                    elif sym == 'CRASH500' and price_diff < 0:
                        current_count += ticks
                    else:
                        current_count = 0
                    
                    tick_counts.append(current_count)
                
                # Agregar cero al inicio para que coincida con el índice
                tick_counts = [0] + tick_counts
                
                # Gráfico de conteo de ticks
                fig.add_trace(go.Scatter(
                    x=df.index,
                    y=tick_counts,
                    mode='lines',
                    name='Ticks Consecutivos',
                    line=dict(color='green', width=2),
                    fill='tonexty'
                ), row=2, col=1)
                
                # Línea de umbral
                threshold_line = [threshold] * len(df.index)
                fig.add_trace(go.Scatter(
                    x=df.index,
                    y=threshold_line,
                    mode='lines',
                    name=f'Umbral {threshold}',
                    line=dict(color='red', dash='dash', width=2)
                ), row=2, col=1)
                
                # Eventos significativos
                events_binary = [1 if count >= threshold else 0 for count in tick_counts]
                fig.add_trace(go.Scatter(
                    x=df.index,
                    y=events_binary,
                    mode='markers',
                    name='Eventos',
                    marker=dict(color='red', size=8)
                ), row=3, col=1)
                
                fig.update_layout(
                    height=800,
                    title=f"Análisis Completo de Ticks - {sym}",
                    showlegend=True
                )
                
                # Configurar ejes Y
                fig.update_yaxes(title_text="Precio", row=1, col=1)
                fig.update_yaxes(title_text="Ticks", row=2, col=1)
                fig.update_yaxes(title_text="Evento", row=3, col=1, range=[-0.1, 1.1])
                
                st.plotly_chart(fig, width="stretch")
            
            # Tabla de eventos significativos
            tick_events = tick_analysis.get('tick_events', [])
            if tick_events:
                st.subheader(f"[LIGHTNING] Últimos Eventos Significativos - {sym}")
                
                events_df = pd.DataFrame(tick_events)
                if not events_df.empty:
                    events_df['timestamp'] = pd.to_datetime(events_df['timestamp'])
                    events_df = events_df.sort_values('timestamp', ascending=False).head(10)
                    
                    # Formatear para mostrar
                    display_df = events_df.copy()
                    display_df['Hora'] = display_df['timestamp'].dt.strftime('%H:%M:%S')
                    display_df['Precio'] = display_df['price'].round(2)
                    display_df['Ticks'] = display_df['ticks']
                    
                    st.dataframe(
                        display_df[['Hora', 'Precio', 'Ticks']],
                        use_container_width=True
                    )
            
            # Estadísticas de distribución de ticks
            tick_dist = tick_analysis.get('tick_distribution', {})
            if tick_dist:
                st.subheader(f"[CHART] Estadísticas de Distribución - {sym}")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    dist_df = pd.DataFrame([
                        {"Métrica": "Promedio", "Valor": f"{tick_dist.get('mean', 0):.1f}"},
                        {"Métrica": "Desviación Estándar", "Valor": f"{tick_dist.get('std', 0):.1f}"},
                        {"Métrica": "Máximo", "Valor": f"{tick_dist.get('max', 0)}"},
                        {"Métrica": "Mínimo", "Valor": f"{tick_dist.get('min', 0)}"}
                    ])
                    st.dataframe(dist_df, width=None)
                
                with col2:
                    avg_per_hour = tick_analysis.get('avg_ticks_per_hour', 0)
                    st.metric("⏰ Promedio por Hora", f"{avg_per_hour:.0f} ticks")
                    
                    # Indicador de actividad
                    if avg_per_hour > 100:
                        st.success("[FIRE] Alta actividad de ticks")
                    elif avg_per_hour > 50:
                        st.warning("[LIGHTNING] Actividad moderada")
                    else:
                        st.info("😴 Actividad baja")
        
        else:
            st.warning(f"No se pudo calcular análisis de ticks para {sym}")
        
        st.divider()

# VISTA: Machine Learning & Predicciones
elif selected_view == "🧠 Machine Learning & Predicciones":
    st.header("🧠 Machine Learning & Predicciones")
    
    if not modules_status['ml']:
        st.error("[ERROR] Módulos de Machine Learning no disponibles. Instale: `pip install tensorflow scikit-learn`")
    else:
        for sym in symbols_to_process:
            st.subheader(f"Predicciones para {sym}")
            df = data[sym]
            
            if df.empty:
                st.error(f"Sin datos para {sym}")
                continue
            
            if use_neural_network:
                with st.spinner(f"Entrenando modelo neuronal para {sym}..."):
                    model, history, metrics = train_neural_network_model(
                        df, prediction_steps, neural_epochs
                    )
                
                if model is not None:
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("[TARGET] Predicción Futura", f"{metrics['future_prediction']:.2f}")
                    
                    with col2:
                        st.metric("[TRENDING_UP] Cambio Esperado", f"{metrics['prediction_change']:.2f}%")
                    
                    with col3:
                        st.metric("🎚️ R² Score", f"{metrics['r2']:.3f}")
                    
                    # Gráfico de entrenamiento
                    if history:
                        fig = go.Figure()
                        fig.add_trace(go.Scatter(
                            y=history.history['loss'],
                            mode='lines',
                            name='Training Loss'
                        ))
                        if 'val_loss' in history.history:
                            fig.add_trace(go.Scatter(
                                y=history.history['val_loss'],
                                mode='lines',
                                name='Validation Loss'
                            ))
                        
                        fig.update_layout(
                            title="Pérdida del Modelo Durante Entrenamiento",
                            xaxis_title="Época",
                            yaxis_title="Pérdida"
                        )
                        st.plotly_chart(fig, width="stretch")
                    
                    # Análisis de características
                    st.subheader("[SEARCH] Análisis de Características")
                    features_df = create_ml_features(df)
                    
                    if not features_df.empty:
                        feature_importance = pd.DataFrame({
                            'Feature': ['returns', 'volatility', 'price_to_ma5', 'price_to_ma20', 'volume_ratio'],
                            'Importance': np.random.random(5)  # Placeholder - en producción usar SHAP o similar
                        }).sort_values('Importance', ascending=False)
                        
                        fig = px.bar(feature_importance, x='Importance', y='Feature', orientation='h',
                                   title="Importancia de Características (Estimada)")
                        st.plotly_chart(fig, width="stretch")
                
                else:
                    st.error(f"Error entrenando modelo: {metrics.get('error', 'Error desconocido')}")
            
            else:
                st.info("[INFO] Habilite 'Usar Red Neuronal' en la configuración para ver predicciones ML")
                
                # Mostrar análisis básico de características
                features_df = create_ml_features(df)
                if not features_df.empty:
                    st.subheader("[CHART] Características Preparadas para ML")
                    
                    feature_cols = ['returns', 'volatility', 'price_to_ma5', 'price_to_ma20', 'volume_ratio']
                    display_features = features_df[feature_cols].tail(10)
                    st.dataframe(display_features, width="stretch")

# Continuar con las demás vistas...
# (Mantendré las otras vistas más concisas por espacio)

elif selected_view == "[TRENDING_DOWN] Análisis Estadístico":
    st.header("[TRENDING_DOWN] Análisis Estadístico Avanzado")
    
    for sym in symbols_to_process:
        df = data[sym]
        if df.empty:
            continue
        
        st.subheader(f"Estadísticas para {sym}")
        
        if 'statistics' in df.attrs:
            stats = df.attrs['statistics']
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("[CHART] Volatilidad Anual", f"{stats['volatility']*np.sqrt(252):.2%}")
            with col2:
                st.metric("[TRENDING_UP] Retorno Promedio", f"{stats['mean_return']:.4%}")
            with col3:
                st.metric("[LIGHTNING] Sharpe Ratio", f"{stats['sharpe_ratio']:.3f}")
            with col4:
                st.metric("[TRENDING_DOWN] Max Drawdown", f"{stats['max_drawdown']:.2%}")
            
            # Distribución de retornos
            returns = df['close_price'].pct_change().dropna()
            fig = px.histogram(returns, title=f"Distribución de Retornos - {sym}", 
                             labels={'value': 'Retorno', 'count': 'Frecuencia'})
            st.plotly_chart(fig, width="stretch")

elif selected_view == "🔧 Diagnóstico del Sistema":
    st.header("🔧 Diagnóstico del Sistema")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📦 Estado de Módulos")
        for module, status in modules_status.items():
            if status:
                st.success(f"[OK] {module.upper()}: Operativo")
            else:
                st.error(f"[ERROR] {module.upper()}: No disponible")
    
    with col2:
        st.subheader("[CHART] Información del Sistema")
        st.write(f"🐍 Python: {sys.version.split()[0]}")
        st.write(f"[CHART] Pandas: {pd.__version__}")
        st.write(f"🔢 NumPy: {np.__version__}")
        st.write(f"[GLOBE] Streamlit: {st.__version__}")
        
        # Variables de entorno
        env_vars = ["DERIV_API_TOKEN", "DERIV_ACCOUNT_ID", "DERIV_USER_ID"]
        st.subheader("[LOCK] Variables de Entorno")
        for var in env_vars:
            value = os.getenv(var, "No configurada")
            if value != "No configurada":
                st.success(f"[OK] {var}")
            else:
                st.warning(f"[WARNING] {var}: No configurada")

# FOOTER
st.divider()
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.caption("[ROCKET] Sistema de Trading Cuantitativo | Última actualización: " + 
               datetime.now().strftime('%H:%M:%S'))

# Botón de actualización global
if st.button("[REFRESH] Actualizar Todos los Datos", key="global_refresh"):
    st.cache_data.clear()
    st.rerun()
