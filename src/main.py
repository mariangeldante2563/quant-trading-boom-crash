#!/usr/bin/env python3
"""
Sistema de Trading Cuantitativo - Módulo Principal
Coordina todos los componentes del sistema de trading para Boom 1000 y Crash 500
"""

import streamlit as st
import sys
import os
import logging
from pathlib import Path

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Agregar el directorio raíz del proyecto al path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

try:
    from src.data.mysql_connector import MySQLConnector
    from src.trading_system_manager import TradingSystemManager
    from src.indicators.rsi import calculate_rsi
    from src.indicators.atr import calculate_atr
    from src.indicators.chaikin_money_flow import calculate_chaikin_money_flow
    from src.indicators.volume import analyze_volume
    from src.models.neural_network import NeuralNetwork
except ImportError as e:
    logger.error(f"Error importando módulos: {e}")
    raise

def main():
    """Función principal del sistema de trading"""
    st.title("📊 Sistema de Trading Cuantitativo - Boom 1000 y Crash 500")
    
    try:
        # Inicializar el gestor del sistema de trading
        trading_manager = TradingSystemManager()
        
        # Cargar símbolos y configuración
        symbols = trading_manager.get_all_symbols()
        
        # Mostrar dashboard
        st.subheader("Dashboard de Trading Algorítmico")
        
        # Configurar contenido principal
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.info("Panel principal del sistema de trading cuantitativo")
        
        with col2:
            st.success(f"Conexión a la base de datos establecida")
            st.write(f"Símbolos cargados: {len(symbols)}")
        
        st.info("Para ver el dashboard completo, ejecuta el archivo streamlit_dashboard.py")
        
    except Exception as e:
        logger.error(f"Error en la aplicación principal: {e}")
        st.error(f"Ha ocurrido un error: {e}")
        st.info("Por favor, verifica la configuración del sistema y la conexión a la base de datos.")

if __name__ == "__main__":
    main()