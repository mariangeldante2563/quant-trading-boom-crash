#!/usr/bin/env python3
"""
Script de mantenimiento para la base de datos quant_trading_deriv
Realiza tareas de optimización, limpieza y backup
"""

import sys
import os
import logging
import argparse
import subprocess
import shutil
from datetime import datetime, timedelta
from pathlib import Path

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
        DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, DB_CHARSET
    )
    from src.data.mysql_connector import MySQLConnector
except ImportError as e:
    logger.error(f"Error importando módulos: {e}")
    sys.exit(1)

def backup_database(output_dir: str) -> bool:
    """
    Realiza un backup de la base de datos
    
    Args:
        output_dir: Directorio donde guardar el backup
        
    Returns:
        bool: True si el backup fue exitoso, False en caso contrario
    """
    try:
        # Crear directorio si no existe
        backup_dir = Path(output_dir)
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Generar nombre de archivo con timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = backup_dir / f"quant_trading_deriv_{timestamp}.sql"
        
        # Comando para mysqldump
        cmd = [
            "mysqldump",
            f"--host={DB_HOST}",
            f"--port={DB_PORT}",
            f"--user={DB_USER}"
        ]
        
        if DB_PASSWORD:
            cmd.append(f"--password={DB_PASSWORD}")
            
        cmd.append(DB_NAME)
        
        # Ejecutar comando y guardar salida en archivo
        with open(backup_file, 'w') as f:
            result = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, text=True)
            
        if result.returncode == 0:
            logger.info(f"Backup creado exitosamente: {backup_file}")
            return True
        else:
            logger.error(f"Error creando backup: {result.stderr}")
            return False
            
    except Exception as e:
        logger.error(f"Error durante el backup: {e}")
        return False

def clean_old_data(days_to_keep: int = 30) -> bool:
    """
    Elimina datos antiguos de la base de datos
    
    Args:
        days_to_keep: Cantidad de días de datos a conservar
        
    Returns:
        bool: True si la limpieza fue exitosa
    """
    try:
        db = MySQLConnector(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            charset=DB_CHARSET
        )
        
        # Calcular fecha límite
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        cutoff_str = cutoff_date.strftime("%Y-%m-%d %H:%M:%S")
        
        # Tablas a limpiar y sus dependencias
        tables_to_clean = [
            "technical_indicators",
            "price_data",
            "tick_counter",
            "significant_events",
            "trading_signals"
        ]
        
        for table in tables_to_clean:
            query = f"""
            DELETE FROM {table} 
            WHERE timestamp < '{cutoff_str}'
            """
            
            try:
                result = db.execute_query(query)
                logger.info(f"Limpieza de {table}: datos anteriores a {cutoff_str} eliminados")
            except Exception as e:
                logger.error(f"Error limpiando tabla {table}: {e}")
        
        # Optimizar tablas
        for table in tables_to_clean:
            try:
                db.execute_query(f"OPTIMIZE TABLE {table}")
                logger.info(f"Tabla {table} optimizada")
            except Exception as e:
                logger.warning(f"Error optimizando tabla {table}: {e}")
        
        return True
        
    except Exception as e:
        logger.error(f"Error durante limpieza de datos: {e}")
        return False

def optimize_database() -> bool:
    """
    Realiza optimización de la base de datos
    
    Returns:
        bool: True si la optimización fue exitosa
    """
    try:
        db = MySQLConnector(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            charset=DB_CHARSET
        )
        
        # Obtener lista de tablas
        tables = db.execute_query("SHOW TABLES")
        table_names = [table[0] for table in tables]
        
        # Analizar y optimizar cada tabla
        for table in table_names:
            try:
                # Analizar tabla
                db.execute_query(f"ANALYZE TABLE {table}")
                logger.info(f"Tabla {table} analizada")
                
                # Optimizar tabla
                db.execute_query(f"OPTIMIZE TABLE {table}")
                logger.info(f"Tabla {table} optimizada")
            except Exception as e:
                logger.warning(f"Error optimizando tabla {table}: {e}")
        
        return True
        
    except Exception as e:
        logger.error(f"Error durante optimización de base de datos: {e}")
        return False

def main():
    """Función principal del script"""
    parser = argparse.ArgumentParser(description="Mantenimiento de base de datos quant_trading_deriv")
    parser.add_argument("--backup", action="store_true", help="Realizar backup de la base de datos")
    parser.add_argument("--backup-dir", default="./backups", help="Directorio para guardar backups")
    parser.add_argument("--clean", action="store_true", help="Limpiar datos antiguos")
    parser.add_argument("--days-to-keep", type=int, default=30, help="Días de datos a conservar")
    parser.add_argument("--optimize", action="store_true", help="Optimizar base de datos")
    parser.add_argument("--all", action="store_true", help="Realizar todas las operaciones")
    
    args = parser.parse_args()
    
    # Si no se especifica ninguna acción, mostrar ayuda
    if not (args.backup or args.clean or args.optimize or args.all):
        parser.print_help()
        return
    
    # Realizar acciones según argumentos
    if args.all or args.backup:
        logger.info("Iniciando backup de base de datos...")
        backup_database(args.backup_dir)
    
    if args.all or args.clean:
        logger.info(f"Iniciando limpieza de datos antiguos (manteniendo {args.days_to_keep} días)...")
        clean_old_data(args.days_to_keep)
    
    if args.all or args.optimize:
        logger.info("Iniciando optimización de base de datos...")
        optimize_database()
    
    logger.info("Operaciones de mantenimiento completadas")

if __name__ == "__main__":
    main()