#!/usr/bin/env python3
"""
Script para actualización manual o automática de indicadores técnicos
Modo de uso:
  - python update_indicators.py --indicator rsi --auto-update  # Actualiza RSI cada minuto
  - python update_indicators.py --indicator rsi               # Actualización única
  - python update_indicators.py --all                        # Actualiza todos los indicadores
"""

import sys
import time
import logging
import argparse
import pandas as pd
import numpy as np
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Dict, Any, Optional

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Agregar el directorio raíz al path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

try:
    from config import (
        DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, DB_CHARSET,
        RSI_PERIOD, RSI_OVERBOUGHT, RSI_OVERSOLD, ATR_PERIOD, CHAIKIN_PERIOD
    )
    from src.trading_system_manager import TradingSystemManager
    from src.indicators.rsi import calculate_rsi_numpy
    from src.indicators.atr import calculate_atr
    from src.indicators.chaikin_money_flow import calculate_cmf
except ImportError as e:
    logger.error(f"Error importando módulos: {e}")
    sys.exit(1)

def update_rsi() -> bool:
    """
    Actualiza los valores de RSI para todos los símbolos
    
    Returns:
        bool: True si la actualización fue exitosa, False en caso de error
    """
    try:
        manager = TradingSystemManager()
        
        # Obtener símbolos
        symbols = manager.symbols_cache
        
        # Mostrar estado actual
        current_data = manager.get_dashboard_data()
        logger.info("--- Estado actual de RSI ---")
        for data in current_data:
            logger.info(f"{data.symbol_name}: RSI = {data.rsi_value}")
        
        # Actualizar cada símbolo
        for symbol_name, symbol in symbols.items():
            symbol_id = symbol.id
            
            # Obtener últimos precios para calcular RSI
            query = f"""
            SELECT timestamp, close_price 
            FROM price_data 
            WHERE symbol_id = {symbol_id}
            ORDER BY timestamp DESC 
            LIMIT 50
            """
            price_data = manager.db.execute_query_df(query)
            
            if not price_data.empty:
                # Ordenar cronológicamente e invertir para el cálculo
                price_data = price_data.sort_values('timestamp')
                prices = price_data['close_price'].values
                
                # Calcular RSI
                rsi_value = calculate_rsi_numpy(prices, period=RSI_PERIOD)[-1]
                
                if rsi_value is not None and not pd.isna(rsi_value):
                    logger.info(f"{symbol_name}: RSI = {rsi_value:.2f}")
                    
                    # Determinar nivel de señal
                    if rsi_value <= RSI_OVERSOLD:
                        signal_level = 'OVERSOLD'
                    elif rsi_value >= RSI_OVERBOUGHT:
                        signal_level = 'OVERBOUGHT'
                    else:
                        signal_level = 'NEUTRAL'
                    
                    # Guardar en la base de datos
                    indicator_id = manager.db.insert_technical_indicator(
                        symbol_id=symbol_id,
                        timestamp=datetime.now(timezone.utc),
                        indicator_type="RSI",
                        value=float(rsi_value),
                        period_used=RSI_PERIOD,
                        signal_level=signal_level,
                        rsi_oversold_level=RSI_OVERSOLD,
                        rsi_overbought_level=RSI_OVERBOUGHT
                    )
                    logger.info(f"RSI guardado para {symbol_name} con ID: {indicator_id}")
                else:
                    logger.warning(f"No se pudo calcular RSI para {symbol_name}")
            else:
                logger.warning(f"No hay suficientes datos de precio para calcular RSI de {symbol_name}")
        
        # Verificar datos actualizados
        logger.info("--- Verificando datos actualizados ---")
        query = """
        SELECT s.symbol_name, ti.value, ti.signal_level, ti.timestamp
        FROM technical_indicators ti
        JOIN symbols s ON ti.symbol_id = s.id
        WHERE ti.indicator_type = 'RSI'
        ORDER BY ti.timestamp DESC
        LIMIT 10
        """
        results = manager.db.execute_query_df(query)
        for _, row in results.iterrows():
            logger.info(f"{row['symbol_name']}: RSI = {row['value']:.2f} ({row['signal_level']}) {row['timestamp']}")
        
        logger.info("Actualización de RSI completada")
        return True
        
    except Exception as e:
        logger.error(f"Error actualizando valores de RSI: {e}")
        return False

def update_atr() -> bool:
    """Actualiza los valores de ATR para todos los símbolos"""
    # Implementación similar a update_rsi
    logger.info("Actualizando ATR - No implementado completamente")
    return True

def update_cmf() -> bool:
    """Actualiza los valores de Chaikin Money Flow para todos los símbolos"""
    # Implementación similar a update_rsi
    logger.info("Actualizando CMF - No implementado completamente")
    return True

def update_all_indicators() -> bool:
    """Actualiza todos los indicadores técnicos"""
    rsi_ok = update_rsi()
    atr_ok = update_atr()
    cmf_ok = update_cmf()
    
    return rsi_ok and atr_ok and cmf_ok

def auto_update_indicators(indicators: List[str], interval_seconds: int = 60) -> None:
    """
    Actualiza indicadores periódicamente
    
    Args:
        indicators: Lista de indicadores a actualizar ('rsi', 'atr', 'cmf', 'all')
        interval_seconds: Intervalo entre actualizaciones en segundos
    """
    logger.info(f"Iniciando actualización automática cada {interval_seconds} segundos")
    
    try:
        while True:
            start_time = time.time()
            
            if 'all' in indicators:
                success = update_all_indicators()
            else:
                success = True
                if 'rsi' in indicators:
                    success &= update_rsi()
                if 'atr' in indicators:
                    success &= update_atr()
                if 'cmf' in indicators:
                    success &= update_cmf()
            
            # Calcular tiempo de espera para mantener el intervalo constante
            elapsed = time.time() - start_time
            wait_time = max(interval_seconds - elapsed, 0.1)
            logger.info(f"Esperando {wait_time:.1f} segundos para la próxima actualización...")
            time.sleep(wait_time)
            
    except KeyboardInterrupt:
        logger.info("Actualización automática detenida por el usuario")

def main():
    """Función principal del script"""
    # Configurar argumentos de línea de comandos
    parser = argparse.ArgumentParser(description='Actualiza indicadores técnicos para trading')
    parser.add_argument('--indicator', choices=['rsi', 'atr', 'cmf'], 
                        help='Indicador a actualizar (rsi, atr, cmf)')
    parser.add_argument('--all', action='store_true', 
                        help='Actualizar todos los indicadores')
    parser.add_argument('--auto-update', action='store_true', 
                        help='Actualización automática periódica')
    parser.add_argument('--interval', type=int, default=60, 
                        help='Intervalo de actualización en segundos (default: 60)')
    
    args = parser.parse_args()
    
    # Ejecutar según argumentos
    if args.auto_update:
        indicators = []
        if args.all:
            indicators = ['all']
        elif args.indicator:
            indicators = [args.indicator]
        else:
            indicators = ['rsi']  # Default
        
        auto_update_indicators(indicators, args.interval)
    else:
        if args.all:
            update_all_indicators()
        elif args.indicator == 'rsi':
            update_rsi()
        elif args.indicator == 'atr':
            update_atr()
        elif args.indicator == 'cmf':
            update_cmf()
        else:
            # Default a RSI si no se especifica
            update_rsi()

if __name__ == "__main__":
    main()