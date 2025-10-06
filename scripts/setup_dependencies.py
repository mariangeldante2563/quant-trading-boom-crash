#!/usr/bin/env python3
"""
Script para instalar las dependencias necesarias para el proyecto de trading
"""

import subprocess
import sys
import platform
import os
from pathlib import Path

# Determinar el sistema operativo
OS_NAME = platform.system().lower()

# Lista de dependencias
DEPENDENCIES = [
    # Básicos
    "pandas",
    "numpy",
    "matplotlib",
    "plotly",
    
    # API y conexiones
    "websocket-client",
    "requests",
    "aiohttp",
    "mysql-connector-python",
    
    # Análisis de datos
    "ta-lib",
    "scipy",
    "scikit-learn",
    
    # Dashboard
    "streamlit",
    "tabulate",
    
    # Utilidades
    "python-dotenv",
    "tqdm",
]

def install_dependency(package):
    """
    Instala una dependencia usando pip
    
    Args:
        package (str): Nombre del paquete a instalar
    
    Returns:
        bool: True si se instaló correctamente, False en caso contrario
    """
    print(f"Instalando {package}...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ {package} instalado correctamente")
        return True
    except subprocess.CalledProcessError:
        print(f"❌ Error instalando {package}")
        return False

def install_talib():
    """
    Instala TA-Lib, que requiere manejo especial en Windows
    
    Returns:
        bool: True si se instaló correctamente, False en caso contrario
    """
    if OS_NAME == "windows":
        print("Instalando TA-Lib para Windows...")
        # En Windows, necesitamos usar wheel precompilado
        try:
            # Intentar descargar wheel precompilado
            url = "https://download.lfd.uci.edu/pythonlibs/archived/TA_Lib-0.4.24-cp311-cp311-win_amd64.whl"
            subprocess.check_call([sys.executable, "-m", "pip", "install", url])
            print("✅ TA-Lib instalado correctamente")
            return True
        except subprocess.CalledProcessError:
            print("❌ Error instalando TA-Lib para Windows. Intente instalarlo manualmente.")
            return False
    else:
        # En Linux/Mac, se puede instalar con pip
        return install_dependency("ta-lib")

def create_requirements_file():
    """
    Crea el archivo requirements.txt con todas las dependencias
    """
    project_root = Path(__file__).parent.parent
    req_file = project_root / "requirements.txt"
    
    with open(req_file, "w") as f:
        for package in DEPENDENCIES:
            f.write(f"{package}\n")
    
    print(f"✅ Archivo requirements.txt creado en {req_file}")

def main():
    """Función principal"""
    print("=== INSTALADOR DE DEPENDENCIAS DEL SISTEMA DE TRADING ===\n")
    
    # Verificar si el usuario quiere instalar todas las dependencias
    if len(sys.argv) > 1 and sys.argv[1] == "--requirements":
        create_requirements_file()
        print("\nPara instalar manualmente, use: pip install -r requirements.txt")
        return
    
    # Actualizar pip
    print("Actualizando pip...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
    
    # Instalar todas las dependencias
    success = []
    failed = []
    
    for package in DEPENDENCIES:
        if package == "ta-lib":
            if install_talib():
                success.append(package)
            else:
                failed.append(package)
        else:
            if install_dependency(package):
                success.append(package)
            else:
                failed.append(package)
    
    # Mostrar resumen
    print("\n=== RESUMEN DE INSTALACIÓN ===")
    print(f"✅ Paquetes instalados correctamente: {len(success)}")
    print(f"❌ Paquetes con errores: {len(failed)}")
    
    if failed:
        print("\nLos siguientes paquetes no se pudieron instalar. Intente instalarlos manualmente:")
        for package in failed:
            print(f"- {package}")
    
    print("\n=== INSTALACIÓN COMPLETADA ===")
    
if __name__ == "__main__":
    main()