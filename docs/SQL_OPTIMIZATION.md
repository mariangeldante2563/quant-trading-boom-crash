# Optimización de Consultas SQL

Este documento contiene consultas SQL optimizadas para las operaciones más comunes en el sistema de trading cuantitativo. Utiliza estas consultas como referencia para mantener un alto rendimiento en las operaciones de base de datos.

## Índices Recomendados

Para mantener un buen rendimiento en consultas, es importante tener índices adecuados en las tablas. Recomendamos los siguientes:

```sql
-- Para la tabla ticks
CREATE INDEX idx_ticks_symbol_timestamp ON ticks (symbol, timestamp);
CREATE INDEX idx_ticks_timestamp ON ticks (timestamp);

-- Para la tabla indicators
CREATE INDEX idx_indicators_symbol_indicator_timestamp ON indicators (symbol, indicator_name, timestamp);
CREATE INDEX idx_indicators_timestamp ON indicators (timestamp);

-- Para la tabla trading_signals
CREATE INDEX idx_signals_symbol_timestamp ON trading_signals (symbol, timestamp);
CREATE INDEX idx_signals_signal_type ON trading_signals (signal_type);
```

## Consultas Optimizadas

### 1. Obtener los últimos N ticks por símbolo

**No optimizada:**
```sql
SELECT * FROM ticks WHERE symbol = 'BOOM1000' ORDER BY timestamp DESC LIMIT 1000;
```

**Optimizada:**
```sql
SELECT t.*
FROM (
    SELECT id FROM ticks 
    WHERE symbol = 'BOOM1000' 
    ORDER BY timestamp DESC 
    LIMIT 1000
) AS recent
JOIN ticks t ON recent.id = t.id
ORDER BY t.timestamp DESC;
```

### 2. Calcular medias móviles

**No optimizada:**
```sql
SELECT AVG(price) FROM ticks 
WHERE symbol = 'BOOM1000' 
AND timestamp >= NOW() - INTERVAL 1 HOUR;
```

**Optimizada:**
```sql
SELECT AVG(price) FROM ticks 
FORCE INDEX (idx_ticks_symbol_timestamp)
WHERE symbol = 'BOOM1000' 
AND timestamp >= NOW() - INTERVAL 1 HOUR;
```

### 3. Obtener datos para cálculo de indicadores

**No optimizada:**
```sql
SELECT * FROM ticks 
WHERE symbol = 'BOOM1000' 
ORDER BY timestamp DESC 
LIMIT 100;
```

**Optimizada:**
```sql
SELECT price, timestamp 
FROM ticks 
WHERE symbol = 'BOOM1000' 
ORDER BY timestamp DESC 
LIMIT 100;
```

### 4. Consulta de indicadores

**No optimizada:**
```sql
SELECT * FROM indicators 
WHERE indicator_name = 'RSI' 
AND symbol = 'BOOM1000' 
ORDER BY timestamp DESC 
LIMIT 100;
```

**Optimizada:**
```sql
SELECT timestamp, value 
FROM indicators 
FORCE INDEX (idx_indicators_symbol_indicator_timestamp)
WHERE indicator_name = 'RSI' 
AND symbol = 'BOOM1000' 
ORDER BY timestamp DESC 
LIMIT 100;
```

### 5. Inserción eficiente de datos

**No optimizada:**
```sql
-- Insertar uno por uno
INSERT INTO ticks (symbol, price, timestamp) VALUES ('BOOM1000', 123.45, NOW());
INSERT INTO ticks (symbol, price, timestamp) VALUES ('BOOM1000', 123.46, NOW());
-- etc.
```

**Optimizada:**
```sql
-- Inserción múltiple
INSERT INTO ticks (symbol, price, timestamp) VALUES 
('BOOM1000', 123.45, NOW()),
('BOOM1000', 123.46, NOW()),
('BOOM1000', 123.47, NOW()),
-- etc.
;
```

### 6. Consultas de agregación para el dashboard

**No optimizada:**
```sql
SELECT 
    DATE_FORMAT(timestamp, '%Y-%m-%d %H:%i') as minute,
    AVG(price) as avg_price,
    MAX(price) as max_price,
    MIN(price) as min_price
FROM ticks
WHERE symbol = 'BOOM1000'
AND timestamp >= NOW() - INTERVAL 24 HOUR
GROUP BY minute
ORDER BY minute;
```

**Optimizada:**
```sql
SELECT 
    DATE_FORMAT(timestamp, '%Y-%m-%d %H:%i') as minute,
    AVG(price) as avg_price,
    MAX(price) as max_price,
    MIN(price) as min_price
FROM ticks
FORCE INDEX (idx_ticks_symbol_timestamp)
WHERE symbol = 'BOOM1000'
AND timestamp >= NOW() - INTERVAL 24 HOUR
GROUP BY minute
ORDER BY minute;
```

## Recomendaciones Generales

1. **Usar EXPLAIN** - Utilizar `EXPLAIN` antes de la consulta para entender cómo MySQL la está ejecutando.

2. **Limitar resultados** - Siempre incluir `LIMIT` en consultas para evitar conjuntos de resultados enormes.

3. **Seleccionar solo columnas necesarias** - Evitar `SELECT *` y seleccionar solo las columnas que realmente se necesitan.

4. **Usar índices correctamente** - Para consultas de rango (`>=`, `BETWEEN`), asegurar que los índices están siendo utilizados.

5. **Particionar tablas grandes** - Para tablas como `ticks` que crecen constantemente, considerar particionado por rango de fechas.

6. **Monitorear consultas lentas** - Activar el log de consultas lentas en MySQL para identificar y optimizar problemas.