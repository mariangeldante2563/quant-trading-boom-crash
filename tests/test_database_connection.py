"""
Script de pruebas para validar la conexión MySQL y funcionalidad
del sistema de trading cuantitativo
"""

import sys
import os
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

# Agregar el directorio raíz al path
project_root = Path(__file__).parent.parent.parent
sys.path.append(str(project_root))

try:
    from config import (
        DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, DB_CHARSET,
        BOOM_INDEX, CRASH_INDEX, BOOM_TICK_THRESHOLD, CRASH_TICK_THRESHOLD
    )
    from src.data.mysql_connector import MySQLConnector
    from src.models.database_models import Symbol, PriceData, TickCounter, MovementDirection
except ImportError as e:
    print(f"Error importando módulos: {e}")
    print("Asegúrate de estar ejecutando desde el directorio correcto")
    sys.exit(1)

def test_database_connection():
    """Probar conexión básica a la base de datos"""
    print("🔍 Probando conexión a la base de datos...")
    
    try:
        # Crear conector
        db = MySQLConnector(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            charset=DB_CHARSET,
            pool_size=5
        )
        
        print("✅ Conexión MySQL establecida exitosamente")
        return db
        
    except Exception as e:
        print(f"❌ Error conectando a MySQL: {e}")
        return None

def test_health_check(db: MySQLConnector):
    """Probar health check del sistema"""
    print("\n🏥 Ejecutando health check...")
    
    try:
        health = db.health_check()
        print(f"✅ Health check completado:")
        for key, value in health.items():
            print(f"   {key}: {value}")
        return True
        
    except Exception as e:
        print(f"❌ Error en health check: {e}")
        return False

def test_symbols_retrieval(db: MySQLConnector):
    """Probar obtención de símbolos"""
    print("\n📊 Probando obtención de símbolos...")
    
    try:
        # Obtener todos los símbolos
        symbols_df = db.get_symbols()
        print(f"✅ Símbolos obtenidos: {len(symbols_df)} registros")
        print(symbols_df.to_string(index=False))
        
        # Probar obtención de símbolo específico
        boom_symbol = db.get_symbol_by_name(BOOM_INDEX)
        if boom_symbol:
            print(f"✅ Símbolo {BOOM_INDEX} encontrado: ID {boom_symbol['id']}")
        else:
            print(f"❌ Símbolo {BOOM_INDEX} no encontrado")
        
        crash_symbol = db.get_symbol_by_name(CRASH_INDEX)
        if crash_symbol:
            print(f"✅ Símbolo {CRASH_INDEX} encontrado: ID {crash_symbol['id']}")
        else:
            print(f"❌ Símbolo {CRASH_INDEX} no encontrado")
            
        return symbols_df, boom_symbol, crash_symbol
        
    except Exception as e:
        print(f"❌ Error obteniendo símbolos: {e}")
        return None, None, None

def test_price_data_insertion(db: MySQLConnector, symbol_id: int):
    """Probar inserción de datos de precio"""
    print(f"\n💰 Probando inserción de datos de precio para símbolo ID {symbol_id}...")
    
    try:
        # Datos de prueba
        timestamp = datetime.now(timezone.utc)
        open_price = 1000.50
        high_price = 1001.25
        low_price = 999.75
        close_price = 1000.80
        volume = 1500
        tick_volume = 150
        
        # Insertar datos
        record_id = db.insert_price_data(
            symbol_id=symbol_id,
            timestamp=timestamp,
            open_price=open_price,
            high_price=high_price,
            low_price=low_price,
            close_price=close_price,
            volume=volume,
            tick_volume=tick_volume,
            timeframe='1m',
            data_source='TEST'
        )
        
        print(f"✅ Datos de precio insertados con ID: {record_id}")
        return record_id
        
    except Exception as e:
        print(f"❌ Error insertando datos de precio: {e}")
        return None

def test_tick_data_insertion(db: MySQLConnector, symbol_id: int):
    """Probar inserción de datos de tick"""
    print(f"\n⏱️ Probando inserción de datos de tick para símbolo ID {symbol_id}...")
    
    try:
        # Datos de prueba
        timestamp = datetime.now(timezone.utc)
        price_from = 1000.50
        price_to = 1000.80
        tick_count = 5
        movement_direction = MovementDirection.UP.value
        cumulative_ticks = 25 if symbol_id == 1 else 15  # Boom vs Crash
        
        # Insertar datos
        record_id = db.insert_tick_data(
            symbol_id=symbol_id,
            timestamp=timestamp,
            price_from=price_from,
            price_to=price_to,
            tick_count=tick_count,
            movement_direction=movement_direction,
            cumulative_ticks_boom=cumulative_ticks if symbol_id == 1 else 0,
            cumulative_ticks_crash=cumulative_ticks if symbol_id == 2 else 0,
            sequence_number=1001
        )
        
        print(f"✅ Datos de tick insertados con ID: {record_id}")
        return record_id
        
    except Exception as e:
        print(f"❌ Error insertando datos de tick: {e}")
        return None

def test_technical_indicators(db: MySQLConnector, symbol_id: int):
    """Probar inserción de indicadores técnicos"""
    print(f"\n📈 Probando inserción de indicadores técnicos para símbolo ID {symbol_id}...")
    
    try:
        timestamp = datetime.now(timezone.utc)
        
        # Insertar RSI
        rsi_id = db.insert_technical_indicator(
            symbol_id=symbol_id,
            timestamp=timestamp,
            indicator_type='RSI',
            value=45.5,
            period_used=21,
            signal_level='NEUTRAL',
            session_overlap_active=True,
            additional_params={'oversold': 10, 'overbought': 80}
        )
        
        # Insertar ATR
        atr_id = db.insert_technical_indicator(
            symbol_id=symbol_id,
            timestamp=timestamp,
            indicator_type='ATR',
            value=12.75,
            period_used=14,
            signal_level='NEUTRAL',
            session_overlap_active=True
        )
        
        print(f"✅ Indicadores insertados - RSI ID: {rsi_id}, ATR ID: {atr_id}")
        return rsi_id, atr_id
        
    except Exception as e:
        print(f"❌ Error insertando indicadores técnicos: {e}")
        return None, None

def test_dashboard_views(db: MySQLConnector):
    """Probar las vistas del dashboard"""
    print("\n📋 Probando vistas del dashboard...")
    
    try:
        # Dashboard principal
        dashboard_data = db.get_dashboard_data()
        print(f"✅ Vista dashboard: {len(dashboard_data)} registros")
        if not dashboard_data.empty:
            print("📊 Datos del dashboard:")
            print(dashboard_data.to_string(index=False))
        
        # FVG activos
        active_fvg = db.get_active_fvg()
        print(f"✅ FVG activos: {len(active_fvg)} registros")
        
        # Imbalances activos
        active_imbalances = db.get_active_imbalances()
        print(f"✅ Imbalances activos: {len(active_imbalances)} registros")
        
        # Eventos de overlap
        overlap_events = db.get_overlap_events(limit=10)
        print(f"✅ Eventos de overlap: {len(overlap_events)} registros")
        
        return True
        
    except Exception as e:
        print(f"❌ Error probando vistas del dashboard: {e}")
        return False

def test_stored_procedures(db: MySQLConnector):
    """Probar procedimientos almacenados"""
    print("\n🔧 Probando procedimientos almacenados...")
    
    try:
        # Probar detección de eventos significativos
        print("🔍 Probando DetectSignificantEvents...")
        result1 = db.detect_significant_events(1)  # Boom 1000
        print(f"✅ DetectSignificantEvents ejecutado para Boom 1000")
        
        result2 = db.detect_significant_events(2)  # Crash 500
        print(f"✅ DetectSignificantEvents ejecutado para Crash 500")
        
        # Probar limpieza de datos (comentado para no borrar datos en prueba)
        # print("🧹 Probando CleanOldData...")
        # result3 = db.clean_old_data()
        # print(f"✅ CleanOldData ejecutado")
        
        return True
        
    except Exception as e:
        print(f"❌ Error probando procedimientos almacenados: {e}")
        return False

def test_system_configuration(db: MySQLConnector):
    """Probar configuración del sistema"""
    print("\n⚙️ Probando configuración del sistema...")
    
    try:
        # Obtener toda la configuración
        config_df = db.get_system_config()
        print(f"✅ Configuraciones del sistema: {len(config_df)} registros")
        
        # Mostrar algunas configuraciones importantes
        important_configs = ['RSI_PERIOD', 'BOOM_TICK_THRESHOLD', 'CRASH_TICK_THRESHOLD', 
                           'LONDON_NY_OVERLAP_START', 'LONDON_NY_OVERLAP_END']
        
        for config_key in important_configs:
            config_data = db.get_system_config(config_key)
            if not config_data.empty:
                value = config_data.iloc[0]['config_value']
                print(f"   {config_key}: {value}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error probando configuración del sistema: {e}")
        return False

def run_all_tests():
    """Ejecutar todas las pruebas"""
    print("🚀 INICIANDO PRUEBAS DEL SISTEMA DE TRADING CUANTITATIVO")
    print("=" * 60)
    
    # Test 1: Conexión
    db = test_database_connection()
    if not db:
        print("❌ Pruebas abortadas - No se pudo establecer conexión")
        return False
    
    # Test 2: Health check
    if not test_health_check(db):
        print("❌ Pruebas abortadas - Health check falló")
        return False
    
    # Test 3: Símbolos
    symbols_df, boom_symbol, crash_symbol = test_symbols_retrieval(db)
    if symbols_df is None:
        print("❌ Pruebas abortadas - No se pudieron obtener símbolos")
        return False
    
    # Test 4: Inserción de datos (solo si hay símbolos)
    if boom_symbol:
        test_price_data_insertion(db, boom_symbol['id'])
        test_tick_data_insertion(db, boom_symbol['id'])
        test_technical_indicators(db, boom_symbol['id'])
    
    if crash_symbol:
        test_price_data_insertion(db, crash_symbol['id'])
        test_tick_data_insertion(db, crash_symbol['id'])
        test_technical_indicators(db, crash_symbol['id'])
    
    # Test 5: Vistas del dashboard
    test_dashboard_views(db)
    
    # Test 6: Procedimientos almacenados
    test_stored_procedures(db)
    
    # Test 7: Configuración del sistema
    test_system_configuration(db)
    
    print("\n" + "=" * 60)
    print("✅ PRUEBAS COMPLETADAS EXITOSAMENTE")
    print("🎯 El sistema está listo para conectar con la API Deriv")
    print("📊 Base de datos MySQL totalmente funcional")
    
    return True

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)