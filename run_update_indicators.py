#!/usr/bin/env python3
"""
Script para actualizar todos los indicadores técnicos en la base de datos
Este script coordina la actualización de RSI, ATR, CMF y otros indicadores
"""

import sys
import os
from pathlib import Path
import argparse
import logging
from datetime import datetime, timedelta

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='logs/indicators_update.log',
    filemode='a'
)
logger = logging.getLogger(__name__)

# Agregar directorio raíz al path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

try:
    from src.trading_system_manager import TradingSystemManager
except ImportError as e:
    logger.error(f"Error importando módulos: {e}")
    sys.exit(1)

def update_indicators(days=7, symbols=None, include_volume=True, include_rsi=True, 
                     include_atr=True, include_cmf=True):
    """
    Actualiza todos los indicadores técnicos para los símbolos especificados
    
    Args:
        days (int): Número de días hacia atrás para actualizar
        symbols (list): Lista de IDs de símbolos para actualizar (None = todos)
        include_volume (bool): Incluir indicadores de volumen
        include_rsi (bool): Incluir RSI
        include_atr (bool): Incluir ATR
        include_cmf (bool): Incluir Chaikin Money Flow
    
    Returns:
        dict: Resumen de actualizaciones por indicador
    """
    try:
        # Inicializar gestor de trading
        trading_manager = TradingSystemManager()
        
        # Obtener símbolos si no se especificaron
        if not symbols:
            all_symbols = trading_manager.get_all_symbols()
            symbols = [s.id for s in all_symbols if s.is_active]
        
        # Fecha inicial
        start_date = datetime.now() - timedelta(days=days)
        
        # Contadores para estadísticas
        stats = {
            'rsi': 0,
            'atr': 0,
            'cmf': 0,
            'volume': 0,
            'symbols_processed': 0,
            'errors': 0
        }
        
        # Procesar cada símbolo
        for symbol_id in symbols:
            try:
                logger.info(f"Procesando símbolo ID: {symbol_id}")
                
                # Actualizar RSI
                if include_rsi:
                    trading_manager.update_rsi(symbol_id, start_date=start_date)
                    stats['rsi'] += 1
                
                # Actualizar ATR
                if include_atr:
                    trading_manager.update_atr(symbol_id, start_date=start_date)
                    stats['atr'] += 1
                
                # Actualizar CMF
                if include_cmf:
                    trading_manager.update_chaikin_money_flow(symbol_id, start_date=start_date)
                    stats['cmf'] += 1
                
                # Actualizar análisis de volumen
                if include_volume:
                    trading_manager.update_volume_analysis(symbol_id, start_date=start_date)
                    stats['volume'] += 1
                
                stats['symbols_processed'] += 1
                
            except Exception as e:
                logger.error(f"Error actualizando indicadores para símbolo {symbol_id}: {e}")
                stats['errors'] += 1
        
        return stats
        
    except Exception as e:
        logger.error(f"Error general actualizando indicadores: {e}")
        return {'errors': 1, 'error_msg': str(e)}

def main():
    """Función principal"""
    # Crear directorio de logs si no existe
    logs_dir = Path(__file__).parent / "logs"
    logs_dir.mkdir(exist_ok=True)
    
    # Configurar argumentos de línea de comandos
    parser = argparse.ArgumentParser(description="Actualiza los indicadores técnicos en la base de datos")
    parser.add_argument("--days", type=int, default=7, help="Número de días hacia atrás para actualizar")
    parser.add_argument("--symbols", type=int, nargs="+", help="IDs de símbolos específicos (opcional)")
    parser.add_argument("--no-volume", action="store_true", help="Omitir indicadores de volumen")
    parser.add_argument("--no-rsi", action="store_true", help="Omitir RSI")
    parser.add_argument("--no-atr", action="store_true", help="Omitir ATR")
    parser.add_argument("--no-cmf", action="store_true", help="Omitir Chaikin Money Flow")
    
    args = parser.parse_args()
    
    print("Iniciando actualización de indicadores técnicos...")
    
    # Actualizar indicadores con las opciones especificadas
    stats = update_indicators(
        days=args.days,
        symbols=args.symbols,
        include_volume=not args.no_volume,
        include_rsi=not args.no_rsi,
        include_atr=not args.no_atr,
        include_cmf=not args.no_cmf
    )
    
    # Mostrar resumen
    print("\nResumen de actualización:")
    print(f"Símbolos procesados: {stats['symbols_processed']}")
    
    if not args.no_rsi:
        print(f"RSI actualizado para {stats['rsi']} símbolos")
    
    if not args.no_atr:
        print(f"ATR actualizado para {stats['atr']} símbolos")
    
    if not args.no_cmf:
        print(f"CMF actualizado para {stats['cmf']} símbolos")
    
    if not args.no_volume:
        print(f"Análisis de volumen actualizado para {stats['volume']} símbolos")
    
    if stats['errors'] > 0:
        print(f"Errores encontrados: {stats['errors']}")
    
    print("Actualización completa.")
    
    return 0 if stats['errors'] == 0 else 1

if __name__ == "__main__":
    sys.exit(main())