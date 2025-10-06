# DOCUMENTACIÓN DE INDICADORES TÉCNICOS

## Indicador RSI (Relative Strength Index)

### Descripción
El RSI (Índice de Fuerza Relativa) es un indicador de momentum que mide la velocidad y el cambio de los movimientos de precio. El RSI oscila entre 0 y 100 y tradicionalmente se considera que un mercado está sobrecomprado cuando el RSI está por encima de 70 y sobrevendido cuando está por debajo de 30.

### Implementación en el Sistema
El sistema calcula el RSI usando un periodo predeterminado de 21 periodos, que puede ser configurado en la base de datos a través de la tabla `system_config` o en el archivo de configuración mediante la variable `RSI_PERIOD`.

### Cálculo y Almacenamiento
- Los valores de RSI se calculan a partir de los datos de precio almacenados en la tabla `price_data`.
- Los resultados se almacenan en la tabla `technical_indicators` con el tipo "RSI".
- El script `actualizar_rsi.py` permite calcular y actualizar manualmente los valores de RSI.
- El script `auto_update_rsi.py` actualiza automáticamente los valores de RSI cada minuto.

### Visualización en el Dashboard
- Los valores de RSI se muestran en la sección de indicadores técnicos del dashboard.
- Los valores se extraen de la vista `v_dashboard_data` que muestra el valor más reciente para cada símbolo.
- Los umbrales de sobrecompra y sobreventa se aplican para colorear los valores según su significancia.

### Estructura de Datos
En la tabla `technical_indicators`, los valores de RSI tienen la siguiente estructura:
- `symbol_id`: ID del símbolo al que pertenece el RSI
- `timestamp`: Fecha y hora del cálculo del RSI
- `indicator_type`: "RSI"
- `value`: El valor numérico del RSI (entre 0 y 100)
- `period_used`: El periodo utilizado para el cálculo (por defecto 21)
- `signal_level`: Nivel de señal ("OVERSOLD", "OVERBOUGHT", "NEUTRAL")
- `rsi_oversold_level`: Nivel por debajo del cual se considera sobrevendido (por defecto 30)
- `rsi_overbought_level`: Nivel por encima del cual se considera sobrecomprado (por defecto 70)

## Solución de Problemas

### Valores "Not Available" en el Dashboard
Si los valores de RSI aparecen como "Not Available" en el dashboard, esto puede deberse a:

1. **No hay valores de RSI calculados**: Ejecutar el script `actualizar_rsi.py` para calcular y guardar los valores de RSI.
   ```
   python actualizar_rsi.py
   ```

2. **La vista no está mostrando los valores correctamente**: Verificar y actualizar la vista con `update_dashboard_view.py`
   ```
   python update_dashboard_view.py
   ```

3. **Los timestamps no coinciden**: La vista debe estar configurada para obtener el valor RSI más reciente para cada símbolo, independientemente del timestamp exacto.

### Mantenimiento y Actualización Automática
Para mantener los valores de RSI actualizados:

1. **Actualización manual**:
   ```
   python actualizar_rsi.py
   ```

2. **Actualización automática**:
   ```
   python auto_update_rsi.py
   ```
   Este script ejecutará actualizaciones cada minuto hasta que se interrumpa con Ctrl+C.

## Mejoras Futuras

- Implementar cálculo de RSI en múltiples timeframes (1m, 5m, 15m, etc.)
- Agregar alertas cuando el RSI cruce ciertos umbrales
- Integrar el RSI con otros indicadores para generar señales de trading
- Visualizar el historial de RSI en forma de gráfico para cada símbolo