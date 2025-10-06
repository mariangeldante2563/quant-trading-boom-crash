# Archivos movidos a la carpeta backups

Esta lista documenta los archivos que han sido movidos a la carpeta `backups/` debido a que eran redundantes o han sido reemplazados por versiones mejoradas:

1. `streamlit_dashboard.py` - Reemplazado por `src/dashboard/dashboard.py` y `run_dashboard.py`
   - El nuevo dashboard tiene mejor estructura y manejo de errores
   - Para ejecutar el dashboard: `python run_dashboard.py`

2. `update_indicators.py` - Reemplazado por `run_update_indicators.py` 
   - El nuevo script tiene mejor manejo de argumentos y registro
   - El nuevo script centraliza todas las actualizaciones de indicadores
   - Para actualizar indicadores: `python run_update_indicators.py --indicator rsi` o `python run_update_indicators.py --all`

3. `stream_deriv_data.py` en el directorio raíz - Reemplazado por `run_stream.py`
   - El código de streaming ahora está en `src/data/deriv_websocket.py`
   - Para iniciar streaming: `python run_stream.py`

4. `scripts/update_rsi.py` - Funcionalidad integrada en `run_update_indicators.py`
   - La funcionalidad RSI ahora está centralizada en `src/indicators/rsi.py`
   - Para actualizar solo RSI: `python run_update_indicators.py --indicator rsi`

5. `scripts/update_dashboard_view.py` - Funcionalidad integrada en el nuevo dashboard
   - Las vistas del dashboard ahora se gestionan en `src/dashboard/dashboard.py`

6. `scripts/stream_deriv_data_fixed.py` - Versión antigua redundante
   - La funcionalidad está ahora en `src/data/deriv_websocket.py`

7. `backups/fix_streamlit_dashboard.py` - Script de corrección que ya no es necesario

# Directorios eliminados

Los siguientes directorios de caché fueron eliminados para evitar problemas de rendimiento:

1. `__pycache__` en la raíz del proyecto
2. `src/data/__pycache__` 
3. `src/models/__pycache__`

# Actualizaciones de referencias en el código

Las siguientes actualizaciones se realizaron para mantener la consistencia del código:

1. En `run_stream.py`: Se actualizó la referencia al script de streaming para usar `src/data/deriv_websocket.py`
2. En `src/data/deriv_websocket.py`: Se añadió funcionalidad para ejecutar el script directamente

# Cómo ejecutar los principales componentes del sistema

1. **Dashboard**: `python run_dashboard.py` 
2. **Streaming de datos**: `python run_stream.py [--symbols BOOM1000 CRASH500]`
3. **Actualizar indicadores**: `python run_update_indicators.py [--all] [--indicator rsi]`

NOTA: Todos los archivos redundantes se han movido a la carpeta `backups/` en lugar de eliminarlos por completo. Esto proporciona una referencia histórica si es necesario acceder a la implementación anterior.