#!/usr/bin/env python3
"""
Script principal de mantenimiento del sistema de trading
Proporciona comandos para realizar tareas comunes de mantenimiento
"""

import os
import sys
import argparse
import logging
from datetime import datetime
from pathlib import Path
import subprocess
import shutil

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Agregar directorio raíz al path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

# Importar configuración
try:
    from config import (
        DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME,
        BOOM_INDEX, CRASH_INDEX
    )
except ImportError as e:
    logger.error(f"Error importando configuración: {e}")
    sys.exit(1)


def clean_logs(days=7):
    """
    Limpia archivos de log antiguos
    
    Args:
        days (int): Eliminar logs más antiguos que este número de días
    """
    try:
        log_dir = project_root / "logs"
        log_dir.mkdir(exist_ok=True)
        
        now = datetime.now()
        count = 0
        
        for log_file in log_dir.glob("*.log"):
            if log_file.name in ["system.log", "dashboard.log", "deriv_stream.log"]:
                continue  # No eliminar logs principales
                
            mtime = datetime.fromtimestamp(log_file.stat().st_mtime)
            if (now - mtime).days > days:
                log_file.unlink()
                count += 1
                
        logger.info(f"Se eliminaron {count} archivos de log antiguos")
        return count
    except Exception as e:
        logger.error(f"Error limpiando logs: {e}")
        return 0


def optimize_database():
    """
    Optimiza la base de datos MySQL
    """
    try:
        # Optimización simple usando comandos MySQL
        cmd = [
            "mysql",
            "-h", DB_HOST,
            "-P", str(DB_PORT),
            "-u", DB_USER
        ]
        
        if DB_PASSWORD:
            cmd.extend(["-p" + DB_PASSWORD])
            
        cmd.extend([
            DB_NAME,
            "-e", "OPTIMIZE TABLE symbols, price_data, technical_indicators, tick_counter, significant_events, trading_signals;"
        ])
        
        logger.info("Optimizando tablas de la base de datos...")
        process = subprocess.run(cmd, capture_output=True, text=True)
        
        if process.returncode == 0:
            logger.info("Base de datos optimizada correctamente")
            return True
        else:
            logger.error(f"Error optimizando la base de datos: {process.stderr}")
            return False
    except Exception as e:
        logger.error(f"Error durante la optimización de la base de datos: {e}")
        return False


def update_system():
    """
    Actualiza el sistema a la última versión
    """
    try:
        # Actualizar dependencias
        logger.info("Actualizando dependencias...")
        subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "-r", "requirements.txt"])
        
        # Actualizar indicadores técnicos
        logger.info("Actualizando indicadores técnicos...")
        update_cmd = [sys.executable, os.path.join(project_root, "update_indicators.py")]
        subprocess.run(update_cmd)
        
        logger.info("Sistema actualizado correctamente")
        return True
    except Exception as e:
        logger.error(f"Error actualizando el sistema: {e}")
        return False


def clean_temporary_files():
    """
    Elimina archivos temporales y cachés
    """
    try:
        # Limpiar archivos __pycache__
        count = 0
        for pycache_dir in project_root.glob("**/__pycache__"):
            if pycache_dir.is_dir():
                shutil.rmtree(pycache_dir)
                count += 1
        
        # Eliminar archivos .pyc
        for pyc_file in project_root.glob("**/*.pyc"):
            pyc_file.unlink()
            count += 1
            
        logger.info(f"Se eliminaron {count} archivos temporales")
        return count
    except Exception as e:
        logger.error(f"Error limpiando archivos temporales: {e}")
        return 0


def backup_database(output_dir="./backups"):
    """
    Realiza un backup de la base de datos
    
    Args:
        output_dir: Directorio donde guardar el backup
    """
    try:
        backup_dir = Path(output_dir)
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = backup_dir / f"{DB_NAME}_{timestamp}.sql"
        
        # Comando para realizar el backup
        cmd = [
            "mysqldump",
            "-h", DB_HOST,
            "-P", str(DB_PORT),
            "-u", DB_USER
        ]
        
        if DB_PASSWORD:
            cmd.extend([f"-p{DB_PASSWORD}"])
            
        cmd.extend([
            "--add-drop-database",
            "--databases", DB_NAME
        ])
        
        # Ejecutar el comando y guardar la salida
        logger.info(f"Creando backup en {backup_file}")
        with open(backup_file, 'w') as f:
            result = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, text=True)
        
        if result.returncode == 0:
            logger.info(f"Backup creado exitosamente: {backup_file}")
            return str(backup_file)
        else:
            logger.error(f"Error creando backup: {result.stderr}")
            return None
            
    except Exception as e:
        logger.error(f"Error durante el backup: {e}")
        return None


def main():
    """Función principal"""
    parser = argparse.ArgumentParser(description="Mantenimiento del sistema de trading")
    parser.add_argument("--clean-logs", action="store_true", help="Limpiar logs antiguos")
    parser.add_argument("--log-days", type=int, default=7, help="Días para mantener logs")
    parser.add_argument("--optimize-db", action="store_true", help="Optimizar base de datos")
    parser.add_argument("--update-system", action="store_true", help="Actualizar el sistema")
    parser.add_argument("--clean-temp", action="store_true", help="Limpiar archivos temporales")
    parser.add_argument("--backup", action="store_true", help="Realizar backup de la base de datos")
    parser.add_argument("--backup-dir", default="./backups", help="Directorio para guardar backups")
    parser.add_argument("--all", action="store_true", help="Ejecutar todas las tareas de mantenimiento")
    
    args = parser.parse_args()
    
    # Si no se especifica ninguna tarea, mostrar ayuda
    if not (args.clean_logs or args.optimize_db or args.update_system or 
            args.clean_temp or args.backup or args.all):
        parser.print_help()
        return
    
    # Ejecutar tareas solicitadas
    if args.all or args.clean_logs:
        clean_logs(args.log_days)
    
    if args.all or args.backup:
        backup_database(args.backup_dir)
    
    if args.all or args.optimize_db:
        optimize_database()
    
    if args.all or args.update_system:
        update_system()
    
    if args.all or args.clean_temp:
        clean_temporary_files()
    
    logger.info("Mantenimiento del sistema completado")


if __name__ == "__main__":
    main()