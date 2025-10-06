-- =====================================================================
-- SISTEMA DE TRADING CUANTITATIVO OPTIMIZADO - BASE DE DATOS MYSQL
-- Diseñado para Boom 1000 y Crash 500 - API Deriv
-- Incluye: FVG, Imbalances, Liquidez, Proxy, Streaming, Patrones
-- =====================================================================

-- Crear base de datos
CREATE DATABASE IF NOT EXISTS quant_trading_deriv 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE quant_trading_deriv;

-- =====================================================================
-- TABLA: SIMBOLOS OPTIMIZADA (Boom 1000 y Crash 500)
-- =====================================================================
CREATE TABLE symbols (
    id INT PRIMARY KEY AUTO_INCREMENT,
    symbol_name VARCHAR(50) NOT NULL UNIQUE,
    display_name VARCHAR(100) NOT NULL,
    deriv_symbol VARCHAR(50) NOT NULL COMMENT 'Nombre en API Deriv',
    tick_size DECIMAL(10,8) NOT NULL DEFAULT 0.01,
    tick_threshold INT NOT NULL COMMENT 'Ticks para evento significativo',
    spike_pattern VARCHAR(20) NOT NULL COMMENT 'BOOM_SPIKE o CRASH_DROP',
    strategy_type ENUM('FVG_ALCISTA', 'IMBALANCE_BAJISTA') NOT NULL,
    session_preference ENUM('LONDON_NY_OVERLAP', 'ALL_SESSIONS') DEFAULT 'LONDON_NY_OVERLAP',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Insertar símbolos con configuración específica
INSERT INTO symbols (symbol_name, display_name, deriv_symbol, tick_size, tick_threshold, spike_pattern, strategy_type) VALUES
('BOOM1000', 'Boom 1000 Index', 'BOOM1000', 0.01, 1000, 'BOOM_SPIKE', 'FVG_ALCISTA'),
('CRASH500', 'Crash 500 Index', 'CRASH500', 0.01, 500, 'CRASH_DROP', 'IMBALANCE_BAJISTA');

-- =====================================================================
-- TABLA: DATOS API DERIV (Streaming en tiempo real)
-- =====================================================================
CREATE TABLE deriv_api_data (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    symbol_id INT NOT NULL,
    quote_id VARCHAR(100) NOT NULL COMMENT 'ID único de quote Deriv',
    epoch BIGINT NOT NULL COMMENT 'Timestamp epoch Deriv',
    subscription_id VARCHAR(100) COMMENT 'ID de suscripción streaming',
    timestamp TIMESTAMP(3) NOT NULL,
    bid DECIMAL(12,8) NOT NULL,
    ask DECIMAL(12,8) NOT NULL,
    spot DECIMAL(12,8) NOT NULL COMMENT 'Precio spot',
    pip_size DECIMAL(10,8) NOT NULL,
    spread DECIMAL(8,5) NOT NULL,
    data_type ENUM('TICK', 'OHLC', 'CANDLE') DEFAULT 'TICK',
    is_streaming BOOLEAN DEFAULT TRUE,
    latency_ms INT DEFAULT 0 COMMENT 'Latencia de red',
    created_at TIMESTAMP(3) DEFAULT CURRENT_TIMESTAMP(3),
    
    FOREIGN KEY (symbol_id) REFERENCES symbols(id),
    INDEX idx_symbol_epoch (symbol_id, epoch),
    INDEX idx_streaming (is_streaming, timestamp),
    INDEX idx_quote_id (quote_id),
    UNIQUE KEY unique_symbol_epoch (symbol_id, epoch)
) ENGINE=InnoDB ROW_FORMAT=COMPRESSED;

-- =====================================================================
-- TABLA: PRECIOS OHLCV OPTIMIZADA PARA ALTA FRECUENCIA
-- =====================================================================
CREATE TABLE price_data (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    symbol_id INT NOT NULL,
    deriv_quote_id VARCHAR(100),
    timestamp TIMESTAMP(3) NOT NULL,
    open_price DECIMAL(12,8) NOT NULL,
    high_price DECIMAL(12,8) NOT NULL,
    low_price DECIMAL(12,8) NOT NULL,
    close_price DECIMAL(12,8) NOT NULL,
    volume BIGINT DEFAULT 0,
    tick_volume INT DEFAULT 0,
    tick_count_current INT DEFAULT 0 COMMENT 'Ticks en este período',
    spread DECIMAL(8,5) DEFAULT 0,
    timeframe ENUM('1m', '5m', '15m', '1h', '4h', '1d') DEFAULT '1m',
    data_source ENUM('API', 'HISTORICAL', 'REALTIME', 'STREAMING') DEFAULT 'API',
    is_complete BOOLEAN DEFAULT FALSE COMMENT 'Indica si la vela está cerrada',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (symbol_id) REFERENCES symbols(id),
    INDEX idx_symbol_timestamp_tf (symbol_id, timestamp, timeframe),
    INDEX idx_timestamp (timestamp),
    INDEX idx_streaming_complete (is_complete, timestamp),
    UNIQUE KEY unique_symbol_timestamp_tf (symbol_id, timestamp, timeframe)
) ENGINE=InnoDB ROW_FORMAT=COMPRESSED;

-- =====================================================================
-- TABLA: CONTEO DE TICKS MEJORADO
-- =====================================================================
CREATE TABLE tick_counter (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    symbol_id INT NOT NULL,
    timestamp TIMESTAMP(3) NOT NULL,
    price_from DECIMAL(12,8) NOT NULL,
    price_to DECIMAL(12,8) NOT NULL,
    tick_count INT NOT NULL,
    price_movement DECIMAL(12,8) NOT NULL COMMENT 'Diferencia absoluta de precio',
    movement_direction ENUM('UP', 'DOWN', 'NEUTRAL') NOT NULL,
    is_significant_event BOOLEAN DEFAULT FALSE,
    cumulative_ticks_boom INT DEFAULT 0 COMMENT 'Contador acumulativo Boom 1000',
    cumulative_ticks_crash INT DEFAULT 0 COMMENT 'Contador acumulativo Crash 500',
    ticks_to_threshold INT NOT NULL COMMENT 'Ticks restantes para evento',
    sequence_number BIGINT NOT NULL COMMENT 'Número de secuencia para evitar pérdidas',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (symbol_id) REFERENCES symbols(id),
    INDEX idx_symbol_timestamp (symbol_id, timestamp),
    INDEX idx_significant_events (symbol_id, is_significant_event),
    INDEX idx_cumulative_boom (symbol_id, cumulative_ticks_boom),
    INDEX idx_cumulative_crash (symbol_id, cumulative_ticks_crash),
    INDEX idx_sequence (sequence_number)
) ENGINE=InnoDB;

-- =====================================================================
-- TABLA: LIQUIDEZ ESPECÍFICA
-- =====================================================================
CREATE TABLE liquidity_metrics (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    symbol_id INT NOT NULL,
    timestamp TIMESTAMP(3) NOT NULL,
    bid_depth DECIMAL(15,8) NOT NULL COMMENT 'Profundidad bid',
    ask_depth DECIMAL(15,8) NOT NULL COMMENT 'Profundidad ask',
    spread_percentage DECIMAL(8,4) NOT NULL,
    liquidity_score DECIMAL(8,4) NOT NULL COMMENT 'Score 0-100',
    market_impact DECIMAL(8,4) DEFAULT 0 COMMENT 'Impacto estimado',
    is_high_liquidity BOOLEAN DEFAULT FALSE,
    session_id INT COMMENT 'Referencia a sesión activa',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (symbol_id) REFERENCES symbols(id),
    INDEX idx_symbol_timestamp (symbol_id, timestamp),
    INDEX idx_liquidity_score (liquidity_score DESC),
    INDEX idx_high_liquidity (is_high_liquidity, timestamp)
);

-- =====================================================================
-- TABLA: FVG (FAIR VALUE GAP) PARA BOOM 1000
-- =====================================================================
CREATE TABLE fvg_analysis (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    symbol_id INT NOT NULL,
    timestamp TIMESTAMP(3) NOT NULL,
    fvg_type ENUM('ALCISTA', 'BAJISTA') NOT NULL,
    gap_start_price DECIMAL(12,8) NOT NULL,
    gap_end_price DECIMAL(12,8) NOT NULL,
    gap_size DECIMAL(12,8) NOT NULL,
    is_filled BOOLEAN DEFAULT FALSE,
    fill_timestamp TIMESTAMP(3) NULL,
    fill_price DECIMAL(12,8) NULL,
    strength ENUM('WEAK', 'MEDIUM', 'STRONG') DEFAULT 'MEDIUM',
    timeframe ENUM('1m', '5m', '15m', '1h') DEFAULT '5m',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (symbol_id) REFERENCES symbols(id),
    INDEX idx_symbol_type_timestamp (symbol_id, fvg_type, timestamp),
    INDEX idx_unfilled_gaps (is_filled, timestamp),
    INDEX idx_strength (strength, timestamp)
);

-- =====================================================================
-- TABLA: IMBALANCES PARA CRASH 500
-- =====================================================================
CREATE TABLE imbalance_analysis (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    symbol_id INT NOT NULL,
    timestamp TIMESTAMP(3) NOT NULL,
    imbalance_type ENUM('BAJISTA', 'ALCISTA') NOT NULL,
    imbalance_start_price DECIMAL(12,8) NOT NULL,
    imbalance_end_price DECIMAL(12,8) NOT NULL,
    imbalance_size DECIMAL(12,8) NOT NULL,
    volume_at_creation BIGINT DEFAULT 0,
    is_mitigated BOOLEAN DEFAULT FALSE,
    mitigation_timestamp TIMESTAMP(3) NULL,
    mitigation_price DECIMAL(12,8) NULL,
    strength ENUM('WEAK', 'MEDIUM', 'STRONG') DEFAULT 'MEDIUM',
    timeframe ENUM('1m', '5m', '15m', '1h') DEFAULT '5m',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (symbol_id) REFERENCES symbols(id),
    INDEX idx_symbol_type_timestamp (symbol_id, imbalance_type, timestamp),
    INDEX idx_unmitigated (is_mitigated, timestamp),
    INDEX idx_strength (strength, timestamp)
);

-- =====================================================================
-- TABLA: SESIONES DE TRADING OPTIMIZADA (8-12 GMT OVERLAP)
-- =====================================================================
CREATE TABLE trading_sessions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    session_name VARCHAR(50) NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    timezone VARCHAR(50) DEFAULT 'GMT',
    is_overlap BOOLEAN DEFAULT FALSE,
    is_high_liquidity BOOLEAN DEFAULT FALSE,
    session_priority INT DEFAULT 1 COMMENT '1=Highest priority',
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insertar sesiones optimizadas con overlap específico
INSERT INTO trading_sessions (session_name, start_time, end_time, timezone, is_overlap, is_high_liquidity, session_priority, description) VALUES
('London Session', '08:00:00', '17:00:00', 'GMT', FALSE, TRUE, 2, 'Sesión de Londres'),
('New York Session', '13:00:00', '22:00:00', 'GMT', FALSE, TRUE, 2, 'Sesión de Nueva York'),
('London-NY Overlap', '08:00:00', '12:00:00', 'GMT', TRUE, TRUE, 1, 'Solapamiento London-NY (8-12 GMT) - MÁXIMA LIQUIDEZ'),
('Asian Session', '00:00:00', '09:00:00', 'GMT', FALSE, FALSE, 3, 'Sesión Asiática - Baja liquidez');

-- =====================================================================
-- TABLA: CONFIGURACIÓN POR SÍMBOLO
-- =====================================================================
CREATE TABLE symbol_config (
    id INT PRIMARY KEY AUTO_INCREMENT,
    symbol_id INT NOT NULL,
    config_key VARCHAR(100) NOT NULL,
    config_value TEXT NOT NULL,
    config_type ENUM('STRING', 'INT', 'FLOAT', 'BOOLEAN', 'JSON') DEFAULT 'STRING',
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (symbol_id) REFERENCES symbols(id),
    UNIQUE KEY unique_symbol_config (symbol_id, config_key)
);

-- Configuración específica por símbolo
INSERT INTO symbol_config (symbol_id, config_key, config_value, config_type, description) VALUES
-- Boom 1000
(1, 'STRATEGY_TYPE', 'FVG_ALCISTA', 'STRING', 'Estrategia: Comprar en FVG alcista'),
(1, 'TICK_THRESHOLD', '1000', 'INT', 'Cada 1000 ticks = pico alcista'),
(1, 'PREFERRED_TIMEFRAME', '5m', 'STRING', 'Timeframe principal para análisis'),
(1, 'ENTRY_SIGNAL', 'FVG_BULL', 'STRING', 'Señal de entrada en FVG alcista'),
-- Crash 500  
(2, 'STRATEGY_TYPE', 'IMBALANCE_BAJISTA', 'STRING', 'Estrategia: Vender en imbalance bajista'),
(2, 'TICK_THRESHOLD', '500', 'INT', 'Cada 500 ticks = caída significativa'),
(2, 'PREFERRED_TIMEFRAME', '5m', 'STRING', 'Timeframe principal para análisis'),
(2, 'ENTRY_SIGNAL', 'IMBALANCE_BEAR', 'STRING', 'Señal de entrada en imbalance bajista');

-- =====================================================================
-- TABLA: PROXY Y EJECUCIÓN RÁPIDA
-- =====================================================================
CREATE TABLE proxy_execution (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    symbol_id INT NOT NULL,
    timestamp TIMESTAMP(3) NOT NULL,
    spike_detected BOOLEAN NOT NULL,
    execution_type ENUM('FAST_ENTRY', 'SPIKE_PROXY', 'MANUAL') DEFAULT 'SPIKE_PROXY',
    proxy_latency_ms INT DEFAULT 0,
    execution_price DECIMAL(12,8) NOT NULL,
    target_price DECIMAL(12,8),
    slippage DECIMAL(8,4) DEFAULT 0,
    success BOOLEAN DEFAULT TRUE,
    error_message TEXT,
    created_at TIMESTAMP(3) DEFAULT CURRENT_TIMESTAMP(3),
    
    FOREIGN KEY (symbol_id) REFERENCES symbols(id),
    INDEX idx_symbol_timestamp (symbol_id, timestamp),
    INDEX idx_spike_detection (spike_detected, timestamp),
    INDEX idx_execution_type (execution_type)
);

-- =====================================================================
-- TABLA: ANÁLISIS DE PATRONES
-- =====================================================================
CREATE TABLE pattern_analysis (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    symbol_id INT NOT NULL,
    timestamp TIMESTAMP(3) NOT NULL,
    pattern_type ENUM('TICK_VOLUME_BAJISTA', 'TICK_VOLUME_ALCISTA', 'BOOM_SPIKE_PATTERN', 'CRASH_DROP_PATTERN') NOT NULL,
    pattern_strength DECIMAL(5,4) NOT NULL COMMENT 'Fuerza del patrón 0-1',
    tick_volume_at_pattern INT NOT NULL,
    price_at_pattern DECIMAL(12,8) NOT NULL,
    pattern_duration_seconds INT DEFAULT 0,
    is_confirmed BOOLEAN DEFAULT FALSE,
    confirmation_timestamp TIMESTAMP(3) NULL,
    success_rate DECIMAL(5,4) DEFAULT 0 COMMENT 'Tasa de éxito histórica',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (symbol_id) REFERENCES symbols(id),
    INDEX idx_symbol_pattern_timestamp (symbol_id, pattern_type, timestamp),
    INDEX idx_pattern_strength (pattern_strength DESC),
    INDEX idx_confirmed_patterns (is_confirmed, timestamp)
);

-- =====================================================================
-- TABLA: INDICADORES TÉCNICOS EXPANDIDA
-- =====================================================================
CREATE TABLE technical_indicators (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    symbol_id INT NOT NULL,
    timestamp TIMESTAMP(3) NOT NULL,
    indicator_type ENUM('RSI', 'ATR', 'CMF', 'TICK_VOLUME', 'LIQUIDITY', 'SESSION_OVERLAP', 'VOLUME_PROFILE', 'MOMENTUM') NOT NULL,
    value DECIMAL(15,8) NOT NULL,
    period_used INT DEFAULT 21,
    rsi_oversold_level DECIMAL(5,2) DEFAULT 10.00 COMMENT 'Nivel RSI sobreventa',
    rsi_overbought_level DECIMAL(5,2) DEFAULT 80.00 COMMENT 'Nivel RSI sobrecompra',
    additional_params JSON COMMENT 'Parámetros específicos del indicador',
    signal_level ENUM('OVERSOLD', 'OVERBOUGHT', 'NEUTRAL', 'BUY', 'SELL') DEFAULT 'NEUTRAL',
    session_overlap_active BOOLEAN DEFAULT FALSE COMMENT 'Activo durante 8-12 GMT',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (symbol_id) REFERENCES symbols(id),
    INDEX idx_symbol_indicator_timestamp (symbol_id, indicator_type, timestamp),
    INDEX idx_signal_level (signal_level),
    INDEX idx_session_overlap (session_overlap_active, timestamp),
    UNIQUE KEY unique_symbol_indicator_timestamp (symbol_id, indicator_type, timestamp)
);

-- =====================================================================
-- TABLA: EVENTOS SIGNIFICATIVOS OPTIMIZADA
-- =====================================================================
CREATE TABLE significant_events (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    symbol_id INT NOT NULL,
    event_type ENUM('BOOM_SPIKE', 'CRASH_DROP', 'VOLUME_SPIKE', 'STRONG_CANDLE', 'FVG_CREATED', 'IMBALANCE_CREATED') NOT NULL,
    timestamp TIMESTAMP(3) NOT NULL,
    price DECIMAL(12,8) NOT NULL,
    magnitude DECIMAL(10,4) NOT NULL COMMENT 'Intensidad del evento',
    tick_count_at_event INT NOT NULL,
    cumulative_ticks_at_event INT NOT NULL,
    price_before DECIMAL(12,8),
    price_after DECIMAL(12,8),
    volume_at_event BIGINT DEFAULT 0,
    tick_volume_at_event INT DEFAULT 0,
    duration_seconds INT DEFAULT 0,
    session_overlap_active BOOLEAN DEFAULT FALSE COMMENT 'Durante overlap 8-12 GMT',
    fvg_id BIGINT NULL COMMENT 'Referencia a FVG si aplica',
    imbalance_id BIGINT NULL COMMENT 'Referencia a Imbalance si aplica',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (symbol_id) REFERENCES symbols(id),
    INDEX idx_symbol_type_timestamp (symbol_id, event_type, timestamp),
    INDEX idx_timestamp (timestamp),
    INDEX idx_magnitude (magnitude DESC),
    INDEX idx_session_overlap (session_overlap_active, timestamp),
    INDEX idx_cumulative_ticks (cumulative_ticks_at_event)
);

-- =====================================================================
-- TABLA: PREDICCIONES DE REDES NEURONALES MEJORADA
-- =====================================================================
CREATE TABLE neural_network_predictions (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    symbol_id INT NOT NULL,
    timestamp TIMESTAMP(3) NOT NULL,
    model_version VARCHAR(50) NOT NULL,
    model_type ENUM('BOOM_SPECIALIST', 'CRASH_SPECIALIST', 'COMBINED') NOT NULL,
    prediction_type ENUM('PRICE', 'DIRECTION', 'SIGNAL', 'PROBABILITY', 'TICK_COUNT') NOT NULL,
    predicted_value DECIMAL(15,8) NOT NULL,
    confidence_score DECIMAL(5,4) NOT NULL COMMENT 'Confianza 0-1',
    prediction_horizon INT NOT NULL COMMENT 'Horizonte en minutos',
    input_features JSON COMMENT 'Características usadas en la predicción',
    fvg_influence DECIMAL(5,4) DEFAULT 0 COMMENT 'Influencia de FVG en predicción',
    imbalance_influence DECIMAL(5,4) DEFAULT 0 COMMENT 'Influencia de Imbalance',
    session_overlap_weight DECIMAL(5,4) DEFAULT 0 COMMENT 'Peso del overlap 8-12 GMT',
    actual_value DECIMAL(15,8) NULL COMMENT 'Valor real para validación',
    accuracy_score DECIMAL(5,4) NULL COMMENT 'Precisión de la predicción',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    validated_at TIMESTAMP NULL,
    
    FOREIGN KEY (symbol_id) REFERENCES symbols(id),
    INDEX idx_symbol_timestamp (symbol_id, timestamp),
    INDEX idx_model_type (model_type),
    INDEX idx_confidence (confidence_score DESC),
    INDEX idx_session_weight (session_overlap_weight DESC)
);

-- =====================================================================
-- TABLA: SEÑALES DE TRADING EXPANDIDA
-- =====================================================================
CREATE TABLE trading_signals (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    symbol_id INT NOT NULL,
    timestamp TIMESTAMP(3) NOT NULL,
    signal_type ENUM('BUY', 'SELL', 'HOLD') NOT NULL,
    signal_source ENUM('RSI', 'ATR', 'CMF', 'NEURAL_NETWORK', 'FVG', 'IMBALANCE', 'COMBINED') NOT NULL,
    strategy_type ENUM('FVG_ALCISTA', 'IMBALANCE_BAJISTA', 'TICK_VOLUME_SPIKE', 'SESSION_OVERLAP') NOT NULL,
    strength DECIMAL(5,4) NOT NULL COMMENT 'Fuerza de la señal 0-1',
    entry_price DECIMAL(12,8) NOT NULL,
    stop_loss DECIMAL(12,8),
    take_profit DECIMAL(12,8),
    risk_reward_ratio DECIMAL(8,4),
    tick_count_at_signal INT DEFAULT 0,
    session_overlap_active BOOLEAN DEFAULT FALSE,
    fvg_id BIGINT NULL COMMENT 'FVG relacionado',
    imbalance_id BIGINT NULL COMMENT 'Imbalance relacionado',
    proxy_execution BOOLEAN DEFAULT FALSE COMMENT 'Ejecución vía proxy',
    notes TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    executed_at TIMESTAMP NULL,
    result ENUM('WIN', 'LOSS', 'PENDING') NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (symbol_id) REFERENCES symbols(id),
    FOREIGN KEY (fvg_id) REFERENCES fvg_analysis(id),
    FOREIGN KEY (imbalance_id) REFERENCES imbalance_analysis(id),
    INDEX idx_symbol_timestamp (symbol_id, timestamp),
    INDEX idx_signal_type (signal_type),
    INDEX idx_strategy_type (strategy_type),
    INDEX idx_strength (strength DESC),
    INDEX idx_active_signals (is_active, timestamp),
    INDEX idx_session_overlap (session_overlap_active, timestamp)
);

-- =====================================================================
-- TABLA: CONFIGURACIÓN DEL SISTEMA EXPANDIDA
-- =====================================================================
CREATE TABLE system_config (
    id INT PRIMARY KEY AUTO_INCREMENT,
    config_key VARCHAR(100) NOT NULL UNIQUE,
    config_value TEXT NOT NULL,
    config_type ENUM('STRING', 'INT', 'FLOAT', 'BOOLEAN', 'JSON') DEFAULT 'STRING',
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Configuraciones optimizadas del sistema
INSERT INTO system_config (config_key, config_value, config_type, description) VALUES
('RSI_PERIOD', '21', 'INT', 'Período para cálculo de RSI'),
('RSI_OVERSOLD', '10', 'FLOAT', 'Nivel de sobreventa RSI'),
('RSI_OVERBOUGHT', '80', 'FLOAT', 'Nivel de sobrecompra RSI'),
('ATR_PERIOD', '14', 'INT', 'Período para cálculo de ATR'),
('CMF_PERIOD', '20', 'INT', 'Período para Chaikin Money Flow'),
('TICK_SIZE', '0.01', 'FLOAT', 'Tamaño mínimo de tick'),
('LONDON_NY_OVERLAP_START', '08:00:00', 'STRING', 'Inicio overlap London-NY GMT'),
('LONDON_NY_OVERLAP_END', '12:00:00', 'STRING', 'Fin overlap London-NY GMT'),
('BOOM_TICK_THRESHOLD', '1000', 'INT', 'Ticks para evento Boom 1000'),
('CRASH_TICK_THRESHOLD', '500', 'INT', 'Ticks para evento Crash 500'),
('STREAMING_LATENCY_MAX', '100', 'INT', 'Latencia máxima aceptable (ms)'),
('FVG_MIN_SIZE', '5', 'FLOAT', 'Tamaño mínimo FVG en pips'),
('IMBALANCE_MIN_SIZE', '3', 'FLOAT', 'Tamaño mínimo Imbalance en pips'),
('PROXY_EXECUTION_ENABLED', 'true', 'BOOLEAN', 'Activar ejecución por proxy'),
('DATA_RETENTION_DAYS', '365', 'INT', 'Días de retención de datos'),
('UPDATE_FREQUENCY_SECONDS', '1', 'INT', 'Frecuencia de actualización en segundos');

-- =====================================================================
-- VISTAS OPTIMIZADAS PARA DASHBOARD
-- =====================================================================

-- Vista: Dashboard principal con todos los datos
CREATE VIEW v_dashboard_data AS
SELECT 
    s.symbol_name,
    s.display_name,
    s.strategy_type,
    p.timestamp,
    p.close_price,
    p.tick_volume,
    p.timeframe,
    tc.cumulative_ticks_boom,
    tc.cumulative_ticks_crash,
    tc.ticks_to_threshold,
    tc.is_significant_event,
    ti_rsi.value as rsi_value,
    ti_rsi.signal_level as rsi_signal,
    ti_atr.value as atr_value,
    ti_cmf.value as cmf_value,
    ti_liq.value as liquidity_score,
    ti_overlap.session_overlap_active,
    lm.liquidity_score as detailed_liquidity,
    se.event_type as last_event_type,
    se.magnitude as last_event_magnitude,
    nnp.confidence_score as ai_confidence,
    ts.signal_type as current_signal,
    ts.strategy_type as signal_strategy
FROM symbols s
LEFT JOIN price_data p ON s.id = p.symbol_id 
    AND p.timestamp = (SELECT MAX(timestamp) FROM price_data WHERE symbol_id = s.id)
LEFT JOIN tick_counter tc ON s.id = tc.symbol_id 
    AND tc.timestamp = (SELECT MAX(timestamp) FROM tick_counter WHERE symbol_id = s.id)
LEFT JOIN technical_indicators ti_rsi ON s.id = ti_rsi.symbol_id 
    AND p.timestamp = ti_rsi.timestamp AND ti_rsi.indicator_type = 'RSI'
LEFT JOIN technical_indicators ti_atr ON s.id = ti_atr.symbol_id 
    AND p.timestamp = ti_atr.timestamp AND ti_atr.indicator_type = 'ATR'
LEFT JOIN technical_indicators ti_cmf ON s.id = ti_cmf.symbol_id 
    AND p.timestamp = ti_cmf.timestamp AND ti_cmf.indicator_type = 'CMF'
LEFT JOIN technical_indicators ti_liq ON s.id = ti_liq.symbol_id 
    AND p.timestamp = ti_liq.timestamp AND ti_liq.indicator_type = 'LIQUIDITY'
LEFT JOIN technical_indicators ti_overlap ON s.id = ti_overlap.symbol_id 
    AND p.timestamp = ti_overlap.timestamp AND ti_overlap.indicator_type = 'SESSION_OVERLAP'
LEFT JOIN liquidity_metrics lm ON s.id = lm.symbol_id 
    AND lm.timestamp = (SELECT MAX(timestamp) FROM liquidity_metrics WHERE symbol_id = s.id)
LEFT JOIN significant_events se ON s.id = se.symbol_id 
    AND se.timestamp = (SELECT MAX(timestamp) FROM significant_events WHERE symbol_id = s.id)
LEFT JOIN neural_network_predictions nnp ON s.id = nnp.symbol_id 
    AND nnp.timestamp = (SELECT MAX(timestamp) FROM neural_network_predictions WHERE symbol_id = s.id)
LEFT JOIN trading_signals ts ON s.id = ts.symbol_id 
    AND ts.is_active = TRUE 
    AND ts.timestamp = (SELECT MAX(timestamp) FROM trading_signals WHERE symbol_id = s.id AND is_active = TRUE);

-- Vista: FVG activos para Boom 1000
CREATE VIEW v_active_fvg AS
SELECT 
    s.symbol_name,
    f.timestamp,
    f.fvg_type,
    f.gap_start_price,
    f.gap_end_price,
    f.gap_size,
    f.strength,
    f.timeframe
FROM fvg_analysis f
JOIN symbols s ON f.symbol_id = s.id
WHERE f.is_filled = FALSE 
    AND s.symbol_name = 'BOOM1000'
    AND f.fvg_type = 'ALCISTA'
ORDER BY f.timestamp DESC;

-- Vista: Imbalances activos para Crash 500
CREATE VIEW v_active_imbalances AS
SELECT 
    s.symbol_name,
    i.timestamp,
    i.imbalance_type,
    i.imbalance_start_price,
    i.imbalance_end_price,
    i.imbalance_size,
    i.strength,
    i.timeframe
FROM imbalance_analysis i
JOIN symbols s ON i.symbol_id = s.id
WHERE i.is_mitigated = FALSE 
    AND s.symbol_name = 'CRASH500'
    AND i.imbalance_type = 'BAJISTA'
ORDER BY i.timestamp DESC;

-- Vista: Eventos durante overlap 8-12 GMT
CREATE VIEW v_overlap_events AS
SELECT 
    s.symbol_name,
    se.event_type,
    se.timestamp,
    se.price,
    se.magnitude,
    se.tick_count_at_event,
    se.cumulative_ticks_at_event,
    CASE 
        WHEN TIME(se.timestamp) BETWEEN '08:00:00' AND '12:00:00' THEN TRUE
        ELSE FALSE
    END as is_overlap_time
FROM significant_events se
JOIN symbols s ON se.symbol_id = s.id
WHERE se.session_overlap_active = TRUE
    OR TIME(se.timestamp) BETWEEN '08:00:00' AND '12:00:00'
ORDER BY se.timestamp DESC;

-- =====================================================================
-- PROCEDIMIENTOS ALMACENADOS OPTIMIZADOS
-- =====================================================================

-- Procedimiento: Detectar eventos significativos
DELIMITER //
CREATE PROCEDURE DetectSignificantEvents(IN symbol_id_param INT)
BEGIN
    DECLARE boom_threshold INT DEFAULT 1000;
    DECLARE crash_threshold INT DEFAULT 500;
    DECLARE current_ticks INT;
    
    -- Obtener configuración específica del símbolo
    SELECT tick_threshold INTO boom_threshold 
    FROM symbols 
    WHERE id = symbol_id_param AND symbol_name = 'BOOM1000';
    
    SELECT tick_threshold INTO crash_threshold 
    FROM symbols 
    WHERE id = symbol_id_param AND symbol_name = 'CRASH500';
    
    -- Detectar eventos basados en umbrales
    UPDATE tick_counter 
    SET is_significant_event = TRUE,
        ticks_to_threshold = 0
    WHERE symbol_id = symbol_id_param 
        AND ((cumulative_ticks_boom >= boom_threshold AND symbol_id = 1)
             OR (cumulative_ticks_crash >= crash_threshold AND symbol_id = 2))
        AND is_significant_event = FALSE;
        
    -- Insertar eventos en tabla de eventos significativos
    INSERT INTO significant_events (
        symbol_id, event_type, timestamp, price, magnitude, 
        tick_count_at_event, cumulative_ticks_at_event, session_overlap_active
    )
    SELECT 
        tc.symbol_id,
        CASE 
            WHEN s.symbol_name = 'BOOM1000' THEN 'BOOM_SPIKE'
            WHEN s.symbol_name = 'CRASH500' THEN 'CRASH_DROP'
        END,
        tc.timestamp,
        tc.price_to,
        ABS(tc.price_movement),
        tc.tick_count,
        CASE 
            WHEN s.symbol_name = 'BOOM1000' THEN tc.cumulative_ticks_boom
            WHEN s.symbol_name = 'CRASH500' THEN tc.cumulative_ticks_crash
        END,
        CASE 
            WHEN TIME(tc.timestamp) BETWEEN '08:00:00' AND '12:00:00' THEN TRUE
            ELSE FALSE
        END
    FROM tick_counter tc
    JOIN symbols s ON tc.symbol_id = s.id
    WHERE tc.symbol_id = symbol_id_param 
        AND tc.is_significant_event = TRUE
        AND NOT EXISTS (
            SELECT 1 FROM significant_events se 
            WHERE se.symbol_id = tc.symbol_id 
                AND se.timestamp = tc.timestamp
        );
END //
DELIMITER ;

-- Procedimiento: Limpiar datos antiguos optimizado
DELIMITER //
CREATE PROCEDURE CleanOldData()
BEGIN
    DECLARE retention_days INT DEFAULT 365;
    
    SELECT config_value INTO retention_days 
    FROM system_config 
    WHERE config_key = 'DATA_RETENTION_DAYS';
    
    -- Limpiar datos principales
    DELETE FROM price_data 
    WHERE timestamp < DATE_SUB(NOW(), INTERVAL retention_days DAY);
    
    DELETE FROM tick_counter 
    WHERE timestamp < DATE_SUB(NOW(), INTERVAL retention_days DAY);
    
    DELETE FROM technical_indicators 
    WHERE timestamp < DATE_SUB(NOW(), INTERVAL retention_days DAY);
    
    DELETE FROM neural_network_predictions 
    WHERE timestamp < DATE_SUB(NOW(), INTERVAL retention_days DAY);
    
    DELETE FROM liquidity_metrics 
    WHERE timestamp < DATE_SUB(NOW(), INTERVAL retention_days DAY);
    
    DELETE FROM deriv_api_data 
    WHERE timestamp < DATE_SUB(NOW(), INTERVAL retention_days DAY);
    
    -- Limpiar FVG e Imbalances resueltos
    DELETE FROM fvg_analysis 
    WHERE is_filled = TRUE 
        AND fill_timestamp < DATE_SUB(NOW(), INTERVAL 30 DAY);
    
    DELETE FROM imbalance_analysis 
    WHERE is_mitigated = TRUE 
        AND mitigation_timestamp < DATE_SUB(NOW(), INTERVAL 30 DAY);
        
    -- Optimizar tablas
    OPTIMIZE TABLE price_data, tick_counter, technical_indicators;
END //
DELIMITER ;

-- =====================================================================
-- TRIGGERS PARA AUTOMATIZACIÓN
-- =====================================================================

-- Trigger: Calcular ticks restantes automáticamente
DELIMITER //
CREATE TRIGGER tr_calculate_ticks_remaining
BEFORE INSERT ON tick_counter
FOR EACH ROW
BEGIN
    DECLARE threshold_val INT;
    
    SELECT tick_threshold INTO threshold_val 
    FROM symbols 
    WHERE id = NEW.symbol_id;
    
    IF NEW.symbol_id = 1 THEN -- BOOM1000
        SET NEW.ticks_to_threshold = threshold_val - NEW.cumulative_ticks_boom;
    ELSEIF NEW.symbol_id = 2 THEN -- CRASH500
        SET NEW.ticks_to_threshold = threshold_val - NEW.cumulative_ticks_crash;
    END IF;
    
    -- Resetear contador si se alcanza el umbral
    IF NEW.ticks_to_threshold <= 0 THEN
        SET NEW.is_significant_event = TRUE;
        IF NEW.symbol_id = 1 THEN
            SET NEW.cumulative_ticks_boom = 0;
        ELSE
            SET NEW.cumulative_ticks_crash = 0;
        END IF;
        SET NEW.ticks_to_threshold = threshold_val;
    END IF;
END //
DELIMITER ;

-- =====================================================================
-- ÍNDICES DE RENDIMIENTO ADICIONALES OPTIMIZADOS
-- =====================================================================
CREATE INDEX idx_price_data_close ON price_data(close_price);
CREATE INDEX idx_price_data_timeframe ON price_data(timeframe, timestamp);
CREATE INDEX idx_events_magnitude ON significant_events(magnitude DESC);
CREATE INDEX idx_events_overlap ON significant_events(session_overlap_active, timestamp);
CREATE INDEX idx_predictions_confidence ON neural_network_predictions(confidence_score DESC);
CREATE INDEX idx_predictions_model_type ON neural_network_predictions(model_type, timestamp);
CREATE INDEX idx_signals_strength ON trading_signals(strength DESC);
CREATE INDEX idx_signals_strategy ON trading_signals(strategy_type, timestamp);
CREATE INDEX idx_fvg_unfilled ON fvg_analysis(is_filled, strength, timestamp);
CREATE INDEX idx_imbalance_unmitigated ON imbalance_analysis(is_mitigated, strength, timestamp);
CREATE INDEX idx_liquidity_score ON liquidity_metrics(liquidity_score DESC, timestamp);
CREATE INDEX idx_deriv_streaming ON deriv_api_data(is_streaming, latency_ms, timestamp);
CREATE INDEX idx_pattern_confirmed ON pattern_analysis(is_confirmed, pattern_strength DESC);
CREATE INDEX idx_proxy_execution ON proxy_execution(spike_detected, execution_type, timestamp);

-- =====================================================================
-- FIN DEL SCRIPT OPTIMIZADO
-- =====================================================================