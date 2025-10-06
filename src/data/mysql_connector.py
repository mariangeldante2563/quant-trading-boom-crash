"""
Conector MySQL optimizado para el sistema de trading cuantitativo
Diseñado específicamente para la base de datos quant_trading_deriv
"""

import mysql.connector
from mysql.connector import pooling, Error
import pandas as pd
from datetime import datetime, timezone
import logging
import time
from typing import Dict, List, Optional, Tuple, Any
import json
from contextlib import contextmanager

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MySQLConnector:
    """
    Conector MySQL con pool de conexiones optimizado para trading de alta frecuencia
    """
    
    def __init__(self, host: str, port: int, user: str, password: str, 
                 database: str, charset: str = 'utf8mb4', 
                 pool_name: str = 'quant_trading_pool', pool_size: int = 10):
        """
        Inicializar el conector MySQL con pool de conexiones
        
        Args:
            host: Dirección del servidor MySQL
            port: Puerto del servidor MySQL
            user: Usuario de MySQL
            password: Contraseña de MySQL
            database: Nombre de la base de datos
            charset: Codificación de caracteres
            pool_name: Nombre del pool de conexiones
            pool_size: Tamaño del pool de conexiones
        """
        self.config = {
            'host': host,
            'port': port,
            'user': user,
            'password': password,
            'database': database,
            'charset': charset,
            'autocommit': True,
            'raise_on_warnings': True,
            'use_unicode': True,
            'time_zone': '+00:00'  # UTC
        }
        
        self.pool_config = {
            'pool_name': pool_name,
            'pool_size': pool_size,
            'pool_reset_session': True,
            **self.config
        }
        
        self.connection_pool = None
        self._initialize_pool()
    
    def _initialize_pool(self):
        """Inicializar el pool de conexiones"""
        try:
            self.connection_pool = pooling.MySQLConnectionPool(**self.pool_config)
            logger.info(f"Pool de conexiones MySQL inicializado: {self.pool_config['pool_name']}")
            
            # Probar conexión inicial
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                cursor.fetchone()
                logger.info("Conexión MySQL validada exitosamente")
                
        except Error as e:
            logger.error(f"Error inicializando pool MySQL: {e}")
            raise
    
    @contextmanager
    def get_connection(self):
        """
        Context manager para obtener conexión del pool
        Maneja automáticamente los errores y el cierre de la conexión
        """
        connection = None
        retry_count = 0
        max_retries = 3
        
        while retry_count < max_retries:
            try:
                connection = self.connection_pool.get_connection()
                yield connection
                break
            except Error as e:
                retry_count += 1
                if retry_count < max_retries:
                    logger.warning(f"Error obteniendo conexión (intento {retry_count}): {e}. Reintentando...")
                    time.sleep(0.5)  # Pequeña pausa antes de reintentar
                else:
                    logger.error(f"Error obteniendo conexión después de {max_retries} intentos: {e}")
                    if connection:
                        connection.rollback()
                    raise
            finally:
                if connection and connection.is_connected():
                    connection.close()
    
    def execute_query(self, query: str, params: Optional[Dict] = None) -> List[Tuple]:
        """
        Ejecutar query SELECT y retornar resultados
        
        Args:
            query: Query SQL
            params: Diccionario con los parámetros del query
            
        Returns:
            Lista de tuplas con los resultados
        """
        # Optimización: Añadir LIMIT si no está especificado para prevenir grandes resultados
        query = query.strip()
        if query.upper().startswith("SELECT") and "LIMIT" not in query.upper():
            # Añadir LIMIT solo si no es una consulta de agregación (COUNT, AVG, etc.)
            if not any(agg in query.upper() for agg in ["COUNT(", "SUM(", "AVG(", "MIN(", "MAX("]):
                query += " LIMIT 10000"  # Protección contra consultas muy grandes
                logger.debug("Añadido LIMIT 10000 a la consulta para protección")
        
        start_time = time.time()
        
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params or {})
                results = cursor.fetchall()
                cursor.close()
                
                # Registrar consultas lentas
                duration = time.time() - start_time
                if duration > 1.0:  # Más de 1 segundo se considera lenta
                    logger.warning(f"Consulta lenta ({duration:.2f}s): {query}")
                
                return results
        except Error as e:
            logger.error(f"Error ejecutando query: {e}")
            logger.error(f"Query: {query}")
            logger.error(f"Params: {params}")
            raise
    
    def execute_query_df(self, query: str, params: Optional[Dict] = None, 
                     optimize_types: bool = True, chunk_size: Optional[int] = None) -> pd.DataFrame:
        """
        Ejecutar query y retornar como DataFrame de pandas con optimizaciones
        
        Args:
            query: Query SQL
            params: Diccionario con los parámetros del query
            optimize_types: Si es True, optimiza los tipos de datos del DataFrame
            chunk_size: Si se especifica, usa lectura incremental para grandes conjuntos de datos
            
        Returns:
            DataFrame con los resultados
        """
        # Optimización: Añadir LIMIT si no está especificado
        query = query.strip()
        if query.upper().startswith("SELECT") and "LIMIT" not in query.upper():
            if not any(agg in query.upper() for agg in ["COUNT(", "SUM(", "AVG(", "MIN(", "MAX("]):
                query += " LIMIT 100000"  # Protección para DataFrames
        
        start_time = time.time()
        
        try:
            with self.get_connection() as conn:
                if chunk_size:
                    # Para conjuntos grandes, usar lectura incremental
                    chunks = []
                    for chunk in pd.read_sql(query, conn, params=params, chunksize=chunk_size):
                        chunks.append(chunk)
                    df = pd.concat(chunks) if chunks else pd.DataFrame()
                else:
                    # Lectura normal
                    df = pd.read_sql(query, conn, params=params)
                
                # Optimizar tipos de datos para menor uso de memoria
                if optimize_types and not df.empty:
                    for col in df.select_dtypes(include=['float64']).columns:
                        if df[col].isna().sum() == 0:  # No hay NaN
                            df[col] = pd.to_numeric(df[col], downcast='float')
                    
                    for col in df.select_dtypes(include=['int64']).columns:
                        if df[col].isna().sum() == 0:  # No hay NaN
                            df[col] = pd.to_numeric(df[col], downcast='integer')
                
                # Registrar consultas lentas
                duration = time.time() - start_time
                if duration > 2.0:  # Umbral más alto para DataFrames
                    logger.warning(f"Consulta DataFrame lenta ({duration:.2f}s): {query}")
                
                return df
        except Error as e:
            logger.error(f"Error ejecutando query para DataFrame: {e}")
            logger.error(f"Query: {query}")
            logger.error(f"Params: {params}")
            raise
    
    def execute_insert(self, query: str, params: Optional[Tuple] = None) -> int:
        """
        Ejecutar INSERT y retornar el ID insertado
        
        Args:
            query: Query INSERT
            params: Parámetros del query
            
        Returns:
            ID del registro insertado
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params or ())
                last_id = cursor.lastrowid
                cursor.close()
                return last_id
        except Error as e:
            logger.error(f"Error ejecutando INSERT: {e}")
            raise
    
    def execute_many(self, query: str, params_list: List[Dict]) -> int:
        """
        Ejecutar múltiples INSERTs de forma eficiente
        
        Args:
            query: Query SQL
            params_list: Lista de diccionarios con los parámetros
            
        Returns:
            Número de filas afectadas
        """
        if not params_list:
            logger.warning("execute_many llamado con lista de parámetros vacía")
            return 0
            
        batch_size = 1000  # Procesar por lotes para mayor rendimiento con grandes conjuntos
        total_affected = 0
        start_time = time.time()
        
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Procesar por lotes para mejorar rendimiento
                for i in range(0, len(params_list), batch_size):
                    batch = params_list[i:i + batch_size]
                    cursor.executemany(query, batch)
                    total_affected += cursor.rowcount
                
                cursor.close()
                
                # Registrar operaciones lentas
                duration = time.time() - start_time
                if duration > 5.0:  # Operaciones masivas > 5 segundos
                    logger.warning(f"INSERT múltiple lento ({duration:.2f}s): {len(params_list)} filas")
                
                return total_affected
        except Error as e:
            logger.error(f"Error ejecutando INSERT múltiple: {e}")
            logger.error(f"Query: {query}")
            logger.error(f"Filas a insertar: {len(params_list)}")
            raise
    
    def call_procedure(self, procedure_name: str, params: Optional[Tuple] = None) -> List[Tuple]:
        """
        Llamar stored procedure
        
        Args:
            procedure_name: Nombre del procedimiento
            params: Parámetros del procedimiento
            
        Returns:
            Resultados del procedimiento
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.callproc(procedure_name, params or ())
                
                results = []
                for result in cursor.stored_results():
                    results.extend(result.fetchall())
                
                cursor.close()
                return results
        except Error as e:
            logger.error(f"Error llamando procedimiento {procedure_name}: {e}")
            raise
    
    # Métodos específicos para el trading system
    
    def get_symbols(self) -> pd.DataFrame:
        """Obtener todos los símbolos configurados"""
        query = """
        SELECT id, symbol_name, display_name, deriv_symbol, 
               tick_threshold, strategy_type, is_active
        FROM symbols 
        WHERE is_active = TRUE
        """
        return self.execute_query_df(query)
    
    def get_symbol_by_name(self, symbol_name: str) -> Optional[Dict]:
        """Obtener símbolo por nombre"""
        query = "SELECT * FROM symbols WHERE symbol_name = %s AND is_active = TRUE"
        results = self.execute_query(query, (symbol_name,))
        
        if results:
            columns = ['id', 'symbol_name', 'display_name', 'deriv_symbol', 
                      'tick_size', 'tick_threshold', 'spike_pattern', 'strategy_type',
                      'session_preference', 'is_active', 'created_at', 'updated_at']
            return dict(zip(columns, results[0]))
        return None
    
    def insert_price_data(self, symbol_id: int, timestamp: datetime, 
                         open_price: float, high_price: float, low_price: float, 
                         close_price: float, volume: int = 0, tick_volume: int = 0,
                         timeframe: str = '1m', data_source: str = 'API') -> int:
        """Insertar datos de precio"""
        query = """
        INSERT INTO price_data 
        (symbol_id, timestamp, open_price, high_price, low_price, close_price, 
         volume, tick_volume, timeframe, data_source, is_complete)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
        high_price = GREATEST(high_price, VALUES(high_price)),
        low_price = LEAST(low_price, VALUES(low_price)),
        close_price = VALUES(close_price),
        volume = volume + VALUES(volume),
        tick_volume = tick_volume + VALUES(tick_volume)
        """
        
        params = (symbol_id, timestamp, round(float(open_price), 8), round(float(high_price), 8), 
                 round(float(low_price), 8), round(float(close_price), 8), int(volume), int(tick_volume), 
                 timeframe, data_source, True)
        
        return self.execute_insert(query, params)
    
    def insert_tick_data(self, symbol_id: int, timestamp: datetime,
                        price_from: float, price_to: float, tick_count: int,
                        movement_direction: str, cumulative_ticks_boom: int = 0,
                        cumulative_ticks_crash: int = 0, sequence_number: int = 0) -> int:
        """Insertar datos de tick counter"""
        query = """
        INSERT INTO tick_counter 
        (symbol_id, timestamp, price_from, price_to, tick_count, 
         price_movement, movement_direction, cumulative_ticks_boom, 
         cumulative_ticks_crash, ticks_to_threshold, sequence_number)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        price_movement = float(abs(price_to - price_from))
        
        params = (int(symbol_id), timestamp, round(float(price_from), 8), round(float(price_to), 8), int(tick_count),
                 round(price_movement, 8), movement_direction, int(cumulative_ticks_boom),
                 int(cumulative_ticks_crash), 0, int(sequence_number))  # ticks_to_threshold se calcula por trigger
        
        return self.execute_insert(query, params)
    
    def insert_technical_indicator(self, symbol_id: int, timestamp: datetime,
                                  indicator_type: str, value: float,
                                  period_used: int = 21, signal_level: str = 'NEUTRAL',
                                  session_overlap_active: bool = False,
                                  additional_params: Optional[Dict] = None) -> int:
        """Insertar indicador técnico"""
        query = """
        INSERT INTO technical_indicators 
        (symbol_id, timestamp, indicator_type, value, period_used, 
         signal_level, session_overlap_active, additional_params)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
        value = VALUES(value),
        signal_level = VALUES(signal_level),
        session_overlap_active = VALUES(session_overlap_active),
        additional_params = VALUES(additional_params)
        """
        
        params = (symbol_id, timestamp, indicator_type, round(float(value), 8), period_used,
                 signal_level, session_overlap_active, 
                 json.dumps(additional_params) if additional_params else None)
        
        return self.execute_insert(query, params)
    
    def get_dashboard_data(self) -> pd.DataFrame:
        """Obtener datos para el dashboard usando la vista optimizada"""
        query = "SELECT * FROM v_dashboard_data"
        return self.execute_query_df(query)
    
    def get_active_fvg(self) -> pd.DataFrame:
        """Obtener FVG activos para Boom 1000"""
        query = "SELECT * FROM v_active_fvg LIMIT 50"
        return self.execute_query_df(query)
    
    def get_active_imbalances(self) -> pd.DataFrame:
        """Obtener imbalances activos para Crash 500"""
        query = "SELECT * FROM v_active_imbalances LIMIT 50"
        return self.execute_query_df(query)
    
    def get_overlap_events(self, limit: int = 100) -> pd.DataFrame:
        """Obtener eventos durante overlap London-NY"""
        query = f"SELECT * FROM v_overlap_events LIMIT {limit}"
        return self.execute_query_df(query)
    
    def detect_significant_events(self, symbol_id: int) -> List[Tuple]:
        """Llamar procedimiento para detectar eventos significativos"""
        return self.call_procedure('DetectSignificantEvents', (symbol_id,))
    
    def clean_old_data(self) -> List[Tuple]:
        """Llamar procedimiento para limpiar datos antiguos"""
        return self.call_procedure('CleanOldData')
    
    def get_system_config(self, config_key: Optional[str] = None) -> pd.DataFrame:
        """Obtener configuración del sistema"""
        if config_key:
            query = "SELECT * FROM system_config WHERE config_key = %s"
            return self.execute_query_df(query, (config_key,))
        else:
            query = "SELECT * FROM system_config ORDER BY config_key"
            return self.execute_query_df(query)
    
    def update_system_config(self, config_key: str, config_value: str) -> int:
        """Actualizar configuración del sistema"""
        query = """
        UPDATE system_config 
        SET config_value = %s, updated_at = CURRENT_TIMESTAMP
        WHERE config_key = %s
        """
        return self.execute_insert(query, (config_value, config_key))
    
    def health_check(self) -> Dict[str, Any]:
        """Verificar salud de la conexión y base de datos"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Verificar conexión
                cursor.execute("SELECT 1")
                cursor.fetchone()
                
                # Obtener estadísticas
                cursor.execute("""
                    SELECT 
                        (SELECT COUNT(*) FROM symbols WHERE is_active = TRUE) as active_symbols,
                        (SELECT COUNT(*) FROM price_data WHERE DATE(timestamp) = CURDATE()) as today_price_records,
                        (SELECT COUNT(*) FROM tick_counter WHERE DATE(timestamp) = CURDATE()) as today_tick_records,
                        (SELECT COUNT(*) FROM significant_events WHERE DATE(timestamp) = CURDATE()) as today_events
                """)
                
                stats = cursor.fetchone()
                cursor.close()
                
                return {
                    'status': 'healthy',
                    'database': self.config['database'],
                    'pool_size': self.pool_config['pool_size'],
                    'active_symbols': stats[0],
                    'today_price_records': stats[1],
                    'today_tick_records': stats[2],
                    'today_events': stats[3],
                    'timestamp': datetime.now(timezone.utc).isoformat()
                }
                
        except Error as e:
            logger.error(f"Health check falló: {e}")
            return {
                'status': 'unhealthy',
                'error': str(e),
                'timestamp': datetime.now(timezone.utc).isoformat()
            }
    
    def close_pool(self):
        """Cerrar el pool de conexiones"""
        if self.connection_pool:
            logger.info("Cerrando pool de conexiones MySQL")
            # No hay método directo para cerrar el pool en mysql-connector-python
            # Se cierra automáticamente cuando se destruye el objeto