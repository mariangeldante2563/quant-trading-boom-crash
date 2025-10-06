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
    from src.data.deriv_websocket_real import fetch_deriv_data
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
    """
    try:
        # Convertir fechas a timestamps
        start_datetime = datetime.strptime(start_date, "%Y-%m-%d")
        end_datetime = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1) - timedelta(seconds=1)
        
        start_timestamp = int(start_datetime.timestamp())
        end_timestamp = int(end_datetime.timestamp())
        
        # Construir URL de la API
        url = "https://api.deriv.com/api/candles"
        
        headers = {
            "Content-Type": "application/json"
        }
        
        # Construir payload
        payload = {
            "app_id": 24914,  # App ID registrada en Deriv
            "symbol": symbol,
            "granularity": granularity,
            "start": start_timestamp,
            "end": end_timestamp
        }
        
        if API_TOKEN and API_TOKEN != "demo_token":
            payload["token"] = API_TOKEN
        
        logger.info(f"Solicitando datos históricos para {symbol} desde {start_date} hasta {end_date}")
        # Evitar bloqueos largos: establecer timeout corto
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=HTTP_TIMEOUT)
        except Exception as e:
            logger.error(f"Timeout/Network al solicitar datos históricos: {e}")
            return pd.DataFrame()
        
        if response.status_code == 200:
            data = response.json()
            
            if "error" in data:
                logger.error(f"Error API: {data['error']['message']}")
                return pd.DataFrame()
            
            # Procesar datos
            return process_historical_data(data["candles"])
        else:
            logger.error(f"Error en respuesta API: {response.status_code} - {response.text}")
            return pd.DataFrame()
            
    except Exception as e:
        logger.error(f"Error obteniendo datos históricos: {e}")
        return pd.DataFrame()

def process_historical_data(candles: List[Dict[str, Any]]) -> pd.DataFrame:
    """
    Procesa datos históricos recibidos de la API
    
    Args:
        candles: Lista de velas recibidas de la API
        
    Returns:
        DataFrame con datos procesados
    """
    # Crear DataFrame
    df = pd.DataFrame(candles)
    
    # Convertir epoch a datetime
    if 'epoch' in df.columns:
        df['timestamp'] = pd.to_datetime(df['epoch'], unit='s')
        df.set_index('timestamp', inplace=True)
    
    # Renombrar columnas
    column_map = {
        'open': 'open_price',
        'high': 'high_price',
        'low': 'low_price',
        'close': 'close_price',
    }
    df.rename(columns=column_map, inplace=True)
    
    return df

def fetch_boom_data(start_date: str, end_date: str, granularity: int = 60) -> pd.DataFrame:
    """
    Obtiene datos históricos de BOOM1000
    
    Args:
        start_date: Fecha de inicio en formato YYYY-MM-DD
        end_date: Fecha de fin en formato YYYY-MM-DD
        granularity: Granularidad en segundos
        
    Returns:
        DataFrame con datos históricos
    """
    return fetch_historical_data("BOOM1000", start_date, end_date, granularity)

def fetch_crash_data(start_date: str, end_date: str, granularity: int = 60) -> pd.DataFrame:
    """
    Obtiene datos históricos de CRASH500
    
    Args:
        start_date: Fecha de inicio en formato YYYY-MM-DD
        end_date: Fecha de fin en formato YYYY-MM-DD
        granularity: Granularidad en segundos
        
    Returns:
        DataFrame con datos históricos
    """
    return fetch_historical_data("CRASH500", start_date, end_date, granularity)