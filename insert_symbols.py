#!/usr/bin/env python3
"""
Script para insertar los símbolos BOOM1000 y CRASH500 en la base de datos
"""

import sys
import os
from pathlib import Path

# Agregar directorio raíz al path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

try:
    from src.data.mysql_connector import MySQLConnector
    from config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, DB_CHARSET
except ImportError as e:
    print(f"Error importando módulos: {e}")
    sys.exit(1)

def insert_symbols():
    """Inserta los símbolos BOOM1000 y CRASH500 en la base de datos"""
    
    try:
        # Conectar a la base de datos
        db = MySQLConnector(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            charset=DB_CHARSET
        )
        
        # Insertar BOOM1000
        with db.get_connection() as conn:
            cursor = conn.cursor()
            
            # Eliminar registros existentes si es necesario
            cursor.execute("DELETE FROM symbols WHERE symbol_name IN ('BOOM1000', 'CRASH500')")
            
            # Insertar BOOM1000
            boom_query = """
            INSERT INTO symbols (
                symbol_name, 
                display_name, 
                deriv_symbol, 
                tick_size, 
                tick_threshold, 
                spike_pattern, 
                strategy_type
            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            
            boom_params = (
                "BOOM1000", 
                "Boom 1000 Index", 
                "BOOM1000", 
                0.01, 
                1000, 
                "BOOM_SPIKE", 
                "FVG_ALCISTA"
            )
            
            cursor.execute(boom_query, boom_params)
            boom_id = cursor.lastrowid
            
            # Insertar CRASH500
            crash_query = """
            INSERT INTO symbols (
                symbol_name, 
                display_name, 
                deriv_symbol, 
                tick_size, 
                tick_threshold, 
                spike_pattern, 
                strategy_type
            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            
            crash_params = (
                "CRASH500", 
                "Crash 500 Index", 
                "CRASH500", 
                0.01, 
                500, 
                "CRASH_DROP", 
                "IMBALANCE_BAJISTA"
            )
            
            cursor.execute(crash_query, crash_params)
            crash_id = cursor.lastrowid
            
            print(f"BOOM1000 insertado con ID {boom_id}")
            print(f"CRASH500 insertado con ID {crash_id}")
            
            # Verificar símbolos insertados
            cursor.execute("SELECT id, symbol_name, deriv_symbol FROM symbols")
            rows = cursor.fetchall()
            
            print("\nSímbolos en la base de datos:")
            for row in rows:
                print(f"  ID: {row[0]}, Nombre: {row[1]}, Deriv: {row[2]}")
            
            return True
            
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    success = insert_symbols()
    sys.exit(0 if success else 1)