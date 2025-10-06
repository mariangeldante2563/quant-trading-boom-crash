-- Script para actualizar la estructura de la base de datos para compatibilidad con la API de Deriv
-- Este script debe ejecutarse para resolver los errores de integración con la API

USE quant_trading_deriv;

-- =====================================================================
-- 1. Modificar la tabla deriv_api_data para agregar la columna 'price'
-- =====================================================================
ALTER TABLE deriv_api_data 
ADD COLUMN price DECIMAL(16,8) NULL AFTER subscription_id,
MODIFY COLUMN bid DECIMAL(16,8) NULL,
MODIFY COLUMN ask DECIMAL(16,8) NULL,
MODIFY COLUMN spot DECIMAL(16,8) NULL;

-- =====================================================================
-- 2. Modificar la tabla price_data para aumentar la precisión de las columnas de precio
-- =====================================================================
ALTER TABLE price_data
MODIFY COLUMN open_price DECIMAL(16,8) NOT NULL,
MODIFY COLUMN high_price DECIMAL(16,8) NOT NULL,
MODIFY COLUMN low_price DECIMAL(16,8) NOT NULL,
MODIFY COLUMN close_price DECIMAL(16,8) NOT NULL,
MODIFY COLUMN spread DECIMAL(10,8) DEFAULT 0;

-- =====================================================================
-- 3. Crear índices adicionales para mejorar el rendimiento de consultas
-- =====================================================================
CREATE INDEX IF NOT EXISTS idx_deriv_api_price ON deriv_api_data (symbol_id, timestamp, price);
CREATE INDEX IF NOT EXISTS idx_price_data_all ON price_data (symbol_id, timestamp, open_price, close_price);

-- Mensaje de confirmación
SELECT 'Base de datos actualizada correctamente para compatibilidad con API Deriv' AS message;