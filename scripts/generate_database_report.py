#!/usr/bin/env python3
"""
Informe completo de estructura de la base de datos
Verifica la coherencia y documenta la estructura actual
"""

import os
import sys
import time
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Any
import pandas as pd
from tabulate import tabulate

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Agregar directorio raíz al path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

try:
    from config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, DB_CHARSET
    from src.data.mysql_connector import MySQLConnector
except ImportError as e:
    logger.error(f"Error importando módulos: {e}")
    sys.exit(1)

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

def get_table_records(db: MySQLConnector, table_name: str, limit: int = 5) -> List[Dict[str, Any]]:
    """
    Obtener registros de muestra de una tabla
    
    Args:
        db: Conexión a la base de datos
        table_name: Nombre de la tabla
        limit: Número máximo de registros
        
    Returns:
        Lista de registros
    """
    try:
        with db.get_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(f"SELECT * FROM {table_name} LIMIT {limit}")
            records = cursor.fetchall()
            return records
    except Exception as e:
        logger.warning(f"Error al obtener registros de {table_name}: {e}")
        return []

def get_table_count(db: MySQLConnector, table_name: str) -> int:
    """
    Obtener número de registros en una tabla
    
    Args:
        db: Conexión a la base de datos
        table_name: Nombre de la tabla
        
    Returns:
        Número de registros
    """
    try:
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            return count
    except Exception as e:
        logger.warning(f"Error al contar registros de {table_name}: {e}")
        return -1

def generate_database_report(output_file: str = "database_report.md"):
    """
    Generar informe completo de la base de datos
    
    Args:
        output_file: Ruta del archivo de salida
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
    tables_info = []
    
    for table in all_tables:
        # Obtener columnas
        columns = get_table_columns(db, table)
        # Obtener conteo
        count = get_table_count(db, table)
        # Agregar a la lista
        tables_info.append({
            'name': table,
            'columns': len(columns),
            'records': count,
            'structure': columns
        })
    
    # Generar informe
    report_path = os.path.join(project_root, output_file)
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("# Informe de Estructura de Base de Datos\n\n")
        f.write(f"Base de datos: **{DB_NAME}**\n")
        f.write(f"Fecha: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        # Resumen general
        f.write("## Resumen General\n\n")
        summary_data = [(t['name'], t['columns'], t['records']) for t in tables_info]
        summary_header = ["Tabla", "Columnas", "Registros"]
        f.write(tabulate(summary_data, headers=summary_header, tablefmt="github"))
        f.write("\n\n")
        
        # Detalles de cada tabla
        f.write("## Detalles por Tabla\n\n")
        for table_info in tables_info:
            table_name = table_info['name']
            f.write(f"### {table_name}\n\n")
            f.write(f"- **Registros:** {table_info['records']}\n")
            f.write(f"- **Columnas:** {table_info['columns']}\n\n")
            
            # Estructura de la tabla
            f.write("#### Estructura\n\n")
            structure_data = [(c['Field'], c['Type'], c['Null'], c['Key'], c['Default']) for c in table_info['structure']]
            structure_header = ["Campo", "Tipo", "Nulo", "Clave", "Valor por defecto"]
            f.write(tabulate(structure_data, headers=structure_header, tablefmt="github"))
            f.write("\n\n")
            
            # Muestra de datos
            if not table_name.startswith("v_"):
                sample_records = get_table_records(db, table_name, 3)
                if sample_records:
                    f.write("#### Muestra de Datos\n\n")
                    # Convertir a DataFrame para facilitar la visualización
                    try:
                        df = pd.DataFrame(sample_records)
                        f.write(tabulate(df.head(3), headers="keys", tablefmt="github"))
                    except Exception:
                        # Fallback si hay problemas con pandas
                        sample_data = []
                        for record in sample_records[:3]:
                            row = []
                            for k, v in record.items():
                                if len(str(v)) > 20:
                                    v = str(v)[:20] + "..."
                                row.append(v)
                            sample_data.append(row)
                        sample_header = list(sample_records[0].keys())
                        f.write(tabulate(sample_data, headers=sample_header, tablefmt="github"))
                    f.write("\n\n")
    
    logger.info(f"Informe generado en: {report_path}")
    return report_path

def main():
    """Función principal"""
    logger.info("=== GENERANDO INFORME DE ESTRUCTURA DE BASE DE DATOS ===")
    
    try:
        report_path = generate_database_report()
        logger.info(f"Informe completado: {report_path}")
        logger.info(f"El informe contiene la estructura actual de todas las tablas")
    except Exception as e:
        logger.error(f"Error durante la generación del informe: {e}")
    
    logger.info("=== PROCESO COMPLETADO ===")
    
if __name__ == "__main__":
    main()