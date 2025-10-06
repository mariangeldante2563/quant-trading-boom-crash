# Informe de Estructura de Base de Datos

Base de datos: **quant_trading_deriv**
Fecha: 2025-09-20 17:01:03

## Resumen General

| Tabla                      |   Columnas |   Registros |
|----------------------------|------------|-------------|
| deriv_api_data             |         16 |        1368 |
| fvg_analysis               |         13 |           0 |
| imbalance_analysis         |         14 |           0 |
| liquidity_metrics          |         11 |           0 |
| neural_network_predictions |         17 |           0 |
| pattern_analysis           |         12 |           0 |
| price_data                 |         16 |        1643 |
| proxy_execution            |         12 |           0 |
| significant_events         |         18 |           0 |
| symbol_config              |          8 |           8 |
| symbols                    |         12 |           2 |
| system_config              |          7 |          16 |
| technical_indicators       |         12 |         104 |
| tick_counter               |         14 |          46 |
| trading_sessions           |         10 |           4 |
| trading_signals            |         21 |           0 |
| v_active_fvg               |          8 |           0 |
| v_active_imbalances        |          8 |           0 |
| v_dashboard_data           |         23 |           2 |
| v_overlap_events           |          8 |           0 |

## Detalles por Tabla

### deriv_api_data

- **Registros:** 1368
- **Columnas:** 16

#### Estructura

| Campo           | Tipo                         | Nulo   | Clave   | Valor por defecto    |
|-----------------|------------------------------|--------|---------|----------------------|
| id              | bigint(20)                   | NO     | PRI     |                      |
| symbol_id       | int(11)                      | NO     | MUL     |                      |
| quote_id        | varchar(100)                 | NO     | MUL     |                      |
| epoch           | bigint(20)                   | NO     |         |                      |
| subscription_id | varchar(100)                 | YES    |         |                      |
| price           | decimal(16,8)                | YES    |         |                      |
| timestamp       | timestamp(3)                 | NO     |         | current_timestamp(3) |
| bid             | decimal(16,8)                | YES    |         |                      |
| ask             | decimal(16,8)                | YES    |         |                      |
| spot            | decimal(16,8)                | YES    |         |                      |
| pip_size        | decimal(10,8)                | NO     |         |                      |
| spread          | decimal(8,5)                 | NO     |         |                      |
| data_type       | enum('TICK','OHLC','CANDLE') | YES    |         | TICK                 |
| is_streaming    | tinyint(1)                   | YES    | MUL     | 1                    |
| latency_ms      | int(11)                      | YES    |         | 0                    |
| created_at      | timestamp(3)                 | NO     |         | current_timestamp(3) |

#### Muestra de Datos

|    |   id |   symbol_id | quote_id                             |      epoch | subscription_id   |   price | timestamp           |     bid |     ask |    spot |   pip_size |   spread | data_type   |   is_streaming |   latency_ms | created_at                 |
|----|------|-------------|--------------------------------------|------------|-------------------|---------|---------------------|---------|---------|---------|------------|----------|-------------|----------------|--------------|----------------------------|
|  0 |    1 |           1 | 46a55b47-40f1-f08c-85d4-2f72c3c32da3 | 1758402908 |                   | 18592.1 | 2025-09-20 21:15:08 | 18573.5 | 18610.7 | 18592.1 |     0.0001 |      0.2 | TICK        |              1 |          519 | 2025-09-20 21:15:08.520000 |
|  1 |    2 |           1 | 46a55b47-40f1-f08c-85d4-2f72c3c32da3 | 1758402909 |                   | 18592.1 | 2025-09-20 21:15:09 | 18573.5 | 18610.7 | 18592.1 |     0.0001 |      0.2 | TICK        |              1 |          464 | 2025-09-20 21:15:09.465000 |
|  2 |    3 |           1 | 46a55b47-40f1-f08c-85d4-2f72c3c32da3 | 1758402910 |                   | 18592   | 2025-09-20 21:15:10 | 18573.5 | 18610.6 | 18592   |     0.0001 |      0.2 | TICK        |              1 |          568 | 2025-09-20 21:15:10.569000 |

### fvg_analysis

- **Registros:** 0
- **Columnas:** 13

#### Estructura

| Campo           | Tipo                           | Nulo   | Clave   | Valor por defecto    |
|-----------------|--------------------------------|--------|---------|----------------------|
| id              | bigint(20)                     | NO     | PRI     |                      |
| symbol_id       | int(11)                        | NO     | MUL     |                      |
| timestamp       | timestamp(3)                   | NO     |         | current_timestamp(3) |
| fvg_type        | enum('ALCISTA','BAJISTA')      | NO     |         |                      |
| gap_start_price | decimal(12,8)                  | NO     |         |                      |
| gap_end_price   | decimal(12,8)                  | NO     |         |                      |
| gap_size        | decimal(12,8)                  | NO     |         |                      |
| is_filled       | tinyint(1)                     | YES    | MUL     | 0                    |
| fill_timestamp  | timestamp(3)                   | YES    |         |                      |
| fill_price      | decimal(12,8)                  | YES    |         |                      |
| strength        | enum('WEAK','MEDIUM','STRONG') | YES    | MUL     | MEDIUM               |
| timeframe       | enum('1m','5m','15m','1h')     | YES    |         | 5m                   |
| created_at      | timestamp                      | NO     |         | current_timestamp()  |

### imbalance_analysis

- **Registros:** 0
- **Columnas:** 14

#### Estructura

| Campo                 | Tipo                           | Nulo   | Clave   | Valor por defecto    |
|-----------------------|--------------------------------|--------|---------|----------------------|
| id                    | bigint(20)                     | NO     | PRI     |                      |
| symbol_id             | int(11)                        | NO     | MUL     |                      |
| timestamp             | timestamp(3)                   | NO     |         | current_timestamp(3) |
| imbalance_type        | enum('BAJISTA','ALCISTA')      | NO     |         |                      |
| imbalance_start_price | decimal(12,8)                  | NO     |         |                      |
| imbalance_end_price   | decimal(12,8)                  | NO     |         |                      |
| imbalance_size        | decimal(12,8)                  | NO     |         |                      |
| volume_at_creation    | bigint(20)                     | YES    |         | 0                    |
| is_mitigated          | tinyint(1)                     | YES    | MUL     | 0                    |
| mitigation_timestamp  | timestamp(3)                   | YES    |         |                      |
| mitigation_price      | decimal(12,8)                  | YES    |         |                      |
| strength              | enum('WEAK','MEDIUM','STRONG') | YES    | MUL     | MEDIUM               |
| timeframe             | enum('1m','5m','15m','1h')     | YES    |         | 5m                   |
| created_at            | timestamp                      | NO     |         | current_timestamp()  |

### liquidity_metrics

- **Registros:** 0
- **Columnas:** 11

#### Estructura

| Campo             | Tipo          | Nulo   | Clave   | Valor por defecto    |
|-------------------|---------------|--------|---------|----------------------|
| id                | bigint(20)    | NO     | PRI     |                      |
| symbol_id         | int(11)       | NO     | MUL     |                      |
| timestamp         | timestamp(3)  | NO     |         | current_timestamp(3) |
| bid_depth         | decimal(15,8) | NO     |         |                      |
| ask_depth         | decimal(15,8) | NO     |         |                      |
| spread_percentage | decimal(8,4)  | NO     |         |                      |
| liquidity_score   | decimal(8,4)  | NO     | MUL     |                      |
| market_impact     | decimal(8,4)  | YES    |         | 0.0000               |
| is_high_liquidity | tinyint(1)    | YES    | MUL     | 0                    |
| session_id        | int(11)       | YES    |         |                      |
| created_at        | timestamp     | NO     |         | current_timestamp()  |

### neural_network_predictions

- **Registros:** 0
- **Columnas:** 17

#### Estructura

| Campo                  | Tipo                                                          | Nulo   | Clave   | Valor por defecto    |
|------------------------|---------------------------------------------------------------|--------|---------|----------------------|
| id                     | bigint(20)                                                    | NO     | PRI     |                      |
| symbol_id              | int(11)                                                       | NO     | MUL     |                      |
| timestamp              | timestamp(3)                                                  | NO     |         | current_timestamp(3) |
| model_version          | varchar(50)                                                   | NO     |         |                      |
| model_type             | enum('BOOM_SPECIALIST','CRASH_SPECIALIST','COMBINED')         | NO     | MUL     |                      |
| prediction_type        | enum('PRICE','DIRECTION','SIGNAL','PROBABILITY','TICK_COUNT') | NO     |         |                      |
| predicted_value        | decimal(15,8)                                                 | NO     |         |                      |
| confidence_score       | decimal(5,4)                                                  | NO     | MUL     |                      |
| prediction_horizon     | int(11)                                                       | NO     |         |                      |
| input_features         | longtext                                                      | YES    |         |                      |
| fvg_influence          | decimal(5,4)                                                  | YES    |         | 0.0000               |
| imbalance_influence    | decimal(5,4)                                                  | YES    |         | 0.0000               |
| session_overlap_weight | decimal(5,4)                                                  | YES    | MUL     | 0.0000               |
| actual_value           | decimal(15,8)                                                 | YES    |         |                      |
| accuracy_score         | decimal(5,4)                                                  | YES    |         |                      |
| created_at             | timestamp                                                     | NO     |         | current_timestamp()  |
| validated_at           | timestamp                                                     | YES    |         |                      |

### pattern_analysis

- **Registros:** 0
- **Columnas:** 12

#### Estructura

| Campo                    | Tipo                                                                                        | Nulo   | Clave   | Valor por defecto    |
|--------------------------|---------------------------------------------------------------------------------------------|--------|---------|----------------------|
| id                       | bigint(20)                                                                                  | NO     | PRI     |                      |
| symbol_id                | int(11)                                                                                     | NO     | MUL     |                      |
| timestamp                | timestamp(3)                                                                                | NO     |         | current_timestamp(3) |
| pattern_type             | enum('TICK_VOLUME_BAJISTA','TICK_VOLUME_ALCISTA','BOOM_SPIKE_PATTERN','CRASH_DROP_PATTERN') | NO     |         |                      |
| pattern_strength         | decimal(5,4)                                                                                | NO     | MUL     |                      |
| tick_volume_at_pattern   | int(11)                                                                                     | NO     |         |                      |
| price_at_pattern         | decimal(12,8)                                                                               | NO     |         |                      |
| pattern_duration_seconds | int(11)                                                                                     | YES    |         | 0                    |
| is_confirmed             | tinyint(1)                                                                                  | YES    | MUL     | 0                    |
| confirmation_timestamp   | timestamp(3)                                                                                | YES    |         |                      |
| success_rate             | decimal(5,4)                                                                                | YES    |         | 0.0000               |
| created_at               | timestamp                                                                                   | NO     |         | current_timestamp()  |

### price_data

- **Registros:** 1643
- **Columnas:** 16

#### Estructura

| Campo              | Tipo                                 | Nulo   | Clave   | Valor por defecto    |
|--------------------|--------------------------------------|--------|---------|----------------------|
| id                 | bigint(20)                           | NO     | PRI     |                      |
| symbol_id          | int(11)                              | NO     | MUL     |                      |
| deriv_quote_id     | varchar(100)                         | YES    |         |                      |
| timestamp          | timestamp(3)                         | NO     | MUL     | current_timestamp(3) |
| open_price         | decimal(16,8)                        | NO     |         |                      |
| high_price         | decimal(16,8)                        | NO     |         |                      |
| low_price          | decimal(16,8)                        | NO     |         |                      |
| close_price        | decimal(16,8)                        | NO     | MUL     |                      |
| volume             | bigint(20)                           | YES    |         | 0                    |
| tick_volume        | int(11)                              | YES    |         | 0                    |
| tick_count_current | int(11)                              | YES    |         | 0                    |
| spread             | decimal(10,8)                        | YES    |         | 0.00000000           |
| timeframe          | enum('1m','5m','15m','1h','4h','1d') | YES    | MUL     | 1m                   |
| data_source        | varchar(50)                          | NO     |         |                      |
| is_complete        | tinyint(1)                           | YES    | MUL     | 0                    |
| created_at         | timestamp                            | NO     |         | current_timestamp()  |

#### Muestra de Datos

|    |   id |   symbol_id | deriv_quote_id   | timestamp                  |   open_price |   high_price |   low_price |   close_price |   volume |   tick_volume |   tick_count_current |   spread | timeframe   | data_source   |   is_complete | created_at          |
|----|------|-------------|------------------|----------------------------|--------------|--------------|-------------|---------------|----------|---------------|----------------------|----------|-------------|---------------|---------------|---------------------|
|  0 |    1 |           1 |                  | 2025-09-20 18:19:14.255000 |       1000.5 |      1001.25 |     999.75  |       1000.8  |     1500 |           150 |                    0 |        0 | 1m          |               |             1 | 2025-09-20 18:19:14 |
|  1 |    2 |           2 |                  | 2025-09-20 18:19:14.276000 |       1000.5 |      1001.25 |     999.75  |       1000.8  |     1500 |           150 |                    0 |        0 | 1m          |               |             1 | 2025-09-20 18:19:14 |
|  2 |    3 |           1 |                  | 2025-09-20 18:33:03.986000 |       1000   |      1005.25 |     999.598 |       1003.28 |      829 |            54 |                    0 |        0 | 1m          | API           |             1 | 2025-09-20 18:33:03 |

### proxy_execution

- **Registros:** 0
- **Columnas:** 12

#### Estructura

| Campo            | Tipo                                      | Nulo   | Clave   | Valor por defecto    |
|------------------|-------------------------------------------|--------|---------|----------------------|
| id               | bigint(20)                                | NO     | PRI     |                      |
| symbol_id        | int(11)                                   | NO     | MUL     |                      |
| timestamp        | timestamp(3)                              | NO     |         | current_timestamp(3) |
| spike_detected   | tinyint(1)                                | NO     | MUL     |                      |
| execution_type   | enum('FAST_ENTRY','SPIKE_PROXY','MANUAL') | YES    | MUL     | SPIKE_PROXY          |
| proxy_latency_ms | int(11)                                   | YES    |         | 0                    |
| execution_price  | decimal(12,8)                             | NO     |         |                      |
| target_price     | decimal(12,8)                             | YES    |         |                      |
| slippage         | decimal(8,4)                              | YES    |         | 0.0000               |
| success          | tinyint(1)                                | YES    |         | 1                    |
| error_message    | text                                      | YES    |         |                      |
| created_at       | timestamp(3)                              | NO     |         | current_timestamp(3) |

### significant_events

- **Registros:** 0
- **Columnas:** 18

#### Estructura

| Campo                     | Tipo                                                                                             | Nulo   | Clave   | Valor por defecto    |
|---------------------------|--------------------------------------------------------------------------------------------------|--------|---------|----------------------|
| id                        | bigint(20)                                                                                       | NO     | PRI     |                      |
| symbol_id                 | int(11)                                                                                          | NO     | MUL     |                      |
| event_type                | enum('BOOM_SPIKE','CRASH_DROP','VOLUME_SPIKE','STRONG_CANDLE','FVG_CREATED','IMBALANCE_CREATED') | NO     |         |                      |
| timestamp                 | timestamp(3)                                                                                     | NO     | MUL     | current_timestamp(3) |
| price                     | decimal(12,8)                                                                                    | NO     |         |                      |
| magnitude                 | decimal(10,4)                                                                                    | NO     | MUL     |                      |
| tick_count_at_event       | int(11)                                                                                          | NO     |         |                      |
| cumulative_ticks_at_event | int(11)                                                                                          | NO     | MUL     |                      |
| price_before              | decimal(12,8)                                                                                    | YES    |         |                      |
| price_after               | decimal(12,8)                                                                                    | YES    |         |                      |
| volume_at_event           | bigint(20)                                                                                       | YES    |         | 0                    |
| tick_volume_at_event      | int(11)                                                                                          | YES    |         | 0                    |
| duration_seconds          | int(11)                                                                                          | YES    |         | 0                    |
| session_overlap_active    | tinyint(1)                                                                                       | YES    | MUL     | 0                    |
| fvg_id                    | bigint(20)                                                                                       | YES    |         |                      |
| imbalance_id              | bigint(20)                                                                                       | YES    |         |                      |
| notes                     | text                                                                                             | YES    |         |                      |
| created_at                | timestamp                                                                                        | NO     |         | current_timestamp()  |

### symbol_config

- **Registros:** 8
- **Columnas:** 8

#### Estructura

| Campo        | Tipo                                          | Nulo   | Clave   | Valor por defecto   |
|--------------|-----------------------------------------------|--------|---------|---------------------|
| id           | int(11)                                       | NO     | PRI     |                     |
| symbol_id    | int(11)                                       | NO     | MUL     |                     |
| config_key   | varchar(100)                                  | NO     |         |                     |
| config_value | text                                          | NO     |         |                     |
| config_type  | enum('STRING','INT','FLOAT','BOOLEAN','JSON') | YES    |         | STRING              |
| description  | text                                          | YES    |         |                     |
| created_at   | timestamp                                     | NO     |         | current_timestamp() |
| updated_at   | timestamp                                     | NO     |         | current_timestamp() |

#### Muestra de Datos

|    |   id |   symbol_id | config_key          | config_value   | config_type   | description                        | created_at          | updated_at          |
|----|------|-------------|---------------------|----------------|---------------|------------------------------------|---------------------|---------------------|
|  0 |    1 |           1 | STRATEGY_TYPE       | FVG_ALCISTA    | STRING        | Estrategia: Comprar en FVG alcista | 2025-09-20 16:42:52 | 2025-09-20 16:42:52 |
|  1 |    2 |           1 | TICK_THRESHOLD      | 1000           | INT           | Cada 1000 ticks = pico alcista     | 2025-09-20 16:42:52 | 2025-09-20 16:42:52 |
|  2 |    3 |           1 | PREFERRED_TIMEFRAME | 5m             | STRING        | Timeframe principal para análisis  | 2025-09-20 16:42:52 | 2025-09-20 16:42:52 |

### symbols

- **Registros:** 2
- **Columnas:** 12

#### Estructura

| Campo              | Tipo                                     | Nulo   | Clave   | Valor por defecto   |
|--------------------|------------------------------------------|--------|---------|---------------------|
| id                 | int(11)                                  | NO     | PRI     |                     |
| symbol_name        | varchar(50)                              | NO     | UNI     |                     |
| display_name       | varchar(100)                             | NO     |         |                     |
| deriv_symbol       | varchar(50)                              | NO     |         |                     |
| tick_size          | decimal(10,8)                            | NO     |         | 0.01000000          |
| tick_threshold     | int(11)                                  | NO     |         |                     |
| spike_pattern      | varchar(20)                              | NO     |         |                     |
| strategy_type      | enum('FVG_ALCISTA','IMBALANCE_BAJISTA')  | NO     |         |                     |
| session_preference | enum('LONDON_NY_OVERLAP','ALL_SESSIONS') | YES    |         | LONDON_NY_OVERLAP   |
| is_active          | tinyint(1)                               | YES    |         | 1                   |
| created_at         | timestamp                                | NO     |         | current_timestamp() |
| updated_at         | timestamp                                | NO     |         | current_timestamp() |

#### Muestra de Datos

|    |   id | symbol_name   | display_name    | deriv_symbol   |   tick_size |   tick_threshold | spike_pattern   | strategy_type     | session_preference   |   is_active | created_at          | updated_at          |
|----|------|---------------|-----------------|----------------|-------------|------------------|-----------------|-------------------|----------------------|-------------|---------------------|---------------------|
|  0 |    1 | BOOM1000      | Boom 1000 Index | BOOM1000       |        0.01 |             1000 | BOOM_SPIKE      | FVG_ALCISTA       | LONDON_NY_OVERLAP    |           1 | 2025-09-20 01:37:00 | 2025-09-20 01:37:00 |
|  1 |    2 | CRASH500      | Crash 500 Index | CRASH500       |        0.01 |              500 | CRASH_DROP      | IMBALANCE_BAJISTA | LONDON_NY_OVERLAP    |           1 | 2025-09-20 01:37:00 | 2025-09-20 01:37:00 |

### system_config

- **Registros:** 16
- **Columnas:** 7

#### Estructura

| Campo        | Tipo                                          | Nulo   | Clave   | Valor por defecto   |
|--------------|-----------------------------------------------|--------|---------|---------------------|
| id           | int(11)                                       | NO     | PRI     |                     |
| config_key   | varchar(100)                                  | NO     | UNI     |                     |
| config_value | text                                          | NO     |         |                     |
| config_type  | enum('STRING','INT','FLOAT','BOOLEAN','JSON') | YES    |         | STRING              |
| description  | text                                          | YES    |         |                     |
| created_at   | timestamp                                     | NO     |         | current_timestamp() |
| updated_at   | timestamp                                     | NO     |         | current_timestamp() |

#### Muestra de Datos

|    |   id | config_key     |   config_value | config_type   | description                 | created_at          | updated_at          |
|----|------|----------------|----------------|---------------|-----------------------------|---------------------|---------------------|
|  0 |    1 | RSI_PERIOD     |             21 | INT           | Período para cálculo de RSI | 2025-09-20 16:46:38 | 2025-09-20 16:46:38 |
|  1 |    2 | RSI_OVERSOLD   |             10 | FLOAT         | Nivel de sobreventa RSI     | 2025-09-20 16:46:38 | 2025-09-20 16:46:38 |
|  2 |    3 | RSI_OVERBOUGHT |             80 | FLOAT         | Nivel de sobrecompra RSI    | 2025-09-20 16:46:38 | 2025-09-20 16:46:38 |

### technical_indicators

- **Registros:** 104
- **Columnas:** 12

#### Estructura

| Campo                  | Tipo                                                                                            | Nulo   | Clave   | Valor por defecto    |
|------------------------|-------------------------------------------------------------------------------------------------|--------|---------|----------------------|
| id                     | bigint(20)                                                                                      | NO     | PRI     |                      |
| symbol_id              | int(11)                                                                                         | NO     | MUL     |                      |
| timestamp              | timestamp(3)                                                                                    | NO     |         | current_timestamp(3) |
| indicator_type         | enum('RSI','ATR','CMF','TICK_VOLUME','LIQUIDITY','SESSION_OVERLAP','VOLUME_PROFILE','MOMENTUM') | NO     |         |                      |
| value                  | decimal(15,8)                                                                                   | NO     |         |                      |
| period_used            | int(11)                                                                                         | YES    |         | 21                   |
| rsi_oversold_level     | decimal(5,2)                                                                                    | YES    |         | 10.00                |
| rsi_overbought_level   | decimal(5,2)                                                                                    | YES    |         | 80.00                |
| additional_params      | longtext                                                                                        | YES    |         |                      |
| signal_level           | enum('OVERSOLD','OVERBOUGHT','NEUTRAL','BUY','SELL')                                            | YES    | MUL     | NEUTRAL              |
| session_overlap_active | tinyint(1)                                                                                      | YES    | MUL     | 0                    |
| created_at             | timestamp                                                                                       | NO     |         | current_timestamp()  |

#### Muestra de Datos

|    |   id |   symbol_id | timestamp                  | indicator_type   |   value |   period_used |   rsi_oversold_level |   rsi_overbought_level | additional_params                  | signal_level   |   session_overlap_active | created_at          |
|----|------|-------------|----------------------------|------------------|---------|---------------|----------------------|------------------------|------------------------------------|----------------|--------------------------|---------------------|
|  0 |    1 |           1 | 2025-09-20 18:19:14.267000 | RSI              |   45.5  |            21 |                   10 |                     80 | {"oversold": 10, "overbought": 80} | NEUTRAL        |                        1 | 2025-09-20 18:19:14 |
|  1 |    2 |           1 | 2025-09-20 18:19:14.267000 | ATR              |   12.75 |            14 |                   10 |                     80 |                                    | NEUTRAL        |                        1 | 2025-09-20 18:19:14 |
|  2 |    3 |           2 | 2025-09-20 18:19:14.295000 | RSI              |   45.5  |            21 |                   10 |                     80 | {"oversold": 10, "overbought": 80} | NEUTRAL        |                        1 | 2025-09-20 18:19:14 |

### tick_counter

- **Registros:** 46
- **Columnas:** 14

#### Estructura

| Campo                  | Tipo                        | Nulo   | Clave   | Valor por defecto    |
|------------------------|-----------------------------|--------|---------|----------------------|
| id                     | bigint(20)                  | NO     | PRI     |                      |
| symbol_id              | int(11)                     | NO     | MUL     |                      |
| timestamp              | timestamp(3)                | NO     |         | current_timestamp(3) |
| price_from             | decimal(12,8)               | NO     |         |                      |
| price_to               | decimal(12,8)               | NO     |         |                      |
| tick_count             | int(11)                     | NO     |         |                      |
| price_movement         | decimal(12,8)               | NO     |         |                      |
| movement_direction     | enum('UP','DOWN','NEUTRAL') | NO     |         |                      |
| is_significant_event   | tinyint(1)                  | YES    |         | 0                    |
| cumulative_ticks_boom  | int(11)                     | YES    |         | 0                    |
| cumulative_ticks_crash | int(11)                     | YES    |         | 0                    |
| ticks_to_threshold     | int(11)                     | NO     |         |                      |
| sequence_number        | bigint(20)                  | NO     | MUL     |                      |
| created_at             | timestamp                   | NO     |         | current_timestamp()  |

#### Muestra de Datos

|    |   id |   symbol_id | timestamp                  |   price_from |   price_to |   tick_count |   price_movement | movement_direction   |   is_significant_event |   cumulative_ticks_boom |   cumulative_ticks_crash |   ticks_to_threshold |   sequence_number | created_at          |
|----|------|-------------|----------------------------|--------------|------------|--------------|------------------|----------------------|------------------------|-------------------------|--------------------------|----------------------|-------------------|---------------------|
|  0 |    1 |           1 | 2025-09-20 18:19:14.261000 |       1000.5 |    1000.8  |            5 |          0.3     | UP                   |                      0 |                      25 |                        0 |                  975 |              1001 | 2025-09-20 18:19:14 |
|  1 |    2 |           2 | 2025-09-20 18:19:14.286000 |       1000.5 |    1000.8  |            5 |          0.3     | UP                   |                      0 |                       0 |                       15 |                  485 |              1001 | 2025-09-20 18:19:14 |
|  2 |    3 |           1 | 2025-09-20 18:33:03.986000 |       1000   |    1003.28 |            5 |          3.28171 | UP                   |                      0 |                       5 |                        0 |                  995 |              1000 | 2025-09-20 18:33:03 |

### trading_sessions

- **Registros:** 4
- **Columnas:** 10

#### Estructura

| Campo             | Tipo        | Nulo   | Clave   | Valor por defecto   |
|-------------------|-------------|--------|---------|---------------------|
| id                | int(11)     | NO     | PRI     |                     |
| session_name      | varchar(50) | NO     |         |                     |
| start_time        | time        | NO     |         |                     |
| end_time          | time        | NO     |         |                     |
| timezone          | varchar(50) | YES    |         | GMT                 |
| is_overlap        | tinyint(1)  | YES    |         | 0                   |
| is_high_liquidity | tinyint(1)  | YES    |         | 0                   |
| session_priority  | int(11)     | YES    |         | 1                   |
| description       | text        | YES    |         |                     |
| created_at        | timestamp   | NO     |         | current_timestamp() |

#### Muestra de Datos

|    |   id | session_name      | start_time      | end_time        | timezone   |   is_overlap |   is_high_liquidity |   session_priority | description                                         | created_at          |
|----|------|-------------------|-----------------|-----------------|------------|--------------|---------------------|--------------------|-----------------------------------------------------|---------------------|
|  0 |    1 | London Session    | 0 days 08:00:00 | 0 days 17:00:00 | GMT        |            0 |                   1 |                  2 | Sesión de Londres                                   | 2025-09-20 16:42:17 |
|  1 |    2 | New York Session  | 0 days 13:00:00 | 0 days 22:00:00 | GMT        |            0 |                   1 |                  2 | Sesión de Nueva York                                | 2025-09-20 16:42:17 |
|  2 |    3 | London-NY Overlap | 0 days 08:00:00 | 0 days 12:00:00 | GMT        |            1 |                   1 |                  1 | Solapamiento London-NY (8-12 GMT) - MÁXIMA LIQUIDEZ | 2025-09-20 16:42:17 |

### trading_signals

- **Registros:** 0
- **Columnas:** 21

#### Estructura

| Campo                  | Tipo                                                                          | Nulo   | Clave   | Valor por defecto    |
|------------------------|-------------------------------------------------------------------------------|--------|---------|----------------------|
| id                     | bigint(20)                                                                    | NO     | PRI     |                      |
| symbol_id              | int(11)                                                                       | NO     | MUL     |                      |
| timestamp              | timestamp(3)                                                                  | NO     |         | current_timestamp(3) |
| signal_type            | enum('BUY','SELL','HOLD')                                                     | NO     | MUL     |                      |
| signal_source          | enum('RSI','ATR','CMF','NEURAL_NETWORK','FVG','IMBALANCE','COMBINED')         | NO     |         |                      |
| strategy_type          | enum('FVG_ALCISTA','IMBALANCE_BAJISTA','TICK_VOLUME_SPIKE','SESSION_OVERLAP') | NO     | MUL     |                      |
| strength               | decimal(5,4)                                                                  | NO     | MUL     |                      |
| entry_price            | decimal(12,8)                                                                 | NO     |         |                      |
| stop_loss              | decimal(12,8)                                                                 | YES    |         |                      |
| take_profit            | decimal(12,8)                                                                 | YES    |         |                      |
| risk_reward_ratio      | decimal(8,4)                                                                  | YES    |         |                      |
| tick_count_at_signal   | int(11)                                                                       | YES    |         | 0                    |
| session_overlap_active | tinyint(1)                                                                    | YES    | MUL     | 0                    |
| fvg_id                 | bigint(20)                                                                    | YES    | MUL     |                      |
| imbalance_id           | bigint(20)                                                                    | YES    | MUL     |                      |
| proxy_execution        | tinyint(1)                                                                    | YES    |         | 0                    |
| notes                  | text                                                                          | YES    |         |                      |
| is_active              | tinyint(1)                                                                    | YES    | MUL     | 1                    |
| executed_at            | timestamp                                                                     | YES    |         |                      |
| result                 | enum('WIN','LOSS','PENDING')                                                  | YES    |         |                      |
| created_at             | timestamp                                                                     | NO     |         | current_timestamp()  |

### v_active_fvg

- **Registros:** 0
- **Columnas:** 8

#### Estructura

| Campo           | Tipo                           | Nulo   | Clave   | Valor por defecto    |
|-----------------|--------------------------------|--------|---------|----------------------|
| symbol_name     | varchar(50)                    | NO     |         |                      |
| timestamp       | timestamp(3)                   | NO     |         | current_timestamp(3) |
| fvg_type        | enum('ALCISTA','BAJISTA')      | NO     |         |                      |
| gap_start_price | decimal(12,8)                  | NO     |         |                      |
| gap_end_price   | decimal(12,8)                  | NO     |         |                      |
| gap_size        | decimal(12,8)                  | NO     |         |                      |
| strength        | enum('WEAK','MEDIUM','STRONG') | YES    |         | MEDIUM               |
| timeframe       | enum('1m','5m','15m','1h')     | YES    |         | 5m                   |

### v_active_imbalances

- **Registros:** 0
- **Columnas:** 8

#### Estructura

| Campo                 | Tipo                           | Nulo   | Clave   | Valor por defecto    |
|-----------------------|--------------------------------|--------|---------|----------------------|
| symbol_name           | varchar(50)                    | NO     |         |                      |
| timestamp             | timestamp(3)                   | NO     |         | current_timestamp(3) |
| imbalance_type        | enum('BAJISTA','ALCISTA')      | NO     |         |                      |
| imbalance_start_price | decimal(12,8)                  | NO     |         |                      |
| imbalance_end_price   | decimal(12,8)                  | NO     |         |                      |
| imbalance_size        | decimal(12,8)                  | NO     |         |                      |
| strength              | enum('WEAK','MEDIUM','STRONG') | YES    |         | MEDIUM               |
| timeframe             | enum('1m','5m','15m','1h')     | YES    |         | 5m                   |

### v_dashboard_data

- **Registros:** 2
- **Columnas:** 23

#### Estructura

| Campo                  | Tipo                                                                                             | Nulo   | Clave   | Valor por defecto    |
|------------------------|--------------------------------------------------------------------------------------------------|--------|---------|----------------------|
| symbol_name            | varchar(50)                                                                                      | NO     |         |                      |
| display_name           | varchar(100)                                                                                     | NO     |         |                      |
| strategy_type          | enum('FVG_ALCISTA','IMBALANCE_BAJISTA')                                                          | NO     |         |                      |
| timestamp              | timestamp(3)                                                                                     | YES    |         | current_timestamp(3) |
| close_price            | decimal(16,8)                                                                                    | YES    |         |                      |
| tick_volume            | int(11)                                                                                          | YES    |         | 0                    |
| timeframe              | enum('1m','5m','15m','1h','4h','1d')                                                             | YES    |         | 1m                   |
| cumulative_ticks_boom  | int(11)                                                                                          | YES    |         | 0                    |
| cumulative_ticks_crash | int(11)                                                                                          | YES    |         | 0                    |
| ticks_to_threshold     | int(11)                                                                                          | YES    |         |                      |
| is_significant_event   | tinyint(1)                                                                                       | YES    |         | 0                    |
| rsi_value              | decimal(15,8)                                                                                    | YES    |         |                      |
| rsi_signal             | varchar(10)                                                                                      | YES    |         |                      |
| atr_value              | decimal(15,8)                                                                                    | YES    |         |                      |
| cmf_value              | decimal(15,8)                                                                                    | YES    |         |                      |
| liquidity_score        | decimal(15,8)                                                                                    | YES    |         |                      |
| session_overlap_active | tinyint(4)                                                                                       | YES    |         |                      |
| detailed_liquidity     | decimal(8,4)                                                                                     | YES    |         |                      |
| last_event_type        | enum('BOOM_SPIKE','CRASH_DROP','VOLUME_SPIKE','STRONG_CANDLE','FVG_CREATED','IMBALANCE_CREATED') | YES    |         |                      |
| last_event_magnitude   | decimal(10,4)                                                                                    | YES    |         |                      |
| ai_confidence          | decimal(5,4)                                                                                     | YES    |         |                      |
| current_signal         | enum('BUY','SELL','HOLD')                                                                        | YES    |         |                      |
| signal_strategy        | enum('FVG_ALCISTA','IMBALANCE_BAJISTA','TICK_VOLUME_SPIKE','SESSION_OVERLAP')                    | YES    |         |                      |

### v_overlap_events

- **Registros:** 0
- **Columnas:** 8

#### Estructura

| Campo                     | Tipo                                                                                             | Nulo   | Clave   | Valor por defecto    |
|---------------------------|--------------------------------------------------------------------------------------------------|--------|---------|----------------------|
| symbol_name               | varchar(50)                                                                                      | NO     |         |                      |
| event_type                | enum('BOOM_SPIKE','CRASH_DROP','VOLUME_SPIKE','STRONG_CANDLE','FVG_CREATED','IMBALANCE_CREATED') | NO     |         |                      |
| timestamp                 | timestamp(3)                                                                                     | NO     |         | current_timestamp(3) |
| price                     | decimal(12,8)                                                                                    | NO     |         |                      |
| magnitude                 | decimal(10,4)                                                                                    | NO     |         |                      |
| tick_count_at_event       | int(11)                                                                                          | NO     |         |                      |
| cumulative_ticks_at_event | int(11)                                                                                          | NO     |         |                      |
| is_overlap_time           | int(1)                                                                                           | YES    |         |                      |

