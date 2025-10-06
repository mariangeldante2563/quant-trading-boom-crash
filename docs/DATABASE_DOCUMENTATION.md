# Documentación de la Base de Datos

## Estructura de la Base de Datos MySQL

### Tablas Principales

#### 1. **symbols** - Símbolos de Trading
- Almacena información de Boom 1000 y Crash 500
- Configuración de tick_size y umbrales de eventos

#### 2. **price_data** - Datos de Precios OHLCV
- Datos históricos y en tiempo real
- Información de volumen y spread
- Optimizada para consultas por símbolo y timestamp

#### 3. **tick_counter** - Conteo de Ticks
- Registro exacto de cada tick sin pérdida de datos
- Detección automática de eventos significativos
- Contador acumulativo para análisis de patrones

#### 4. **significant_events** - Eventos Relevantes
- Explosiones y velas fuertes con timestamp exacto
- Clasificación por tipo de evento
- Magnitud y duración del evento

#### 5. **technical_indicators** - Indicadores Técnicos
- RSI (21 períodos, niveles 10/80)
- ATR (Rango Verdadero Promedio)
- Chaikin Money Flow
- Volumen de ticks y liquidez
- Solapamiento de sesiones London/NY

#### 6. **trading_sessions** - Sesiones de Trading
- Configuración de horarios GMT
- Detección de overlaps (8-12 GMT)

#### 7. **neural_network_predictions** - Predicciones IA
- Resultados del modelo de redes neuronales
- Confianza y validación de predicciones
- Diferentes tipos de predicción (precio, dirección, señales)

#### 8. **trading_signals** - Señales de Trading
- Señales generadas por indicadores y IA
- Gestión de stop loss y take profit
- Seguimiento de resultados

### Características Técnicas

#### **Optimización de Rendimiento**
- Índices optimizados para consultas frecuentes
- Particionado por timestamp para grandes volúmenes
- Vistas materializadas para consultas complejas

#### **Integridad de Datos**
- Claves foráneas para consistencia
- Constraints únicos para evitar duplicados
- Triggers para validación automática

#### **Escalabilidad**
- Soporte para múltiples símbolos
- Configuración flexible de parámetros
- Limpieza automática de datos antiguos

### Procedimientos y Vistas

#### **Vistas Principales**
- `v_latest_data`: Últimos datos con todos los indicadores
- `v_recent_events`: Eventos significativos recientes

#### **Procedimientos**
- `CleanOldData()`: Limpieza automática de datos antiguos

### Configuración Inicial

```sql
-- Ejecutar el archivo database_schema.sql en MySQL
mysql -u usuario -p < database_schema.sql
```

### Uso con el Proyecto

La base de datos está diseñada específicamente para:
- ✅ Almacenar datos de Boom 1000 y Crash 500
- ✅ Conteo exacto de ticks sin pérdida
- ✅ Indicadores técnicos profesionales
- ✅ Integración con redes neuronales
- ✅ Señales de trading automatizadas
- ✅ Análisis de sesiones y overlaps