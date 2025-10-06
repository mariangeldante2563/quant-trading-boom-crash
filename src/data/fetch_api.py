"""
Cliente API para Deriv - Obtención de datos históricos usando WebSocket
"""

import requests
import pandas as pd
import sys
import os
import json
import logging
import asyncio
import websockets
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Union, Any

# Configurar logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
HTTP_TIMEOUT = int(os.getenv("DERIV_HTTP_TIMEOUT", "5"))  # segundos

# Agregar el directorio raíz del proyecto al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

try:
    from config import API_KEY, API_TOKEN, ACCOUNT_ID
except ImportError:
    # Usar variables de entorno
    API_TOKEN = os.getenv("DERIV_API_TOKEN", "")
    ACCOUNT_ID = os.getenv("DERIV_ACCOUNT_ID", "")
    logger.info("Usando credenciales de variables de entorno")

# Importar cliente WebSocket
try:
    # Intentar import relativo primero
    from .deriv_websocket_real import fetch_deriv_data
except ImportError:
    try:
        # Intentar import absoluto
        from src.data.deriv_websocket_real import fetch_deriv_data
    except ImportError:
        try:
            # Intentar import directo
            from deriv_websocket_real import fetch_deriv_data
        except ImportError:
            logger.warning("No se pudo importar cliente WebSocket real. Usando fallback.")
            async def fetch_deriv_data(symbol, days=7, granularity=3600):
                return None

def fetch_historical_data(symbol: str, start_date: str, end_date: str, granularity: int = 60) -> pd.DataFrame:
    """
    Obtiene datos históricos usando WebSocket de Deriv
    
    Args:
        symbol: Símbolo (ej: "BOOM1000")
        start_date: Fecha de inicio en formato YYYY-MM-DD
        end_date: Fecha de fin en formato YYYY-MM-DD
        granularity: Granularidad en segundos (60=1min, 300=5min, etc)
        
    Returns:
        DataFrame con datos históricos
    """
    try:
        # Calcular días entre fechas
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        days = (end - start).days
        
        # Usar WebSocket para obtener datos reales
        logger.info(f"Obteniendo datos reales para {symbol} via WebSocket...")
        
        # Ejecutar función async en loop
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            df = loop.run_until_complete(fetch_deriv_data(symbol, days, granularity))
            
            if df is not None and not df.empty:
                logger.info(f"✅ Datos obtenidos: {len(df)} registros para {symbol}")
                return df
            else:
                logger.warning(f"⚠️ Sin datos del WebSocket para {symbol}")
                return pd.DataFrame()
                
        finally:
            loop.close()
        
    except Exception as e:
        logger.error(f"❌ Error obteniendo datos para {symbol}: {e}")
        return pd.DataFrame()

def get_boom_1000_data(days: int = 7) -> pd.DataFrame:
    """
    Obtiene datos históricos de BOOM1000
    
    Args:
        days: Número de días de historia
        
    Returns:
        DataFrame con datos de BOOM1000
    """
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days)
    
    return fetch_historical_data(
        symbol="BOOM1000",
        start_date=start_date.strftime('%Y-%m-%d'),
        end_date=end_date.strftime('%Y-%m-%d'),
        granularity=3600  # 1 hora
    )

def get_crash_500_data(days: int = 7) -> pd.DataFrame:
    """
    Obtiene datos históricos de CRASH500
    
    Args:
        days: Número de días de historia
        
    Returns:
        DataFrame con datos de CRASH500
    """
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days)
    
    return fetch_historical_data(
        symbol="CRASH500",
        start_date=start_date.strftime('%Y-%m-%d'),
        end_date=end_date.strftime('%Y-%m-%d'),
        granularity=3600  # 1 hora
    )

def get_available_symbols() -> List[str]:
    """
    Retorna lista de símbolos disponibles
    
    Returns:
        Lista de símbolos soportados
    """
    return ["BOOM1000", "CRASH500", "BOOM500", "CRASH1000"]

def test_api_connection() -> bool:
    """
    Prueba la conexión a la API
    
    Returns:
        True si la conexión es exitosa
    """
    try:
        # Intentar obtener datos de muestra
        data = get_boom_1000_data(days=1)
        
        if data is not None and not data.empty:
            logger.info("✅ Conexión API exitosa")
            return True
        else:
            logger.warning("⚠️ Conexión API sin datos")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error en conexión API: {e}")
        return False

if __name__ == "__main__":
    # Test básico si se ejecuta directamente
    print("Probando conexión API...")
    
    if test_api_connection():
        print("✅ API funcionando correctamente")
        
        # Mostrar datos de muestra
        boom_data = get_boom_1000_data(days=2)
        if not boom_data.empty:
            print(f"📊 BOOM1000: {len(boom_data)} registros")
            print(boom_data.tail(3))
    else:
        print("❌ Problemas con la API")