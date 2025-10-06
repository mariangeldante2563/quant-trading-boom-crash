#!/usr/bin/env python3
"""
Script principal para iniciar el streaming de datos de Deriv.

Este script actúa como un launcher para el sistema de streaming de datos desde la API de Deriv.
Configura y ejecuta el proceso de conexión con la API y almacenamiento en la base de datos,
proporcionando una interfaz de línea de comandos amigable para el usuario.

Funcionalidades principales:
- Configuración de símbolos para el streaming (BOOM1000, CRASH500, etc.)
- Activación de modo debug para mejor diagnóstico
- Opción para ejecutar sin almacenamiento en base de datos (modo prueba)
- Gestión de logs centralizada

Uso:
    python run_stream.py [--symbols SYMBOL1 SYMBOL2] [--debug] [--no-store]

Ejemplo:
    python run_stream.py --symbols BOOM1000 CRASH500 --debug
"""

import sys
import os
import argparse
from pathlib import Path
import logging
import subprocess

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='logs/stream_launcher.log',
    filemode='a'
)
logger = logging.getLogger(__name__)

# Ruta al script real de streaming
STREAM_SCRIPT = Path(__file__).parent / "src" / "data" / "deriv_websocket.py"


def main():
    """
    Función principal para iniciar el streaming de datos.
    
    Esta función configura el entorno, procesa los argumentos de la línea de comandos
    y ejecuta el script de streaming con los parámetros adecuados.
    
    Returns:
        int: 0 si la ejecución fue exitosa, 1 si ocurrió algún error
    """
    # Crear directorio de logs si no existe
    logs_dir = Path(__file__).parent / "logs"
    logs_dir.mkdir(exist_ok=True)
    
    # Configurar argumentos de línea de comandos
    parser = argparse.ArgumentParser(description="Inicia el streaming de datos desde Deriv API")
    parser.add_argument("--symbols", nargs="+", default=["BOOM1000", "CRASH500"], 
                        help="Símbolos para hacer streaming (por defecto: BOOM1000 CRASH500)")
    parser.add_argument("--debug", action="store_true", 
                        help="Activa el modo de depuración con logs más detallados")
    parser.add_argument("--no-store", action="store_true", 
                        help="No almacenar datos en la base de datos (solo para pruebas)")
    parser.add_argument("--timeout", type=int, 
                        help="Tiempo máximo de ejecución en segundos (opcional)")
    
    args = parser.parse_args()
    
    try:
        # Verificar que el script de streaming existe
        if not STREAM_SCRIPT.exists():
            logger.error(f"No se encontró el script de streaming: {STREAM_SCRIPT}")
            print(f"Error: No se encontró el script de streaming en {STREAM_SCRIPT}")
            return 1
            
        # Construir comando para el script real
        cmd = [sys.executable, str(STREAM_SCRIPT)]
        
        # Agregar argumentos
        if args.symbols:
            cmd.extend(["--symbols"] + args.symbols)
        
        if args.debug:
            cmd.append("--debug")
            logger.setLevel(logging.DEBUG)
            
        if args.no_store:
            cmd.append("--no-store")
            logger.info("Ejecutando en modo de prueba (sin almacenamiento en BD)")
            
        if args.timeout:
            cmd.extend(["--timeout", str(args.timeout)])
            logger.info(f"Configurando tiempo de ejecución máximo: {args.timeout} segundos")
        
        # Informar al usuario
        symbols_str = " ".join(args.symbols)
        print(f"Iniciando streaming para: {symbols_str}")
        print(f"Los logs se almacenarán en: {logs_dir / 'deriv_stream.log'}")
        
        # Registrar en logs
        logger.info(f"Iniciando streaming para símbolos: {symbols_str}")
        logger.debug(f"Comando: {' '.join(cmd)}")
        
        # Ejecutar el script
        result = subprocess.run(cmd, capture_output=args.debug)
        
        # Verificar resultado
        if result.returncode != 0:
            logger.warning(f"El script de streaming terminó con código: {result.returncode}")
            if args.debug and result.stderr:
                logger.error(f"Error: {result.stderr.decode('utf-8')}")
        else:
            logger.info("Streaming finalizado correctamente")
        
    except Exception as e:
        logger.error(f"Error iniciando el streaming: {e}")
        print(f"Error: {e}")
        return 1
        
    return 0


if __name__ == "__main__":
    sys.exit(main())