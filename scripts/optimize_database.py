#!/usr/bin/env python3
"""
Script para optimizar el rendimiento de la base de datos
Ejecuta las optimizaciones SQL y valida los resultados
"""

import sys
import os
import argparse
import logging
from pathlib import Path
import time

# Agregar directorio raíz al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Importar conector a la base de datos
from src.data.mysql_connector import MySQLConnector

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/database_optimization.log')
    ]
)
logger = logging.getLogger(__name__)


def read_sql_file(file_path):
    """
    Lee un archivo SQL y devuelve las consultas separadas
    
    Args:
        file_path: Ruta al archivo SQL
        
    Returns:
        Lista de consultas SQL
    """
    with open(file_path, 'r') as f:
        sql = f.read()
    
    # Dividir por punto y coma, pero ignorar los que están dentro de comentarios
    queries = []
    current_query = ""
    in_comment = False
    
    for line in sql.split('\n'):
        line = line.strip()
        
        # Ignorar líneas de comentario
        if line.startswith('--') or line == '':
            continue
            
        # Agregar a la consulta actual
        current_query += line + ' '
        
        # Si encontramos un punto y coma, agregar la consulta a la lista
        if line.endswith(';'):
            queries.append(current_query.strip())
            current_query = ""
    
    return queries


def execute_optimization(db_config, sql_file, dry_run=False):
    """
    Ejecuta las optimizaciones SQL
    
    Args:
        db_config: Configuración de la base de datos
        sql_file: Archivo SQL con las optimizaciones
        dry_run: Si es True, muestra las consultas sin ejecutarlas
        
    Returns:
        True si la optimización fue exitosa, False en caso contrario
    """
    # Leer consultas SQL
    queries = read_sql_file(sql_file)
    logger.info(f"Leídas {len(queries)} consultas del archivo {sql_file}")
    
    if dry_run:
        logger.info("Modo dry-run: mostrando consultas sin ejecutar")
        for i, query in enumerate(queries, 1):
            logger.info(f"Consulta {i}: {query}")
        return True
    
    # Conectar a la base de datos
    try:
        db = MySQLConnector(
            host=db_config['host'],
            port=db_config['port'],
            user=db_config['user'],
            password=db_config['password'],
            database=db_config['database']
        )
        
        # Ejecutar cada consulta
        for i, query in enumerate(queries, 1):
            try:
                logger.info(f"Ejecutando consulta {i}/{len(queries)}")
                start_time = time.time()
                
                # Si es una consulta SELECT, ejecutar como query
                if query.upper().strip().startswith('SELECT'):
                    result = db.execute_query(query)
                    if result:
                        logger.info(f"Resultado: {result}")
                else:
                    # Si no es SELECT, ejecutar como update
                    db.execute_update(query)
                    
                duration = time.time() - start_time
                logger.info(f"Consulta {i} completada en {duration:.2f} segundos")
                
            except Exception as e:
                logger.error(f"Error ejecutando consulta {i}: {e}")
                logger.error(f"Consulta: {query}")
                
                # Preguntar si continuar
                if i < len(queries):
                    if not input("¿Continuar con la siguiente consulta? (s/n): ").lower().startswith('s'):
                        return False
        
        logger.info("Optimización de base de datos completada")
        return True
        
    except Exception as e:
        logger.error(f"Error conectando a la base de datos: {e}")
        return False


def main():
    """Función principal"""
    parser = argparse.ArgumentParser(description="Optimiza el rendimiento de la base de datos")
    parser.add_argument('--host', default='localhost', help='Host de MySQL')
    parser.add_argument('--port', type=int, default=3306, help='Puerto de MySQL')
    parser.add_argument('--user', default='root', help='Usuario de MySQL')
    parser.add_argument('--password', help='Contraseña de MySQL')
    parser.add_argument('--database', default='quant_trading_deriv', help='Nombre de la base de datos')
    parser.add_argument('--file', help='Archivo SQL personalizado')
    parser.add_argument('--dry-run', action='store_true', help='Mostrar consultas sin ejecutarlas')
    
    args = parser.parse_args()
    
    # Configurar carpeta de logs
    logs_dir = Path('logs')
    logs_dir.mkdir(exist_ok=True)
    
    # Determinar archivo SQL a usar
    if args.file:
        sql_file = args.file
    else:
        sql_file = os.path.join('scripts', 'optimize_database.sql')
    
    if not os.path.exists(sql_file):
        logger.error(f"No se encontró el archivo SQL: {sql_file}")
        return 1
    
    # Configurar base de datos
    db_config = {
        'host': args.host,
        'port': args.port,
        'user': args.user,
        'password': args.password or '',
        'database': args.database
    }
    
    # Ejecutar optimización
    success = execute_optimization(db_config, sql_file, args.dry_run)
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())