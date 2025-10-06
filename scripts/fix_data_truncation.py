#!/usr/bin/env python3
"""
Script para actualizar y corregir la estructura de la base de datos
para resolver los problemas con la columna 'data_source'
"""

import os
import sys
from pathlib import Path
import logging
import mysql.connector

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Agregar directorio raíz al path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

try:
    from config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, DB_CHARSET
except ImportError as e:
    logger.error(f"Error importando módulos: {e}")
    sys.exit(1)

def create_connection():
    """Establecer conexión directa a MySQL sin usar el pool"""
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            charset=DB_CHARSET
        )
        logger.info("Conexión directa a MySQL establecida")
        return conn
    except mysql.connector.Error as e:
        logger.error(f"Error al conectar a MySQL: {e}")
        return None

def execute_query(conn, query, params=None):
    """Ejecutar una consulta SQL"""
    try:
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        conn.commit()
        cursor.close()
        logger.info("Consulta ejecutada correctamente")
        return True
    except mysql.connector.Error as e:
        logger.error(f"Error al ejecutar la consulta: {e}")
        logger.error(f"Query: {query}")
        conn.rollback()
        return False

def fix_data_source_column():
    """
    Corregir la columna data_source en la tabla price_data
    """
    conn = create_connection()
    if not conn:
        return
        
    # Verificar la estructura actual de la columna
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SHOW COLUMNS FROM price_data LIKE 'data_source'")
    column_info = cursor.fetchone()
    
    if column_info:
        logger.info(f"Información de columna 'data_source': {column_info}")
        
        # Actualizar el tipo de la columna para hacerla más compatible
        query = """
        ALTER TABLE price_data 
        MODIFY COLUMN data_source VARCHAR(50) NOT NULL;
        """
        
        success = execute_query(conn, query)
        if success:
            logger.info("Columna 'data_source' actualizada correctamente")
        else:
            logger.error("Error al actualizar la columna 'data_source'")
    else:
        logger.error("Columna 'data_source' no encontrada en la tabla price_data")
    
    # Cerrar la conexión
    conn.close()

def main():
    """Función principal"""
    logger.info("Iniciando actualización de la base de datos para corregir errores de truncamiento...")
    
    # Corregir la columna data_source
    fix_data_source_column()
    
    logger.info("Actualización completada")

if __name__ == "__main__":
    main()