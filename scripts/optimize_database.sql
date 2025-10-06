-- Script para optimizar las tablas de la base de datos
-- Crea índices y ajusta configuración para mejor rendimiento

-- Usar la base de datos
USE quant_trading_deriv;

-- Verificar que estamos en la base de datos correcta
SELECT DATABASE();

-- Optimización de la tabla de ticks
ALTER TABLE ticks ADD INDEX idx_ticks_symbol_timestamp (symbol, timestamp);
ALTER TABLE ticks ADD INDEX idx_ticks_timestamp (timestamp);

-- Optimización de la tabla de indicadores
ALTER TABLE indicators ADD INDEX idx_indicators_symbol_indicator_timestamp (symbol, indicator_name, timestamp);
ALTER TABLE indicators ADD INDEX idx_indicators_timestamp (timestamp);

-- Optimización de la tabla de señales
ALTER TABLE trading_signals ADD INDEX idx_signals_symbol_timestamp (symbol, timestamp);
ALTER TABLE trading_signals ADD INDEX idx_signals_signal_type (signal_type);

-- Optimización de la tabla de configuración
ALTER TABLE config ADD INDEX idx_config_key (config_key);

-- Optimizar tablas para recuperar espacio y reorganizar índices
OPTIMIZE TABLE ticks;
OPTIMIZE TABLE indicators;
OPTIMIZE TABLE trading_signals;
OPTIMIZE TABLE config;

-- Mostrar índices creados para verificar
SHOW INDEX FROM ticks;
SHOW INDEX FROM indicators;
SHOW INDEX FROM trading_signals;

-- Analizar tablas para actualizar estadísticas
ANALYZE TABLE ticks;
ANALYZE TABLE indicators;
ANALYZE TABLE trading_signals;