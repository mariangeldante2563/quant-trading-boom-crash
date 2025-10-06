#!/usr/bin/env python3
"""
Script de inicio del Dashboard Streamlit
Este script inicia la interfaz web del sistema de trading
"""

import sys
import subprocess
from pathlib import Path

# Redirigir al script de dashboard principal
script_path = Path(__file__).parent / "src" / "dashboard" / "dashboard.py"

if __name__ == "__main__":
    # Pasar argumentos al script real
    cmd = ["streamlit", "run", str(script_path)] + sys.argv[1:]
    subprocess.run(cmd)