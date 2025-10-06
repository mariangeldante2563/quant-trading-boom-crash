#!/usr/bin/env python3
"""
Script para verificar la coherencia entre las clases del modelo y las tablas de la base de datos
"""

import os
import sys
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Any

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Agregar directorio raíz al path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

try:
    from config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, DB_CHARSET
    from src.data.mysql_connector import MySQLConnector
    from src.models.database_models import DatabaseModels
except ImportError as e:
    logger.error(f"Error importando módulos: {e}")
    sys.exit(1)

def get_table_columns(db: MySQLConnector, table_name: str) -> List[Dict[str, Any]]:
    """
    Obtener la estructura de columnas de una tabla
    
    Args:
        db: Conexión a la base de datos
        table_name: Nombre de la tabla
        
    Returns:
        Lista de diccionarios con información de las columnas
    """
    with db.get_connection() as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(f"DESCRIBE {table_name}")
        columns = cursor.fetchall()
        return columns

def get_all_tables(db: MySQLConnector) -> List[str]:
    """
    Obtener todas las tablas en la base de datos
    
    Args:
        db: Conexión a la base de datos
        
    Returns:
        Lista con nombres de tablas
    """
    with db.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SHOW TABLES")
        tables = [t[0] for t in cursor.fetchall()]
        return tables

def check_model_table_consistency() -> List[Tuple[str, str, str]]:
    """
    Verificar la coherencia entre las clases del modelo y las tablas de la base de datos
    
    Returns:
        Lista de inconsistencias encontradas
    """
    # Inicializar la conexión a la base de datos
    db = MySQLConnector(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        charset=DB_CHARSET
    )
    
    # Obtener todas las tablas
    all_tables = get_all_tables(db)
    logger.info(f"Tablas en la base de datos: {len(all_tables)}")
    
    # Obtener todos los modelos
    all_models = DatabaseModels.get_all_models()
    logger.info(f"Modelos disponibles: {len(all_models)}")
    
    # Mapeo esperado entre modelos y tablas
    expected_mapping = {
        'Symbol': 'symbols',
        'PriceData': 'price_data',
        'TickCounter': 'tick_counter',
        'TechnicalIndicator': 'technical_indicators',
        'SignificantEvent': 'significant_events',
        'TradingSignal': 'trading_signals',
        'FVGAnalysis': 'fvg_analysis',
        'ImbalanceAnalysis': 'imbalance_analysis',
        'DashboardData': 'v_dashboard_data'
    }
    
    # Verificar inconsistencias
    inconsistencies = []
    
    # 1. Verificar que todas las tablas esperadas existan
    for model_name, table_name in expected_mapping.items():
        if table_name not in all_tables and not table_name.startswith('v_'):
            inconsistencies.append((model_name, table_name, f"Tabla {table_name} no existe en la base de datos"))
    
    # 2. Verificar correspondencia de campos principales
    for model_name, table_name in expected_mapping.items():
        if table_name in all_tables or table_name.startswith('v_'):
            model_class = all_models.get(model_name)
            if not model_class:
                inconsistencies.append((model_name, table_name, f"Modelo {model_name} no existe en las clases"))
                continue
            
            # Para vistas, no verificamos la estructura
            if table_name.startswith('v_'):
                continue
                
            # Obtener columnas de la tabla
            columns = get_table_columns(db, table_name)
            column_names = [c['Field'] for c in columns]
            
            # Obtener atributos de la clase
            model_instance = model_class()
            model_attrs = model_instance.__dict__.keys()
            
            # Verificar columnas principales
            for attr in model_attrs:
                # Ignorar atributos especiales
                if attr.startswith('_'):
                    continue
                    
                # Verificar si existe la columna correspondiente
                snake_case_attr = ''.join(['_' + c.lower() if c.isupper() else c for c in attr]).lstrip('_')
                if snake_case_attr not in column_names and attr not in column_names:
                    inconsistencies.append((model_name, table_name, 
                                           f"Atributo {attr} no tiene columna correspondiente en la tabla"))
    
    return inconsistencies

def main():
    """Función principal"""
    logger.info("=== VERIFICANDO COHERENCIA ENTRE MODELOS Y TABLAS ===")
    
    try:
        inconsistencies = check_model_table_consistency()
        
        if inconsistencies:
            logger.warning(f"Se encontraron {len(inconsistencies)} inconsistencias:")
            for model, table, issue in inconsistencies:
                logger.warning(f"- {model}/{table}: {issue}")
        else:
            logger.info("¡Felicidades! No se encontraron inconsistencias entre los modelos y las tablas")
            
    except Exception as e:
        logger.error(f"Error durante la verificación: {e}")
    
    logger.info("=== VERIFICACIÓN COMPLETADA ===")
    
if __name__ == "__main__":
    main()