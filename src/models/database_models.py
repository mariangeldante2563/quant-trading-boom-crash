"""
Modelos de datos para el sistema de trading cuantitativo
Clases que representan las entidades principales de la base de datos
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, List, Any
from enum import Enum
import json

class StrategyType(Enum):
    """Tipos de estrategia de trading"""
    FVG_ALCISTA = "FVG_ALCISTA"
    IMBALANCE_BAJISTA = "IMBALANCE_BAJISTA"

class SignalType(Enum):
    """Tipos de señales de trading"""
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"

class MovementDirection(Enum):
    """Dirección del movimiento de precio"""
    UP = "UP"
    DOWN = "DOWN"
    NEUTRAL = "NEUTRAL"

class EventType(Enum):
    """Tipos de eventos significativos"""
    BOOM_SPIKE = "BOOM_SPIKE"
    CRASH_DROP = "CRASH_DROP"
    VOLUME_SPIKE = "VOLUME_SPIKE"
    STRONG_CANDLE = "STRONG_CANDLE"
    FVG_CREATED = "FVG_CREATED"
    IMBALANCE_CREATED = "IMBALANCE_CREATED"

@dataclass
class Symbol:
    """Modelo para la tabla symbols"""
    id: Optional[int] = None
    symbol_name: str = ""
    display_name: str = ""
    deriv_symbol: str = ""
    tick_size: float = 0.01
    tick_threshold: int = 1000
    spike_pattern: str = ""
    strategy_type: StrategyType = StrategyType.FVG_ALCISTA
    session_preference: str = "LONDON_NY_OVERLAP"
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Symbol':
        """Crear instancia desde diccionario"""
        return cls(
            id=data.get('id'),
            symbol_name=data.get('symbol_name', ''),
            display_name=data.get('display_name', ''),
            deriv_symbol=data.get('deriv_symbol', ''),
            tick_size=float(data.get('tick_size', 0.01)),
            tick_threshold=int(data.get('tick_threshold', 1000)),
            spike_pattern=data.get('spike_pattern', ''),
            strategy_type=StrategyType(data.get('strategy_type', 'FVG_ALCISTA')),
            session_preference=data.get('session_preference', 'LONDON_NY_OVERLAP'),
            is_active=bool(data.get('is_active', True)),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )

@dataclass
class PriceData:
    """Modelo para la tabla price_data"""
    id: Optional[int] = None
    symbol_id: int = 0
    deriv_quote_id: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.utcnow)
    open_price: float = 0.0
    high_price: float = 0.0
    low_price: float = 0.0
    close_price: float = 0.0
    volume: int = 0
    tick_volume: int = 0
    tick_count_current: int = 0
    spread: float = 0.0
    timeframe: str = "1m"
    data_source: str = "STREAMING"
    is_complete: bool = False
    created_at: Optional[datetime] = None
    
    def to_ohlc_dict(self) -> Dict[str, Any]:
        """Convertir a diccionario OHLC"""
        return {
            'timestamp': self.timestamp,
            'open': self.open_price,
            'high': self.high_price,
            'low': self.low_price,
            'close': self.close_price,
            'volume': self.volume,
            'tick_volume': self.tick_volume
        }

@dataclass
class TickCounter:
    """Modelo para la tabla tick_counter"""
    id: Optional[int] = None
    symbol_id: int = 0
    timestamp: datetime = field(default_factory=datetime.utcnow)
    price_from: float = 0.0
    price_to: float = 0.0
    tick_count: int = 0
    price_movement: float = 0.0
    movement_direction: MovementDirection = MovementDirection.NEUTRAL
    is_significant_event: bool = False
    cumulative_ticks_boom: int = 0
    cumulative_ticks_crash: int = 0
    ticks_to_threshold: int = 0
    sequence_number: int = 0
    created_at: Optional[datetime] = None
    
    def __post_init__(self):
        """Calcular price_movement automáticamente"""
        if self.price_movement == 0.0:
            self.price_movement = abs(self.price_to - self.price_from)

@dataclass
class TechnicalIndicator:
    """Modelo para la tabla technical_indicators"""
    id: Optional[int] = None
    symbol_id: int = 0
    timestamp: datetime = field(default_factory=datetime.utcnow)
    indicator_type: str = ""
    value: float = 0.0
    period_used: int = 21
    rsi_oversold_level: float = 10.0
    rsi_overbought_level: float = 80.0
    additional_params: Optional[Dict[str, Any]] = None
    signal_level: str = "NEUTRAL"
    session_overlap_active: bool = False
    created_at: Optional[datetime] = None
    
    def get_additional_params(self) -> Dict[str, Any]:
        """Obtener parámetros adicionales como diccionario"""
        if isinstance(self.additional_params, str):
            try:
                return json.loads(self.additional_params)
            except json.JSONDecodeError:
                return {}
        return self.additional_params or {}
    
    def set_additional_params(self, params: Dict[str, Any]):
        """Establecer parámetros adicionales"""
        self.additional_params = params

@dataclass
class FVGAnalysis:
    """Modelo para la tabla fvg_analysis"""
    id: Optional[int] = None
    symbol_id: int = 0
    timestamp: datetime = field(default_factory=datetime.utcnow)
    fvg_type: str = "ALCISTA"
    gap_start_price: float = 0.0
    gap_end_price: float = 0.0
    gap_size: float = 0.0
    is_filled: bool = False
    fill_timestamp: Optional[datetime] = None
    fill_price: Optional[float] = None
    strength: str = "MEDIUM"
    timeframe: str = "5m"
    created_at: Optional[datetime] = None
    
    def __post_init__(self):
        """Calcular gap_size automáticamente"""
        if self.gap_size == 0.0:
            self.gap_size = abs(self.gap_end_price - self.gap_start_price)

@dataclass
class ImbalanceAnalysis:
    """Modelo para la tabla imbalance_analysis"""
    id: Optional[int] = None
    symbol_id: int = 0
    timestamp: datetime = field(default_factory=datetime.utcnow)
    imbalance_type: str = "BAJISTA"
    imbalance_start_price: float = 0.0
    imbalance_end_price: float = 0.0
    imbalance_size: float = 0.0
    volume_at_creation: int = 0
    is_mitigated: bool = False
    mitigation_timestamp: Optional[datetime] = None
    mitigation_price: Optional[float] = None
    strength: str = "MEDIUM"
    timeframe: str = "5m"
    created_at: Optional[datetime] = None
    
    def __post_init__(self):
        """Calcular imbalance_size automáticamente"""
        if self.imbalance_size == 0.0:
            self.imbalance_size = abs(self.imbalance_end_price - self.imbalance_start_price)

@dataclass
class SignificantEvent:
    """Modelo para la tabla significant_events"""
    id: Optional[int] = None
    symbol_id: int = 0
    event_type: EventType = EventType.BOOM_SPIKE
    timestamp: datetime = field(default_factory=datetime.utcnow)
    price: float = 0.0
    magnitude: float = 0.0
    tick_count_at_event: int = 0
    cumulative_ticks_at_event: int = 0
    price_before: Optional[float] = None
    price_after: Optional[float] = None
    volume_at_event: int = 0
    tick_volume_at_event: int = 0
    duration_seconds: int = 0
    session_overlap_active: bool = False
    fvg_id: Optional[int] = None
    imbalance_id: Optional[int] = None
    notes: Optional[str] = None
    created_at: Optional[datetime] = None

@dataclass
class TradingSignal:
    """Modelo para la tabla trading_signals"""
    id: Optional[int] = None
    symbol_id: int = 0
    timestamp: datetime = field(default_factory=datetime.utcnow)
    signal_type: SignalType = SignalType.BUY
    signal_source: str = "COMBINED"
    strategy_type: StrategyType = StrategyType.FVG_ALCISTA
    strength: float = 0.0
    entry_price: float = 0.0
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    risk_reward_ratio: Optional[float] = None
    tick_count_at_signal: int = 0
    session_overlap_active: bool = False
    fvg_id: Optional[int] = None
    imbalance_id: Optional[int] = None
    proxy_execution: bool = False
    notes: Optional[str] = None
    is_active: bool = True
    executed_at: Optional[datetime] = None
    result: Optional[str] = None
    created_at: Optional[datetime] = None

@dataclass
class DashboardData:
    """Modelo para la vista v_dashboard_data"""
    symbol_name: str = ""
    display_name: str = ""
    strategy_type: str = ""
    timestamp: Optional[datetime] = None
    close_price: Optional[float] = None
    tick_volume: Optional[int] = None
    timeframe: Optional[str] = None
    cumulative_ticks_boom: Optional[int] = None
    cumulative_ticks_crash: Optional[int] = None
    ticks_to_threshold: Optional[int] = None
    is_significant_event: Optional[bool] = None
    rsi_value: Optional[float] = None
    rsi_signal: Optional[str] = None
    atr_value: Optional[float] = None
    cmf_value: Optional[float] = None
    liquidity_score: Optional[float] = None
    session_overlap_active: Optional[bool] = None
    detailed_liquidity: Optional[float] = None
    last_event_type: Optional[str] = None
    last_event_magnitude: Optional[float] = None
    ai_confidence: Optional[float] = None
    current_signal: Optional[str] = None
    signal_strategy: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DashboardData':
        """Crear instancia desde diccionario"""
        return cls(**data)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convertir a diccionario"""
        return {
            'symbol_name': self.symbol_name,
            'display_name': self.display_name,
            'strategy_type': self.strategy_type,
            'timestamp': self.timestamp,
            'close_price': self.close_price,
            'tick_volume': self.tick_volume,
            'timeframe': self.timeframe,
            'cumulative_ticks_boom': self.cumulative_ticks_boom,
            'cumulative_ticks_crash': self.cumulative_ticks_crash,
            'ticks_to_threshold': self.ticks_to_threshold,
            'is_significant_event': self.is_significant_event,
            'rsi_value': self.rsi_value,
            'rsi_signal': self.rsi_signal,
            'atr_value': self.atr_value,
            'cmf_value': self.cmf_value,
            'liquidity_score': self.liquidity_score,
            'session_overlap_active': self.session_overlap_active,
            'detailed_liquidity': self.detailed_liquidity,
            'last_event_type': self.last_event_type,
            'last_event_magnitude': self.last_event_magnitude,
            'ai_confidence': self.ai_confidence,
            'current_signal': self.current_signal,
            'signal_strategy': self.signal_strategy
        }

class DatabaseModels:
    """Clase contenedora para todos los modelos"""
    
    @staticmethod
    def get_all_models() -> Dict[str, type]:
        """Obtener todos los modelos disponibles"""
        return {
            'Symbol': Symbol,
            'PriceData': PriceData,
            'TickCounter': TickCounter,
            'TechnicalIndicator': TechnicalIndicator,
            'FVGAnalysis': FVGAnalysis,
            'ImbalanceAnalysis': ImbalanceAnalysis,
            'SignificantEvent': SignificantEvent,
            'TradingSignal': TradingSignal,
            'DashboardData': DashboardData
        }
    
    @staticmethod
    def get_model_by_name(name: str) -> Optional[type]:
        """Obtener modelo por nombre"""
        models = DatabaseModels.get_all_models()
        return models.get(name)