#!/usr/bin/env python3
"""
Script para iniciar y gestionar el streaming en tiempo real de datos de Deriv
Conecta con la API de Deriv mediante WebSocket y guarda los datos en la base de datos
"""

import sys
import os
import asyncio
import logging
import signal
import time
from datetime import datetime, timezone
import argparse
from pathlib import Path

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Agregar directorio raíz al path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

try:
    from config import (
        API_TOKEN, API_KEY, ACCOUNT_ID,
        DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, DB_CHARSET,
        BOOM_INDEX, CRASH_INDEX
    )
    from src.data.deriv_websocket import DerivWebSocketClient
    from src.trading_system_manager import TradingSystemManager
except ImportError as e:
    logger.error(f"Error importando módulos: {e}")
    sys.exit(1)

# Variables globales para gestionar el estado
is_running = True
client = None
trading_manager = None

async def tick_handler(tick):
    """
    Procesa cada tick recibido y lo guarda en la base de datos
    
    Args:
        tick: Datos del tick recibido desde la API
    """
    global trading_manager
    
    try:
        if not trading_manager:
            return
        
        symbol_name = tick['symbol']
        price = tick['price']
        timestamp = datetime.fromtimestamp(tick['timestamp'], tz=timezone.utc)
        
        # Mapeo manual de nombres de símbolos a IDs conocidos en la base de datos
        # Esto evita consultas innecesarias y problemas de referencia
        symbol_mapping = {
            "BOOM1000": 1,  # ID conocido de la base de datos
            "CRASH500": 2,  # ID conocido de la base de datos
        }
        
        # Asignar directamente el ID del símbolo basado en el mapeo
        symbol_id = symbol_mapping.get(symbol_name)
        
        if not symbol_id:
            # Si no está en el mapeo, intentar buscar en la base de datos
            try:
                symbol_query = """
                SELECT id FROM symbols WHERE symbol_name = %s OR deriv_symbol = %s
                """
                with trading_manager.db.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute(symbol_query, (symbol_name, symbol_name))
                    result = cursor.fetchone()
                    
                    if result:
                        symbol_id = result[0]
                    else:
                        logger.error(f"Símbolo {symbol_name} no encontrado en la base de datos")
                        return
            except Exception as e:
                logger.error(f"Error buscando símbolo en base de datos: {e}")
                return
                try:
                    # Determinar valores según el símbolo
                    if symbol_name_db == "BOOM1000":
                        tick_threshold = 1000
                        spike_pattern = "BOOM_SPIKE"
                        strategy_type = "FVG_ALCISTA"
                    elif symbol_name_db == "CRASH500":
                        tick_threshold = 500
                        spike_pattern = "CRASH_DROP"
                        strategy_type = "IMBALANCE_BAJISTA"
                    else:
                        tick_threshold = 0
                        spike_pattern = "UNDEFINED"
                        strategy_type = "FVG_ALCISTA"  # Valor por defecto
                    
                    insert_query = """
                    INSERT INTO symbols (symbol_name, display_name, deriv_symbol, 
                                        tick_size, tick_threshold, spike_pattern, strategy_type)
                    VALUES (%s, %s, %s, 0.01, %s, %s, %s)
                    """
                    cursor.execute(insert_query, (
                        symbol_name_db, 
                        f"{symbol_name_db} Index", 
                        symbol_name_db,
                        tick_threshold,
                        spike_pattern,
                        strategy_type
                    ))
                    symbol_id = cursor.lastrowid
                    logger.info(f"Símbolo {symbol_name_db} insertado con ID {symbol_id}")
                except Exception as e:
                    logger.error(f"No se pudo insertar el símbolo: {e}")
                    return
        
        if symbol_id:
            # Calcular el precio high y low como el mismo que el precio actual (es un tick)
            high = price
            low = price
            
            # Guardar en la base de datos
            query = """
            INSERT INTO price_data (
                symbol_id, timestamp, open_price, high_price, low_price, close_price,
                deriv_quote_id
            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE 
                close_price = VALUES(close_price),
                high_price = GREATEST(high_price, VALUES(high_price)),
                low_price = LEAST(low_price, VALUES(low_price))
            """
            
            params = (
                symbol_id,
                timestamp,
                price,  # open
                high,   # high
                low,    # low
                price,  # close
                tick['id']  # quote_id
            )
            
            # Ejecutar la inserción
            with trading_manager.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                
            # Registrar en tabla de streaming
            deriv_query = """
            INSERT INTO deriv_api_data (
                symbol_id, timestamp, quote_id, price, epoch, is_streaming, latency_ms
            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            
            # Calcular latencia (diferencia entre tiempo actual y el timestamp del tick)
            now = datetime.now(timezone.utc)
            latency_ms = int((now - timestamp).total_seconds() * 1000)
            
            deriv_params = (
                symbol_id,
                timestamp,
                tick['id'],  # quote_id
                price,
                tick['timestamp'],
                True,  # is_streaming
                latency_ms
            )
            
            with trading_manager.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(deriv_query, deriv_params)
            
            # Actualizar contadores de ticks según el símbolo
            if symbol_name == BOOM_INDEX:
                trading_manager.tick_counter.process_boom_tick(price)
            elif symbol_name == CRASH_INDEX:
                trading_manager.tick_counter.process_crash_tick(price)
            
            # Log cada 10 ticks para no saturar
            if int(tick['timestamp']) % 10 == 0:
                logger.info(f"{symbol_name}: {price:.5f} - Latencia: {latency_ms}ms")
                
        else:
            logger.warning(f"No se encontró ID para símbolo {symbol_name}")
            
    except Exception as e:
        logger.error(f"Error procesando tick: {e}")

async def run_streaming(symbols=None):
    """
    Inicia el streaming de datos en tiempo real
    
    Args:
        symbols: Lista de símbolos a seguir (por defecto BOOM1000 y CRASH500)
    """
    global client, trading_manager, is_running
    
    if not symbols:
        symbols = [BOOM_INDEX, CRASH_INDEX]
    
    try:
        # Inicializar el trading manager
        trading_manager = TradingSystemManager()
        
        # Inicializar cliente WebSocket
        client = DerivWebSocketClient(api_token=API_TOKEN)
        
        # Conectar
        connected = await client.connect()
        if not connected:
            logger.error("No se pudo conectar al WebSocket de Deriv")
            return
        
        # Suscribir a cada símbolo
        for symbol in symbols:
            await client.subscribe_ticks(symbol, tick_handler)
            logger.info(f"Suscrito a {symbol}")
        
        # Iniciar procesamiento de mensajes
        await client.process_messages()
        
    except asyncio.CancelledError:
        logger.info("Streaming cancelado")
    except Exception as e:
        logger.error(f"Error en streaming: {e}")
    finally:
        # Cerrar conexiones
        if client:
            await client.close()
        
        logger.info("Streaming finalizado")

def signal_handler(sig, frame):
    """Maneja señal de interrupción para salida limpia"""
    global is_running
    logger.info("Recibida señal de interrupción. Finalizando...")
    is_running = False
    
    # Cancelar todas las tareas pendientes
    for task in asyncio.all_tasks():
        task.cancel()

async def main_loop():
    """Loop principal del script"""
    global is_running
    
    # Registrar signal handler
    signal.signal(signal.SIGINT, signal_handler)
    
    try:
        await run_streaming()
    except Exception as e:
        logger.error(f"Error en main_loop: {e}")
    finally:
        is_running = False

def main():
    """Función principal del script"""
    parser = argparse.ArgumentParser(description="Streaming de datos en tiempo real de Deriv")
    parser.add_argument("--symbols", nargs="+", default=[BOOM_INDEX, CRASH_INDEX],
                        help=f"Símbolos para streaming (default: {BOOM_INDEX} {CRASH_INDEX})")
    
    args = parser.parse_args()
    
    try:
        # Mostrar información de inicio
        logger.info("=== DERIV STREAMING DATA ===")
        logger.info(f"Iniciando streaming para: {', '.join(args.symbols)}")
        
        # Ejecutar loop asíncrono
        asyncio.run(main_loop())
        
    except KeyboardInterrupt:
        logger.info("Detenido por usuario")
    except Exception as e:
        logger.error(f"Error en script principal: {e}")
    finally:
        logger.info("Script finalizado")

if __name__ == "__main__":
    main()