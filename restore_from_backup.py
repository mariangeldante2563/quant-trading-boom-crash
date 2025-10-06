#!/usr/bin/env python3
"""
Script para restaurar archivos de la carpeta de backups
Permite recuperar archivos que fueron movidos a backups durante la limpieza del proyecto
"""

import os
import sys
import shutil
from pathlib import Path
import argparse
import logging

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Directorio del proyecto
PROJECT_ROOT = Path(__file__).parent
BACKUPS_DIR = PROJECT_ROOT / "backups"


def list_backup_files():
    """Lista todos los archivos en la carpeta de backups"""
    if not BACKUPS_DIR.exists():
        logger.error(f"La carpeta de backups no existe: {BACKUPS_DIR}")
        return []
    
    backup_files = []
    for file in BACKUPS_DIR.glob("**/*"):
        if file.is_file():
            backup_files.append(file.relative_to(BACKUPS_DIR))
    
    return backup_files


def restore_file(filename, destination=None, overwrite=False):
    """
    Restaura un archivo desde backups
    
    Args:
        filename: Nombre del archivo a restaurar
        destination: Destino para restaurar (por defecto: directorio raíz)
        overwrite: Si es True, sobrescribe archivos existentes
    """
    source_path = BACKUPS_DIR / filename
    if not source_path.exists():
        logger.error(f"El archivo no existe en backups: {source_path}")
        return False
    
    if destination:
        dest_path = Path(destination)
    else:
        # Por defecto, restaurar a la raíz del proyecto
        dest_path = PROJECT_ROOT / source_path.name
    
    # Comprobar si el archivo de destino ya existe
    if dest_path.exists() and not overwrite:
        logger.error(f"El archivo de destino ya existe: {dest_path}")
        logger.error("Use --overwrite para sobrescribir")
        return False
    
    # Asegurar que el directorio de destino existe
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        # Copiar el archivo (no moverlo, para mantener el backup)
        shutil.copy2(source_path, dest_path)
        logger.info(f"Archivo restaurado: {dest_path}")
        return True
    except Exception as e:
        logger.error(f"Error restaurando archivo: {e}")
        return False


def main():
    """Función principal"""
    parser = argparse.ArgumentParser(description="Restaura archivos desde la carpeta de backups")
    parser.add_argument("--list", action="store_true", help="Lista todos los archivos en backups")
    parser.add_argument("--restore", help="Nombre del archivo a restaurar")
    parser.add_argument("--destination", help="Ruta de destino para restaurar el archivo")
    parser.add_argument("--overwrite", action="store_true", help="Sobrescribe archivos existentes")
    
    args = parser.parse_args()
    
    if args.list:
        print("\n=== Archivos disponibles en backups ===")
        backup_files = list_backup_files()
        if not backup_files:
            print("No hay archivos en la carpeta de backups")
            return 0
        
        for i, file in enumerate(backup_files, 1):
            print(f"{i}. {file}")
        print("\nPara restaurar: python restore_from_backup.py --restore NOMBRE_ARCHIVO")
        return 0
    
    if args.restore:
        success = restore_file(args.restore, args.destination, args.overwrite)
        return 0 if success else 1
    
    # Si no se especifica ninguna opción, mostrar ayuda
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())