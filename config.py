"""
Archivo de configuración para el sistema de trading cuantitativo
Contiene todas las constantes y parámetros utilizados en el sistema
"""

import os

#############################################
# CONFIGURACIÓN DE API Y AUTENTICACIÓN
#############################################

# Credenciales de la API de Deriv
API_TOKEN = os.getenv("DERIV_API_TOKEN", "")  # Token de autenticación para la API (leer de variables de entorno)
API_KEY = API_TOKEN  # Alias para compatibilidad con diferentes módulos
API_SECRET = os.getenv("DERIV_API_SECRET", "")  # No se usa actualmente en la API de Deriv

# Información de la cuenta
ACCOUNT_ID = os.getenv("DERIV_ACCOUNT_ID", "")  # ID de cuenta en la plataforma Deriv
USER_ID = os.getenv("DERIV_USER_ID", "")  # ID de usuario en la plataforma Deriv

#############################################
# CONFIGURACIÓN DE BASE DE DATOS MYSQL
#############################################

DB_HOST = os.getenv("DB_HOST", "localhost")  # Host de la base de datos
DB_PORT = int(os.getenv("DB_PORT", "3306"))  # Puerto MySQL estándar
DB_USER = os.getenv("DB_USER", "root")  # Usuario de la base de datos
DB_PASSWORD = os.getenv("DB_PASSWORD", "")  # Contraseña (vacía para entorno local)
DB_NAME = os.getenv("DB_NAME", "quant_trading_deriv")  # Nombre de la base de datos
DB_CHARSET = "utf8mb4"  # Soporte completo de caracteres Unicode
DB_COLLATION = "utf8mb4_unicode_ci"  # Colación insensible a mayúsculas/minúsculas
TICK_SIZE = 0.01  # Tamaño mínimo de movimiento de precio

#############################################
# CONFIGURACIÓN DE SÍMBOLOS
#############################################

# Nombres de los índices sintéticos
BOOM_INDEX = "BOOM1000"  # Índice Boom con umbral de 1000 ticks
CRASH_INDEX = "CRASH500"  # Índice Crash con umbral de 500 ticks

# Umbrales para eventos significativos
BOOM_TICK_THRESHOLD = 1000  # Número de ticks para considerar un spike en BOOM
CRASH_TICK_THRESHOLD = 500  # Número de ticks para considerar un drop en CRASH

#############################################
# CONFIGURACIÓN DE INDICADORES TÉCNICOS
#############################################

# RSI (Relative Strength Index)
RSI_PERIOD = 21  # Período para el cálculo del RSI
RSI_OVERBOUGHT = 80  # Nivel de sobrecompra
RSI_OVERSOLD = 10  # Nivel de sobreventa (más bajo de lo normal para estos índices)

# ATR (Average True Range)
ATR_PERIOD = 14  # Período para el cálculo del ATR

# CMF (Chaikin Money Flow)
CHAIKIN_PERIOD = 20  # Período para el cálculo del CMF

#############################################
# CONFIGURACIÓN DE SESIONES DE TRADING
#############################################

# Sesiones importantes (formato 24h, GMT)
LONDON_NY_OVERLAP_START = "08:00"  # Inicio de superposición Londres-Nueva York
LONDON_NY_OVERLAP_END = "12:00"    # Fin de superposición Londres-Nueva York
VOLUME_SESSION_START = "08:00"     # Inicio de sesión de mayor volumen
VOLUME_SESSION_END = "12:00"       # Fin de sesión de mayor volumen

#############################################
# CONFIGURACIÓN DE PATRONES DE TRADING
#############################################

# Configuración para Fair Value Gaps (FVG)
FVG_MIN_SIZE = 5  # Tamaño mínimo del gap en pips para considerarlo válido
FVG_MIN_VOLUME = 20  # Volumen mínimo relativo para validación

# Configuración para Imbalances (desequilibrios de precio)
IMBALANCE_MIN_SIZE = 3  # Tamaño mínimo del desequilibrio en pips
IMBALANCE_MIN_VOLUME_RATIO = 2.5  # Ratio mínimo de volumen compradores/vendedores

#############################################
# CONFIGURACIÓN DE STREAMING Y RENDIMIENTO
#############################################

# Parámetros de latencia y actualización
STREAMING_LATENCY_MAX = 100  # Latencia máxima aceptable en milisegundos
UPDATE_FREQUENCY_SECONDS = 1  # Frecuencia de actualización para websockets
RECONNECT_DELAY = 5  # Segundos a esperar antes de reconectar en caso de error
MAX_RECONNECT_ATTEMPTS = 5  # Número máximo de intentos de reconexión

# Configuración del pool de conexiones
DB_POOL_SIZE = 10  # Tamaño del pool de conexiones a la base de datos
DB_POOL_MAX_OVERFLOW = 5  # Conexiones adicionales permitidas en picos de actividad

#############################################
# CONFIGURACIÓN DE SEGURIDAD
#############################################

# Tiempo de caducidad para tokens temporales (en segundos)
TOKEN_EXPIRY = 86400  # 24 horas
MAX_FAILED_ATTEMPTS = 5  # Intentos fallidos antes de bloquear temporalmente