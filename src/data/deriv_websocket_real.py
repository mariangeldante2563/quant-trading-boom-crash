"""
Cliente WebSocket mejorado para Deriv API con datos reales
Configurado para usar credenciales del usuario y integración con dashboard
"""

import json
import websockets
import asyncio
import logging
import pandas as pd
import numpy as np
from datetime import datetime, timezone, timedelta
import os
import sys
from typing import Dict, List, Optional, Union, Callable
import traceback

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Import config with fallback
try:
    import config
    API_TOKEN = getattr(config, 'API_TOKEN', os.getenv('DERIV_API_TOKEN', ''))
    ACCOUNT_ID = getattr(config, 'ACCOUNT_ID', os.getenv('DERIV_ACCOUNT_ID', ''))
    USER_ID = getattr(config, 'USER_ID', os.getenv('DERIV_USER_ID', ''))
except ImportError:
    API_TOKEN = os.getenv('DERIV_API_TOKEN', '3vuW8vrzSDlaiOi')
    ACCOUNT_ID = os.getenv('DERIV_ACCOUNT_ID', 'VRTC14353449')
    USER_ID = os.getenv('DERIV_USER_ID', '101392')

class DerivRealTimeClient:
    """Cliente WebSocket para datos reales de Deriv"""
    
    def __init__(self, api_token=None, app_id=1089):
        """
        Inicializar cliente
        
        Args:
            api_token: Token de API de Deriv
            app_id: ID de aplicación (1089 es para aplicaciones de trading)
        """
        self.api_token = api_token or API_TOKEN
        self.app_id = app_id
        self.websocket = None
        self.is_connected = False
        self.is_authorized = False
        self.tick_data = {}
        self.callbacks = {}
        self.price_cache = {}
        
        # URL del WebSocket
        self.ws_url = f"wss://ws.derivws.com/websockets/v3?app_id={self.app_id}"
        
        logger.info(f"Cliente Deriv inicializado con app_id={app_id}")
        if self.api_token:
            logger.info(f"Token configurado: {self.api_token[:10]}...")
    
    async def connect(self):
        """Conectar al WebSocket"""
        try:
            logger.info(f"Conectando a {self.ws_url}")
            self.websocket = await websockets.connect(self.ws_url)
            self.is_connected = True
            logger.info("✅ Conectado al WebSocket de Deriv")
            
            # Auto-authorize si tenemos token
            if self.api_token:
                await self.authorize()
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Error conectando: {e}")
            self.is_connected = False
            return False
    
    async def authorize(self):
        """Autorizar con token de API"""
        if not self.is_connected:
            await self.connect()
        
        try:
            auth_msg = {
                "authorize": self.api_token,
                "req_id": 1
            }
            
            await self.websocket.send(json.dumps(auth_msg))
            response = await self.websocket.recv()
            data = json.loads(response)
            
            if "error" in data:
                logger.error(f"❌ Error autorización: {data['error']['message']}")
                self.is_authorized = False
                return False
            
            if "authorize" in data:
                self.is_authorized = True
                auth_info = data["authorize"]
                logger.info(f"✅ Autorizado: {auth_info.get('email', 'N/A')}")
                logger.info(f"   Cuenta: {auth_info.get('account_list', [{}])[0].get('loginid', 'N/A')}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"❌ Error en autorización: {e}")
            self.is_authorized = False
            return False
    
    async def subscribe_ticks(self, symbol, callback=None):
        """
        Suscribirse a ticks de un símbolo
        
        Args:
            symbol: Símbolo (ej: "BOOM1000", "CRASH500")
            callback: Función para procesar cada tick
        """
        if not self.is_connected:
            await self.connect()
        
        try:
            req_id = hash(f"ticks_{symbol}") % 10000
            
            tick_request = {
                "ticks": symbol,
                "subscribe": 1,
                "req_id": req_id
            }
            
            await self.websocket.send(json.dumps(tick_request))
            
            if callback:
                self.callbacks[req_id] = callback
            
            logger.info(f"📊 Suscrito a ticks de {symbol}")
            return req_id
            
        except Exception as e:
            logger.error(f"❌ Error suscribiendo a {symbol}: {e}")
            return None
    
    async def get_historical_data(self, symbol, granularity=60, count=100):
        """
        Obtener datos históricos
        
        Args:
            symbol: Símbolo del instrumento
            granularity: Granularidad en segundos (60=1min, 3600=1h)
            count: Número de velas
        """
        if not self.is_connected:
            await self.connect()
        
        try:
            req_id = hash(f"history_{symbol}_{granularity}") % 10000
            
            history_request = {
                "ticks_history": symbol,
                "adjust_start_time": 1,
                "count": count,
                "end": "latest",
                "granularity": granularity,
                "req_id": req_id,
                "style": "candles"
            }
            
            await self.websocket.send(json.dumps(history_request))
            response = await self.websocket.recv()
            data = json.loads(response)
            
            if "error" in data:
                logger.error(f"❌ Error datos históricos: {data['error']['message']}")
                return None
            
            if "candles" in data:
                candles = data["candles"]
                df = pd.DataFrame(candles)
                
                if not df.empty:
                    # Convertir epoch a datetime
                    df['datetime'] = pd.to_datetime(df['epoch'], unit='s')
                    df = df.rename(columns={
                        'open': 'open_price',
                        'high': 'high_price', 
                        'low': 'low_price',
                        'close': 'close_price'
                    })
                    df = df.set_index('datetime')
                    
                    logger.info(f"✅ Datos históricos {symbol}: {len(df)} registros")
                    return df
            
            return None
            
        except Exception as e:
            logger.error(f"❌ Error obteniendo históricos {symbol}: {e}")
            return None
    
    async def listen_forever(self):
        """Escuchar mensajes del WebSocket continuamente"""
        if not self.is_connected:
            await self.connect()
        
        try:
            logger.info("🎧 Iniciando escucha de WebSocket...")
            
            async for message in self.websocket:
                try:
                    data = json.loads(message)
                    await self.process_message(data)
                    
                except json.JSONDecodeError as e:
                    logger.error(f"❌ Error decodificando JSON: {e}")
                except Exception as e:
                    logger.error(f"❌ Error procesando mensaje: {e}")
                    
        except websockets.exceptions.ConnectionClosed:
            logger.warning("⚠️ Conexión WebSocket cerrada")
            self.is_connected = False
        except Exception as e:
            logger.error(f"❌ Error en listen_forever: {e}")
    
    async def process_message(self, data):
        """Procesar mensaje recibido del WebSocket"""
        try:
            # Ticks en tiempo real
            if "tick" in data:
                tick = data["tick"]
                symbol = tick.get("symbol", "")
                price = tick.get("quote", 0)
                timestamp = datetime.fromtimestamp(tick.get("epoch", 0))
                
                # Actualizar cache
                self.price_cache[symbol] = {
                    'price': price,
                    'timestamp': timestamp,
                    'bid': tick.get('bid'),
                    'ask': tick.get('ask')
                }
                
                # Ejecutar callbacks
                req_id = data.get("req_id", "")
                if req_id in self.callbacks:
                    await self.callbacks[req_id](tick)
                
                logger.debug(f"📈 {symbol}: {price} @ {timestamp}")
            
            # Respuesta de autorización
            elif "authorize" in data:
                logger.info("✅ Mensaje de autorización procesado")
            
            # Errores
            elif "error" in data:
                error = data["error"]
                logger.error(f"❌ Error API: {error.get('message', 'Unknown')}")
            
            # Otros mensajes
            else:
                logger.debug(f"📨 Mensaje: {data.get('msg_type', 'unknown')}")
                
        except Exception as e:
            logger.error(f"❌ Error procesando mensaje: {e}")
    
    def get_latest_price(self, symbol):
        """Obtener último precio conocido"""
        return self.price_cache.get(symbol, {})
    
    def get_all_prices(self):
        """Obtener todos los precios actuales"""
        return self.price_cache.copy()
    
    async def disconnect(self):
        """Desconectar del WebSocket"""
        if self.websocket:
            await self.websocket.close()
            self.is_connected = False
            logger.info("🔌 Desconectado del WebSocket")

# Funciones de conveniencia
async def fetch_deriv_data(symbol, days=7, granularity=3600):
    """
    Función simple para obtener datos históricos
    
    Args:
        symbol: Símbolo del instrumento
        days: Días de historia
        granularity: Granularidad en segundos
    
    Returns:
        DataFrame con datos históricos o None
    """
    client = DerivRealTimeClient()
    
    try:
        await client.connect()
        
        # Calcular count basado en días y granularidad (asegurar que granularity sea int)
        granularity_int = int(granularity) if isinstance(granularity, str) else granularity
        count = min(1000, (days * 24 * 3600) // granularity_int)
        
        df = await client.get_historical_data(symbol, granularity_int, count)
        await client.disconnect()
        
        return df
        
    except Exception as e:
        logger.error(f"❌ Error en fetch_deriv_data: {e}")
        await client.disconnect()
        return None

# Función para testing
async def test_connection():
    """Probar conexión y autorización"""
    client = DerivRealTimeClient()
    
    try:
        # Conectar
        connected = await client.connect()
        if not connected:
            print("❌ No se pudo conectar")
            return False
        
        print("✅ Conectado al WebSocket")
        
        # Probar autorización
        if client.api_token:
            authorized = await client.authorize()
            if authorized:
                print("✅ Autorización exitosa")
            else:
                print("⚠️ Autorización fallida")
        
        # Obtener datos de muestra
        print("📊 Obteniendo datos de muestra...")
        boom_data = await client.get_historical_data("BOOM1000", 3600, 10)
        
        if boom_data is not None:
            print(f"✅ Datos BOOM1000: {len(boom_data)} registros")
            print(boom_data.tail(3))
        else:
            print("⚠️ No se pudieron obtener datos BOOM1000")
        
        await client.disconnect()
        return True
        
    except Exception as e:
        print(f"❌ Error en test: {e}")
        await client.disconnect()
        return False

if __name__ == "__main__":
    # Ejecutar test si se llama directamente
    asyncio.run(test_connection())