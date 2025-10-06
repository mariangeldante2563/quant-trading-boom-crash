#!/usr/bin/env python3
"""
Sistema de Trading Cuantitativo para Boom 1000 y Crash 500
Punto de entrada principal del sistema

Este script permite iniciar los diferentes componentes del sistema:
1. Dashboard de visualización
2. Streaming de datos
3. Actualización de indicadores
4. Mantenimiento del sistema
"""

import os
import sys
import argparse
from pathlib import Path
import logging
import subprocess

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='logs/system.log',
    filemode='a'
)
logger = logging.getLogger(__name__)


def main():
    """Función principal del sistema"""
    # Crear directorio de logs si no existe
    logs_dir = Path(__file__).parent / "logs"
    logs_dir.mkdir(exist_ok=True)
    
    # Configurar argumentos de línea de comandos
    parser = argparse.ArgumentParser(
        description="Sistema de Trading Cuantitativo para Boom 1000 y Crash 500",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python main.py dashboard    # Iniciar el dashboard
  python main.py stream       # Iniciar streaming de datos
  python main.py update       # Actualizar indicadores
  python main.py setup        # Configuración inicial
  python main.py maintenance  # Mantenimiento del sistema
        """
    )
    
    # Crear subcomandos
    subparsers = parser.add_subparsers(dest="command", help="Comando a ejecutar")
    
    # Subcomando: dashboard
    dashboard_parser = subparsers.add_parser("dashboard", help="Iniciar el dashboard")
    dashboard_parser.add_argument("--port", type=int, default=8501, 
                                 help="Puerto para el servidor Streamlit")
    
    # Subcomando: stream
    stream_parser = subparsers.add_parser("stream", help="Iniciar streaming de datos")
    stream_parser.add_argument("--symbols", nargs="+", default=["BOOM1000", "CRASH500"],
                              help="Símbolos para hacer streaming")
    stream_parser.add_argument("--debug", action="store_true", 
                              help="Activar modo de depuración")
    
    # Subcomando: update
    update_parser = subparsers.add_parser("update", help="Actualizar indicadores")
    update_parser.add_argument("--days", type=int, default=7,
                              help="Días hacia atrás para actualizar")
    
    # Subcomando: setup
    setup_parser = subparsers.add_parser("setup", help="Configuración inicial")
    setup_parser.add_argument("--reset", action="store_true",
                             help="Resetear la configuración existente")
    
    # Subcomando: maintenance
    maint_parser = subparsers.add_parser("maintenance", help="Mantenimiento del sistema")
    maint_parser.add_argument("--clean-logs", action="store_true", 
                              help="Limpiar logs antiguos")
    maint_parser.add_argument("--optimize-db", action="store_true",
                             help="Optimizar base de datos")
    maint_parser.add_argument("--backup", action="store_true",
                             help="Crear backup de la base de datos")
    
    # Procesar argumentos
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 0
        
    try:
        if args.command == "dashboard":
            # Iniciar el dashboard
            cmd = [sys.executable, "run_dashboard.py"]
            if args.port != 8501:
                cmd.extend(["--port", str(args.port)])
            print(f"Iniciando dashboard en puerto {args.port}...")
            subprocess.run(cmd)
            
        elif args.command == "stream":
            # Iniciar streaming de datos
            cmd = [sys.executable, "run_stream.py"]
            if args.symbols:
                cmd.extend(["--symbols"] + args.symbols)
            if args.debug:
                cmd.append("--debug")
            
            symbols_str = " ".join(args.symbols)
            print(f"Iniciando streaming para {symbols_str}...")
            subprocess.run(cmd)
            
        elif args.command == "update":
            # Actualizar indicadores
            cmd = [sys.executable, "run_update_indicators.py"]
            if args.days != 7:
                cmd.extend(["--days", str(args.days)])
                
            print(f"Actualizando indicadores (últimos {args.days} días)...")
            subprocess.run(cmd)
            
        elif args.command == "setup":
            # Configuración inicial
            cmd = [sys.executable, "setup_symbols.py"]
            if args.reset:
                cmd.append("--reset")
                
            print("Ejecutando configuración inicial...")
            subprocess.run(cmd)
            
        elif args.command == "maintenance":
            # Mantenimiento del sistema
            cmd = [sys.executable, "system_maintenance.py"]
            
            if args.clean_logs:
                cmd.append("--clean-logs")
                
            if args.optimize_db:
                cmd.append("--optimize-db")
                
            if args.backup:
                cmd.append("--backup")
                
            if not any([args.clean_logs, args.optimize_db, args.backup]):
                cmd.append("--all")
                
            print("Ejecutando mantenimiento del sistema...")
            subprocess.run(cmd)
            
    except Exception as e:
        logger.error(f"Error ejecutando comando {args.command}: {e}")
        print(f"Error: {e}")
        return 1
        
    return 0


if __name__ == "__main__":
    sys.exit(main())