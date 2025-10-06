"""
Cliente WebSocket para la API de Deriv
Permite recibir datos en tiempo real de los índices Boom 1000 y Crash 500
"""

import json
import websockets
import asyncio
import logging
import pandas as pd
import numpy as np
from datetime import datetime, timezone
import traceback
import sys
import os
from typing import Dict, List, Optional, Union, Callable

# Configurar logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Agregar el directorio raíz del proyecto al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

try:
    from config import API_TOKEN, ACCOUNT_ID
except ImportError:
    # Valores por defecto si no se puede importar config.py
    API_TOKEN = "demo_token"
    ACCOUNT_ID = "demo_account"
    logger.warning("No se pudo importar configuración. Usando valores por defecto.")

class DerivWebSocketClient:
    """Cliente WebSocket para API de Deriv"""
    
    def __init__(self, api_token=API_TOKEN, app_id=24914):
        """
        Inicializa el cliente WebSocket
        
        Args:
            api_token: Token de API de Deriv
            app_id: ID de la aplicación registrada en Deriv
        """
        self.api_token = api_token
        self.app_id = app_id
        self.websocket = None
        self.active_streams = {}
        self.is_connected = False
        self.callbacks = {}
        self.authorized = False
        self.api_url = "wss://ws.derivws.com/websockets/v3?app_id={}".format(app_id)
        self.tick_cache = {}  # Cache para los últimos ticks recibidos por símbolo
    
    async def connect(self):
        """Establece conexión con el WebSocket de Deriv"""
        try:
            logger.info(f"Conectando a {self.api_url}...")
            self.websocket = await websockets.connect(self.api_url)
            self.is_connected = True
            logger.info("Conexión establecida con API de Deriv")
            
            # Autorizar la conexión
            await self.authorize()
            
            return True
        except Exception as e:
            logger.error(f"Error conectando al WebSocket: {e}")
            self.is_connected = False
            return False
    
    async def authorize(self):
        """Autoriza la conexión con el token API"""
        if not self.is_connected or not self.websocket:
            await self.connect()
            
        try:
            auth_request = {
                "authorize": self.api_token,
                "req_id": 1
            }
            
            await self.websocket.send(json.dumps(auth_request))
            response = await self.websocket.recv()
            data = json.loads(response)
            
            if "error" in data:
                logger.error(f"Error de autorización: {data['error']['message']}")
                self.authorized = False
                return False
            
            self.authorized = True
            self.account_info = data.get("authorize", {})
            logger.info(f"Autorización exitosa: {self.account_info.get('email', 'Unknown')}")
            return True
            
        except Exception as e:
            logger.error(f"Error durante la autorización: {e}")
            self.authorized = False
            return False
    
    async def subscribe_ticks(self, symbol, callback=None):
        """
        Suscribe a flujo de ticks para un símbolo
        
        Args:
            symbol: Nombre del símbolo (ej: "BOOM1000")
            callback: Función opcional para procesar cada tick
        
        Returns:
            ID de suscripción o None si hubo error
        """
        if not self.is_connected or not self.authorized:
            await self.connect()
            
        req_id = len(self.active_streams) + 10
        
        try:
            subscribe_request = {
                "ticks": symbol,
                "subscribe": 1,
                "req_id": req_id
            }
            
            await self.websocket.send(json.dumps(subscribe_request))
            
            # Registrar la suscripción
            self.active_streams[req_id] = {
                "type": "ticks",
                "symbol": symbol,
                "active": True
            }
            
            # Registrar callback si se proporcionó
            if callback:
                self.callbacks[req_id] = callback
                
            logger.info(f"Suscrito a ticks de {symbol} con ID {req_id}")
            return req_id
            
        except Exception as e:
            logger.error(f"Error suscribiendo a ticks de {symbol}: {e}")
            return None
    
    async def unsubscribe(self, req_id):
        """
        Cancela una suscripción existente
        
        Args:
            req_id: ID de la suscripción a cancelar
        
        Returns:
            True si se canceló correctamente, False en caso contrario
        """
        if req_id not in self.active_streams:
            logger.warning(f"No se encontró suscripción con ID {req_id}")
            return False
        
        try:
            cancel_request = {
                "forget": req_id
            }
            
            await self.websocket.send(json.dumps(cancel_request))
            
            # Actualizar registro
            self.active_streams[req_id]["active"] = False
            
            # Eliminar callback si existe
            if req_id in self.callbacks:
                del self.callbacks[req_id]
                
            logger.info(f"Suscripción {req_id} cancelada")
            return True
            
        except Exception as e:
            logger.error(f"Error cancelando suscripción {req_id}: {e}")
            return False
    
    async def process_messages(self):
        """
        Procesa mensajes entrantes del WebSocket
        Este método debería ejecutarse en un bucle continuo
        """
        if not self.is_connected:
            await self.connect()
            
        try:
            while self.is_connected:
                response = await self.websocket.recv()
                data = json.loads(response)
                
                # Procesar mensaje según su tipo
                if "tick" in data:
                    # Procesar tick
                    tick_data = data["tick"]
                    symbol = tick_data.get("symbol")
                    price = tick_data.get("quote")
                    epoch = tick_data.get("epoch")
                    pip_size = tick_data.get("pip_size")
                    
                    # Formatear datos para usar en callback
                    processed_tick = {
                        "symbol": symbol,
                        "price": price,
                        "timestamp": epoch,
                        "datetime": datetime.fromtimestamp(epoch, tz=timezone.utc),
                        "pip_size": pip_size,
                        "id": tick_data.get("id")
                    }
                    
                    # Guardar en cache
                    self.tick_cache[symbol] = processed_tick
                    
                    # Llamar callback si existe
                    req_id = data.get("req_id")
                    if req_id in self.callbacks:
                        await self.callbacks[req_id](processed_tick)
                        
                elif "error" in data:
                    logger.error(f"Error de API: {data['error']['message']}")
                    
        except websockets.exceptions.ConnectionClosed:
            logger.warning("Conexión cerrada. Intentando reconectar...")
            self.is_connected = False
            await asyncio.sleep(5)
            await self.connect()
            
        except Exception as e:
            logger.error(f"Error procesando mensajes: {e}")
            logger.error(traceback.format_exc())
            self.is_connected = False
    
    async def close(self):
        """Cierra la conexión WebSocket"""
        if self.websocket:
            # Cancelar todas las suscripciones activas
            for req_id, stream in self.active_streams.items():
                if stream["active"]:
                    await self.unsubscribe(req_id)
            
            # Cerrar conexión
            await self.websocket.close()
            self.is_connected = False
            logger.info("Conexión cerrada")

    def get_last_price(self, symbol):
        """
        Obtiene el último precio recibido para un símbolo
        
        Args:
            symbol: Nombre del símbolo (ej: "BOOM1000")
            
        Returns:
            Último precio o None si no hay datos
        """
        if symbol in self.tick_cache:
            return self.tick_cache[symbol].get("price")
        return None

# Importamos módulos necesarios para la función de almacenamiento
import signal
# Hacer opcional el almacenamiento en DB para evitar fallos de importación en pruebas
try:
    from src.models.database_models import store_tick_data  # type: ignore
except Exception:  # pragma: no cover - opcional en modo prueba
    store_tick_data = None

async def tick_handler(tick):
    """
    Función para procesar los ticks recibidos
    
    Args:
        tick: Datos del tick recibido
    """
    # Mostrar información del tick
    symbol = tick["symbol"]
    price = tick["price"]
    # La clave estandarizada en processed_tick es 'timestamp'
    timestamp = tick.get("timestamp")
    dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
    
    # Mostrar información cada 10 ticks para no saturar la consola
    if timestamp % 10 == 0:
        logger.info(f"Tick: {symbol} - Precio: {price} - {dt.strftime('%Y-%m-%d %H:%M:%S')}")

async def store_tick_handler(tick):
    """
    Función para procesar y almacenar los ticks recibidos
    
    Args:
        tick: Datos del tick recibido
    """
    try:
        # Procesar tick
        await tick_handler(tick)
        
        # Almacenar en la base de datos si está disponible
        if callable(store_tick_data):
            store_tick_data(tick)
    except Exception as e:
        logger.error(f"Error procesando tick: {e}")

async def run_streaming_client(symbols=["BOOM1000", "CRASH500"], store_data=True):
    """
    Ejecuta el cliente de streaming con los símbolos especificados
    
    Args:
        symbols: Lista de símbolos para suscribirse
        store_data: Si es True, almacena los datos en la base de datos
    """
    # Crear cliente
    client = DerivWebSocketClient()
    
    # Configurar manejadores de señales para cierre ordenado
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, lambda: asyncio.create_task(client.close()))
    
    try:
        # Conectar al WebSocket
        connected = await client.connect()
        if not connected:
            logger.error("No se pudo conectar. Saliendo.")
            return
        
        # Elegir el manejador apropiado
        handler = store_tick_handler if store_data else tick_handler
        
        # Suscribirse a los símbolos
        for symbol in symbols:
            await client.subscribe_ticks(symbol, handler)
        
        # Iniciar procesamiento de mensajes
        logger.info(f"Iniciando procesamiento de ticks para: {', '.join(symbols)}")
        logger.info("Presiona Ctrl+C para detener")
        
        # Procesar mensajes indefinidamente
        await client.process_messages()
        
    except Exception as e:
        logger.error(f"Error en el cliente de streaming: {e}")
        logger.error(traceback.format_exc())
    finally:
        # Asegurar que el cliente se cierre correctamente
        if client:
            await client.close()

def main():
    """
    Función principal para iniciar el streaming de datos
    Procesa los argumentos de línea de comandos y configura el cliente
    """
    # Configurar argumentos de línea de comandos
    parser = argparse.ArgumentParser(description="Inicia el streaming de datos desde Deriv API")
    parser.add_argument("--symbols", nargs="+", default=["BOOM1000", "CRASH500"], 
                        help="Símbolos para streaming (default: BOOM1000 CRASH500)")
    parser.add_argument("--debug", action="store_true", 
                        help="Activa el modo de depuración")
    parser.add_argument("--no-store", action="store_true", 
                        help="No almacenar datos en la base de datos (solo para pruebas)")
    
    args = parser.parse_args()
    
    # Configurar nivel de logging según modo debug
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.setLevel(logging.DEBUG)
    
    try:
        # Mostrar información de inicio
        logger.info("=== DERIV STREAMING DATA ===")
        logger.info(f"Iniciando streaming para: {', '.join(args.symbols)}")
        
        # Configurar opciones de ejecución
        store_data = not args.no_store
        
        # Ejecutar loop asíncrono
        asyncio.run(run_streaming_client(symbols=args.symbols, store_data=store_data))
        
    except KeyboardInterrupt:
        logger.info("Detenido por usuario")
    except Exception as e:
        logger.error(f"Error en script principal: {e}")
        traceback.print_exc()
    finally:
        logger.info("Script finalizado")

if __name__ == "__main__":
    # Importar argparse solo si se ejecuta como script
    import argparse
    main()