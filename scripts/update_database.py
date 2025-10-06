#!/usr/bin/env python3
"""
Script para actualizar la estructura de la base de datos para compatibilidad con la API de Deriv
"""

import os
import sys
import argparse
import logging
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
    # Importar configuración de la base de datos
    from config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, DB_CHARSET
    from src.data.mysql_connector import MySQLConnector
except ImportError as e:
    logger.error(f"Error importando módulos: {e}")
    sys.exit(1)

def update_database_schema():
    """Actualiza el esquema de la base de datos para hacerla compatible con la API de Deriv"""
    try:
        # Inicializar conexión a la base de datos
        db = MySQLConnector(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            charset=DB_CHARSET
        )
        logger.info("Conectado a la base de datos")
        
        # Cargar script SQL desde el archivo
        sql_file_path = os.path.join(project_root, 'scripts', 'update_database_schema.sql')
        
        if not os.path.exists(sql_file_path):
            logger.error(f"Archivo SQL no encontrado: {sql_file_path}")
            return False
            
        # Leer el script SQL
        with open(sql_file_path, 'r') as file:
            sql_script = file.read()
            
        # Dividir el script en comandos individuales
        # (dividimos por ';' pero ignoramos los ';' dentro de comentarios)
        commands = []
        current_command = ""
        in_comment = False
        
        for line in sql_script.splitlines():
            line = line.strip()
            
            # Ignorar líneas vacías
            if not line:
                continue
                
            # Detectar comentarios
            if line.startswith("--"):
                continue
                
            # Agregar a comando actual
            current_command += line + " "
            
            # Si encontramos punto y coma fuera de un comentario, es fin del comando
            if line.endswith(";") and not in_comment:
                commands.append(current_command)
                current_command = ""
        
        # Ejecutar cada comando por separado
        with db.get_connection() as conn:
            cursor = conn.cursor()
            
            for i, command in enumerate(commands):
                if command.strip():
                    try:
                        logger.info(f"Ejecutando comando SQL #{i+1}")
                        cursor.execute(command)
                        conn.commit()
                    except Exception as e:
                        logger.error(f"Error ejecutando comando SQL #{i+1}: {e}")
                        logger.error(f"Comando: {command}")
                        conn.rollback()
            
            logger.info("Todos los comandos SQL ejecutados correctamente")
            
        return True
        
    except Exception as e:
        logger.error(f"Error durante la actualización de la base de datos: {e}")
        return False

def main():
    # Parsear argumentos
    parser = argparse.ArgumentParser(description='Actualizar esquema de base de datos para compatibilidad con API')
    args = parser.parse_args()
    
    logger.info("=== ACTUALIZACIÓN DE ESQUEMA DE BASE DE DATOS ===")
    
    # Ejecutar actualización
    success = update_database_schema()
    
    if success:
        logger.info("Base de datos actualizada correctamente")
    else:
        logger.error("Error actualizando la base de datos")
        sys.exit(1)

if __name__ == "__main__":
    main()