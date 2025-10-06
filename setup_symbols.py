#!/usr/bin/env python3
"""
Script para verificar y actualizar los símbolos en la base de datos
Asegura que BOOM1000 y CRASH500 estén correctamente configurados
"""

import sys
import os
from pathlib import Path
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Agregar directorio raíz al path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

try:
    from config import (
        DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, DB_CHARSET,
        BOOM_INDEX, CRASH_INDEX
    )
    from src.data.mysql_connector import MySQLConnector
except ImportError as e:
    logger.error(f"Error importando módulos: {e}")
    sys.exit(1)

def setup_symbols():
    """Configura los símbolos BOOM1000 y CRASH500 en la base de datos"""
    
    try:
        # Crear conexión a la base de datos
        db = MySQLConnector(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            charset=DB_CHARSET
        )
        
        print("\n===== VERIFICANDO SÍMBOLOS EN LA BASE DE DATOS =====")
        
        # Verificar símbolos existentes
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, symbol_name, deriv_symbol FROM symbols")
            existing_symbols = cursor.fetchall()
        
        if existing_symbols:
            print("\nSímbolos existentes:")
            for symbol in existing_symbols:
                print(f"  ID: {symbol[0]}, Nombre: {symbol[1]}, Deriv: {symbol[2]}")
        else:
            print("\nNo se encontraron símbolos en la base de datos.")
        
        # Verificar si BOOM1000 existe
        boom_exists = False
        crash_exists = False
        
        for symbol in existing_symbols:
            if symbol[1] == BOOM_INDEX or symbol[2] == BOOM_INDEX:
                boom_exists = True
            if symbol[1] == CRASH_INDEX or symbol[2] == CRASH_INDEX:
                crash_exists = True
        
        # Insertar BOOM1000 si no existe
        if not boom_exists:
            print(f"\nInsertando símbolo {BOOM_INDEX}...")
            try:
                with db.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("""
                    INSERT INTO symbols 
                    (symbol_name, display_name, deriv_symbol, tick_size, tick_threshold, strategy_type)
                    VALUES (%s, %s, %s, 0.01, 1000, 'RSI_STRATEGY')
                    """, (BOOM_INDEX, f"Boom 1000 Index", BOOM_INDEX))
                print(f"✅ Símbolo {BOOM_INDEX} insertado correctamente")
            except Exception as e:
                print(f"❌ Error insertando {BOOM_INDEX}: {e}")
        else:
            print(f"✅ Símbolo {BOOM_INDEX} ya existe en la base de datos")
        
        # Insertar CRASH500 si no existe
        if not crash_exists:
            print(f"\nInsertando símbolo {CRASH_INDEX}...")
            try:
                with db.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("""
                    INSERT INTO symbols 
                    (symbol_name, display_name, deriv_symbol, tick_size, tick_threshold, strategy_type)
                    VALUES (%s, %s, %s, 0.01, 500, 'RSI_STRATEGY')
                    """, (CRASH_INDEX, f"Crash 500 Index", CRASH_INDEX))
                print(f"✅ Símbolo {CRASH_INDEX} insertado correctamente")
            except Exception as e:
                print(f"❌ Error insertando {CRASH_INDEX}: {e}")
        else:
            print(f"✅ Símbolo {CRASH_INDEX} ya existe en la base de datos")
        
        # Verificar los símbolos actualizados
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, symbol_name, deriv_symbol FROM symbols")
            updated_symbols = cursor.fetchall()
        
        print("\nSímbolos actualizados:")
        for symbol in updated_symbols:
            print(f"  ID: {symbol[0]}, Nombre: {symbol[1]}, Deriv: {symbol[2]}")
        
        print("\n===== VERIFICACIÓN COMPLETADA =====")
        return True
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return False

if __name__ == "__main__":
    setup_symbols()