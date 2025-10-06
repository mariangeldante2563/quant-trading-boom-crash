"""
Módulo principal de integración del sistema de trading cuantitativo
Conecta la base de datos MySQL con los componentes del sistema
"""

import sys
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Dict, Any, List
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Agregar el directorio raíz al path si es necesario
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

try:
    from config import (
        DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, DB_CHARSET,
        BOOM_INDEX, CRASH_INDEX, BOOM_TICK_THRESHOLD, CRASH_TICK_THRESHOLD,
        RSI_PERIOD, RSI_OVERSOLD, RSI_OVERBOUGHT, ATR_PERIOD,
        LONDON_NY_OVERLAP_START, LONDON_NY_OVERLAP_END
    )
    from src.data.mysql_connector import MySQLConnector
    from src.data.tick_counter_advanced import TickCounter
    from src.models.database_models import (
        Symbol, PriceData, TickCounter as TickCounterModel, TechnicalIndicator, 
        DashboardData, SignificantEvent, TradingSignal,
        MovementDirection, SignalType, StrategyType, EventType
    )
except ImportError as e:
    logger.error(f"Error importando módulos: {e}")
    raise

class TradingSystemManager:
    """
    Gestor principal del sistema de trading cuantitativo
    Centraliza todas las operaciones de base de datos y lógica de negocio
    """
    
    def __init__(self, pool_size: int = 10):
        """
        Inicializar el gestor del sistema
        
        Args:
            pool_size: Tamaño del pool de conexiones MySQL
        """
        self.db = None
        self.symbols_cache: Dict[str, Symbol] = {}
        self.system_config: Dict[str, Any] = {}
        self.pool_size = pool_size
        self._initialize_database()
        self._load_symbols()
        self._load_system_config()
        
        # Obtener valores de configuración
        boom_threshold = 1000  # Valor predeterminado
        crash_threshold = 500  # Valor predeterminado
        
        # Si están definidos en la configuración, usar esos valores
        if hasattr(sys.modules['config'], 'BOOM_TICK_THRESHOLD'):
            boom_threshold = sys.modules['config'].BOOM_TICK_THRESHOLD
        if hasattr(sys.modules['config'], 'CRASH_TICK_THRESHOLD'):
            crash_threshold = sys.modules['config'].CRASH_TICK_THRESHOLD
            
        # Inicializar contador de ticks
        self.tick_counter = TickCounter(
            db_connector=self.db,
            boom_threshold=boom_threshold,
            crash_threshold=crash_threshold
        )
    
    def _initialize_database(self):
        """Inicializar conexión a la base de datos"""
        try:
            self.db = MySQLConnector(
                host=DB_HOST,
                port=DB_PORT,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME,
                charset=DB_CHARSET,
                pool_size=self.pool_size
            )
            logger.info("Sistema de trading inicializado exitosamente")
        except Exception as e:
            logger.error(f"Error inicializando base de datos: {e}")
            raise
    
    def _load_symbols(self):
        """Cargar símbolos en caché"""
        try:
            symbols_df = self.db.get_symbols()
            for _, row in symbols_df.iterrows():
                symbol = Symbol.from_dict(row.to_dict())
                self.symbols_cache[symbol.symbol_name] = symbol
            
            logger.info(f"Símbolos cargados: {list(self.symbols_cache.keys())}")
        except Exception as e:
            logger.error(f"Error cargando símbolos: {e}")
    
    def _load_system_config(self):
        """Cargar configuración del sistema"""
        try:
            config_df = self.db.get_system_config()
            for _, row in config_df.iterrows():
                key = row['config_key']
                value = row['config_value']
                config_type = row['config_type']
                
                # Convertir según el tipo
                if config_type == 'INT':
                    value = int(value)
                elif config_type == 'FLOAT':
                    value = float(value)
                elif config_type == 'BOOLEAN':
                    value = value.lower() == 'true'
                
                self.system_config[key] = value
            
            logger.info(f"Configuración del sistema cargada: {len(self.system_config)} parámetros")
        except Exception as e:
            logger.error(f"Error cargando configuración: {e}")
    
    def get_symbol(self, symbol_name: str) -> Optional[Symbol]:
        """Obtener símbolo por nombre"""
        return self.symbols_cache.get(symbol_name)
    
    def get_boom_symbol(self) -> Optional[Symbol]:
        """Obtener símbolo Boom 1000"""
        return self.get_symbol(BOOM_INDEX)
    
    def get_crash_symbol(self) -> Optional[Symbol]:
        """Obtener símbolo Crash 500"""
        return self.get_symbol(CRASH_INDEX)
    
    def add_price_data(self, symbol_name: str, timestamp: datetime,
                      open_price: float, high_price: float, low_price: float,
                      close_price: float, volume: int = 0, tick_volume: int = 0,
                      timeframe: str = '1m') -> Optional[int]:
        """
        Agregar datos de precio para un símbolo
        
        Returns:
            ID del registro insertado o None si hubo error
        """
        symbol = self.get_symbol(symbol_name)
        if not symbol:
            logger.error(f"Símbolo {symbol_name} no encontrado")
            return None
        
        try:
            record_id = self.db.insert_price_data(
                symbol_id=symbol.id,
                timestamp=timestamp,
                open_price=open_price,
                high_price=high_price,
                low_price=low_price,
                close_price=close_price,
                volume=volume,
                tick_volume=tick_volume,
                timeframe=timeframe
            )
            
            logger.debug(f"Datos de precio agregados para {symbol_name}: ID {record_id}")
            return record_id
            
        except Exception as e:
            logger.error(f"Error agregando datos de precio para {symbol_name}: {e}")
            return None
    
    def add_tick_data(self, symbol_name: str, timestamp: datetime,
                     price_from: float, price_to: float, tick_count: int,
                     cumulative_ticks: int, sequence_number: int = 0) -> Optional[int]:
        """
        Agregar datos de tick para un símbolo
        
        Returns:
            ID del registro insertado o None si hubo error
        """
        symbol = self.get_symbol(symbol_name)
        if not symbol:
            logger.error(f"Símbolo {symbol_name} no encontrado")
            return None
        
        # Determinar dirección del movimiento
        if price_to > price_from:
            direction = MovementDirection.UP.value
        elif price_to < price_from:
            direction = MovementDirection.DOWN.value
        else:
            direction = MovementDirection.NEUTRAL.value
        
        try:
            # Determinar contadores según el símbolo
            boom_ticks = cumulative_ticks if symbol_name == BOOM_INDEX else 0
            crash_ticks = cumulative_ticks if symbol_name == CRASH_INDEX else 0
            
            record_id = self.db.insert_tick_data(
                symbol_id=symbol.id,
                timestamp=timestamp,
                price_from=price_from,
                price_to=price_to,
                tick_count=tick_count,
                movement_direction=direction,
                cumulative_ticks_boom=boom_ticks,
                cumulative_ticks_crash=crash_ticks,
                sequence_number=sequence_number
            )
            
            logger.debug(f"Datos de tick agregados para {symbol_name}: ID {record_id}")
            return record_id
            
        except Exception as e:
            logger.error(f"Error agregando datos de tick para {symbol_name}: {e}")
            return None
    
    def add_technical_indicator(self, symbol_name: str, timestamp: datetime,
                               indicator_type: str, value: float,
                               signal_level: str = 'NEUTRAL',
                               additional_params: Optional[Dict] = None) -> Optional[int]:
        """
        Agregar indicador técnico para un símbolo
        """
        symbol = self.get_symbol(symbol_name)
        if not symbol:
            logger.error(f"Símbolo {symbol_name} no encontrado")
            return None
        
        try:
            # Determinar si es horario de overlap
            current_time = timestamp.time()
            overlap_start = datetime.strptime(LONDON_NY_OVERLAP_START, '%H:%M').time()
            overlap_end = datetime.strptime(LONDON_NY_OVERLAP_END, '%H:%M').time()
            session_overlap_active = overlap_start <= current_time <= overlap_end
            
            # Obtener período según el tipo de indicador
            period_map = {
                'RSI': self.system_config.get('RSI_PERIOD', RSI_PERIOD),
                'ATR': self.system_config.get('ATR_PERIOD', ATR_PERIOD),
                'CMF': self.system_config.get('CMF_PERIOD', 20)
            }
            period_used = period_map.get(indicator_type, 21)
            
            record_id = self.db.insert_technical_indicator(
                symbol_id=symbol.id,
                timestamp=timestamp,
                indicator_type=indicator_type,
                value=value,
                period_used=period_used,
                signal_level=signal_level,
                session_overlap_active=session_overlap_active,
                additional_params=additional_params
            )
            
            logger.debug(f"Indicador {indicator_type} agregado para {symbol_name}: ID {record_id}")
            return record_id
            
        except Exception as e:
            logger.error(f"Error agregando indicador {indicator_type} para {symbol_name}: {e}")
            return None
    
    def detect_significant_events(self, symbol_name: str) -> bool:
        """
        Detectar eventos significativos para un símbolo
        """
        symbol = self.get_symbol(symbol_name)
        if not symbol:
            logger.error(f"Símbolo {symbol_name} no encontrado")
            return False
        
        try:
            self.db.detect_significant_events(symbol.id)
            logger.info(f"Detección de eventos ejecutada para {symbol_name}")
            return True
        except Exception as e:
            logger.error(f"Error detectando eventos para {symbol_name}: {e}")
            return False
    
    def get_dashboard_data(self) -> List[DashboardData]:
        """
        Obtener datos para el dashboard
        """
        try:
            df = self.db.get_dashboard_data()
            dashboard_items = []
            
            for _, row in df.iterrows():
                dashboard_data = DashboardData.from_dict(row.to_dict())
                dashboard_items.append(dashboard_data)
            
            return dashboard_items
            
        except Exception as e:
            logger.error(f"Error obteniendo datos del dashboard: {e}")
            return []
    
    def get_active_fvg(self) -> List[Dict[str, Any]]:
        """Obtener FVG activos para Boom 1000"""
        try:
            df = self.db.get_active_fvg()
            return df.to_dict('records')
        except Exception as e:
            logger.error(f"Error obteniendo FVG activos: {e}")
            return []
    
    def get_active_imbalances(self) -> List[Dict[str, Any]]:
        """Obtener imbalances activos para Crash 500"""
        try:
            df = self.db.get_active_imbalances()
            return df.to_dict('records')
        except Exception as e:
            logger.error(f"Error obteniendo imbalances activos: {e}")
            return []
    
    def get_overlap_events(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Obtener eventos durante overlap London-NY"""
        try:
            df = self.db.get_overlap_events(limit)
            return df.to_dict('records')
        except Exception as e:
            logger.error(f"Error obteniendo eventos de overlap: {e}")
            return []
    
    def is_session_overlap_active(self, timestamp: Optional[datetime] = None) -> bool:
        """
        Verificar si es horario de overlap London-NY
        """
        if not timestamp:
            timestamp = datetime.now(timezone.utc)
        
        current_time = timestamp.time()
        overlap_start = datetime.strptime(LONDON_NY_OVERLAP_START, '%H:%M').time()
        overlap_end = datetime.strptime(LONDON_NY_OVERLAP_END, '%H:%M').time()
        
        return overlap_start <= current_time <= overlap_end
    
    def should_process_symbol(self, symbol_name: str) -> bool:
        """
        Determinar si se debe procesar un símbolo según preferencias de sesión
        """
        symbol = self.get_symbol(symbol_name)
        if not symbol:
            return False
        
        if symbol.session_preference == 'LONDON_NY_OVERLAP':
            return self.is_session_overlap_active()
        
        return True  # ALL_SESSIONS
    
    def get_tick_threshold(self, symbol_name: str) -> int:
        """Obtener umbral de ticks para un símbolo"""
        if symbol_name == BOOM_INDEX:
            return self.system_config.get('BOOM_TICK_THRESHOLD', BOOM_TICK_THRESHOLD)
        elif symbol_name == CRASH_INDEX:
            return self.system_config.get('CRASH_TICK_THRESHOLD', CRASH_TICK_THRESHOLD)
        
        symbol = self.get_symbol(symbol_name)
        return symbol.tick_threshold if symbol else 1000
    
    def health_check(self) -> Dict[str, Any]:
        """Verificar salud del sistema"""
        try:
            db_health = self.db.health_check()
            
            system_health = {
                **db_health,
                'symbols_loaded': len(self.symbols_cache),
                'config_loaded': len(self.system_config),
                'boom_symbol_active': BOOM_INDEX in self.symbols_cache,
                'crash_symbol_active': CRASH_INDEX in self.symbols_cache,
                'session_overlap_active': self.is_session_overlap_active()
            }
            
            return system_health
            
        except Exception as e:
            logger.error(f"Error en health check del sistema: {e}")
            return {
                'status': 'unhealthy',
                'error': str(e),
                'timestamp': datetime.now(timezone.utc).isoformat()
            }
    
    def cleanup_old_data(self) -> bool:
        """Limpiar datos antiguos"""
        try:
            self.db.clean_old_data()
            logger.info("Limpieza de datos antiguos completada")
            return True
        except Exception as e:
            logger.error(f"Error limpiando datos antiguos: {e}")
            return False
    
    def close(self):
        """Cerrar conexiones del sistema"""
        if self.db:
            self.db.close_pool()
            logger.info("Sistema de trading cerrado")

# Instancia global del gestor (singleton pattern)
_trading_system_instance: Optional[TradingSystemManager] = None

def get_trading_system(pool_size: int = 10) -> TradingSystemManager:
    """
    Obtener instancia global del sistema de trading (singleton)
    
    Args:
        pool_size: Tamaño del pool de conexiones (solo para primera inicialización)
        
    Returns:
        Instancia del TradingSystemManager
    """
    global _trading_system_instance
    
    if _trading_system_instance is None:
        _trading_system_instance = TradingSystemManager(pool_size=pool_size)
    
    return _trading_system_instance

def close_trading_system():
    """Cerrar la instancia global del sistema de trading"""
    global _trading_system_instance
    
    if _trading_system_instance is not None:
        _trading_system_instance.close()
        _trading_system_instance = None