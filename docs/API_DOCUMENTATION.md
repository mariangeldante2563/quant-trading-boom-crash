# API del Sistema de Trading Cuantitativo

Este documento describe la API pública del sistema de trading cuantitativo, incluyendo las clases y funciones principales disponibles para desarrolladores que quieran extender o integrar con el sistema.

## Módulos Principales

El sistema está organizado en los siguientes módulos principales:

### 1. Conexión a la API de Deriv (`src/data/deriv_websocket.py`)

Este módulo proporciona la conexión en tiempo real a la API de Deriv para obtener datos de los índices Boom y Crash.

#### Clase Principal: `DerivWebSocketClient`

```python
from src.data.deriv_websocket import DerivWebSocketClient

# Crear cliente
client = DerivWebSocketClient(api_token="YOUR_API_TOKEN", app_id=24914)

# Conectar
await client.connect()

# Autorizar
await client.authorize()

# Suscribirse a ticks
async def handle_tick(tick):
    print(f"Recibido: {tick['symbol']} - Precio: {tick['price']}")

subscription_id = await client.subscribe_ticks("BOOM1000", handle_tick)

# Procesar mensajes (normalmente en bucle continuo)
await client.process_messages()

# Cancelar suscripción
await client.unsubscribe(subscription_id)

# Cerrar conexión
await client.close()
```

### 2. Cálculo de Indicadores (`src/indicators/`)

El sistema proporciona varios indicadores técnicos optimizados para el análisis en tiempo real.

#### RSI - Relative Strength Index (`src/indicators/rsi.py`)

```python
from src.indicators.rsi import calculate_rsi, calculate_rsi_pandas, calculate_rsi_numpy, calculate_rsi_numba

# Usando pandas DataFrame
import pandas as pd
df = pd.DataFrame({'close': [100, 102, 98, 101, 105]})
rsi = calculate_rsi_pandas(df, period=14)

# Usando numpy array (más eficiente)
import numpy as np
prices = np.array([100, 102, 98, 101, 105])
rsi = calculate_rsi_numpy(prices, period=14)

# Usando implementación numba (máxima eficiencia)
rsi = calculate_rsi_numba(prices, period=14)

# Función general (usa la implementación más eficiente disponible)
rsi = calculate_rsi(prices, period=14)
```

#### ATR - Average True Range (`src/indicators/atr.py`)

```python
from src.indicators.atr import calculate_atr

# Calcular ATR con un DataFrame
atr = calculate_atr(df, period=14)
```

#### CMF - Chaikin Money Flow (`src/indicators/chaikin_money_flow.py`)

```python
from src.indicators.chaikin_money_flow import calculate_cmf

# Calcular CMF con un DataFrame que contiene high, low, close y volume
cmf = calculate_cmf(df, period=21)
```

### 3. Conexión a Base de Datos (`src/data/mysql_connector.py`)

Este módulo proporciona un conector optimizado para MySQL con soporte para pool de conexiones.

#### Clase Principal: `MySQLConnector`

```python
from src.data.mysql_connector import MySQLConnector

# Crear conector
db = MySQLConnector(
    host='localhost',
    port=3306,
    user='user',
    password='password',
    database='quant_trading_deriv',
    pool_size=10
)

# Ejecutar consulta simple
results = db.execute_query("SELECT * FROM ticks LIMIT 100")

# Consulta con parámetros
params = {'symbol': 'BOOM1000', 'limit': 50}
results = db.execute_query(
    "SELECT * FROM ticks WHERE symbol = %(symbol)s LIMIT %(limit)s", 
    params
)

# Obtener como DataFrame
df = db.query_to_dataframe(
    "SELECT timestamp, price FROM ticks WHERE symbol = %(symbol)s ORDER BY timestamp DESC LIMIT 1000",
    {'symbol': 'BOOM1000'}
)

# Insertar datos
db.execute_query(
    "INSERT INTO ticks (symbol, price, timestamp) VALUES (%(symbol)s, %(price)s, %(timestamp)s)",
    {'symbol': 'BOOM1000', 'price': 123.45, 'timestamp': '2023-01-01 12:00:00'}
)

# Insertar múltiples filas
data = [
    {'symbol': 'BOOM1000', 'price': 123.45, 'timestamp': '2023-01-01 12:00:00'},
    {'symbol': 'CRASH500', 'price': 456.78, 'timestamp': '2023-01-01 12:00:01'}
]
db.batch_insert("ticks", data)
```

### 4. Dashboard (`src/dashboard/dashboard.py`)

Interfaz Streamlit para visualización de datos e indicadores.

```python
# El dashboard se ejecuta normalmente mediante:
# python run_dashboard.py
```

## Scripts de Ejecución

El sistema incluye varios scripts para facilitar la ejecución:

### 1. Streaming de Datos (`run_stream.py`)

```bash
# Iniciar streaming para símbolos por defecto (BOOM1000, CRASH500)
python run_stream.py

# Especificar símbolos
python run_stream.py --symbols BOOM1000 CRASH500

# Modo depuración
python run_stream.py --debug

# Sin almacenamiento en base de datos (solo para pruebas)
python run_stream.py --no-store
```

### 2. Actualización de Indicadores (`run_update_indicators.py`)

```bash
# Actualizar todos los indicadores
python run_update_indicators.py --all

# Actualizar solo RSI
python run_update_indicators.py --indicator rsi

# Actualizar RSI con período específico
python run_update_indicators.py --indicator rsi --period 14

# Actualización continua (cada minuto)
python run_update_indicators.py --indicator rsi --auto-update
```

### 3. Dashboard (`run_dashboard.py`)

```bash
# Iniciar dashboard en puerto por defecto (8501)
python run_dashboard.py

# Especificar puerto
python run_dashboard.py --port 8502

# Modo debug
python run_dashboard.py --debug
```

## Pruebas

El sistema incluye pruebas unitarias e integradas:

```bash
# Ejecutar todas las pruebas
python run_tests.py

# Pruebas para un módulo específico
python run_tests.py --module rsi

# Modo detallado
python run_tests.py --verbose
```

## Optimización del Rendimiento

Para analizar y optimizar el rendimiento de los cálculos de indicadores:

```bash
# Ejecutar benchmark de RSI
python scripts/benchmark_rsi.py
```