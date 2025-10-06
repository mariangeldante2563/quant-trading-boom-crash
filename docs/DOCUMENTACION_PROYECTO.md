# Documentación del Proyecto: Sistema de Trading Cuantitativo para Boom 1000 y Crash 500

## 1. Descripción General
Sistema de trading cuantitativo desarrollado en Python, enfocado en operar los índices sintéticos Boom 1000 y Crash 500. Utiliza Streamlit para visualización, MySQL para almacenamiento de datos, y redes neuronales para análisis avanzado y toma de decisiones.

## 2. Arquitectura del Proyecto
- **Backend:** Python
- **Visualización:** Streamlit
- **Base de datos:** MySQL
- **API:** Conexión a la API de Deriv para descarga de datos históricos y en tiempo real
- **Machine Learning:** Modelos de redes neuronales para predicción y análisis

## 3. Módulos Principales
- `data/fetch_api.py`: Descarga de datos históricos y en tiempo real desde la API de Deriv
- `data/mysql_connector.py`: Conexión y gestión de datos en MySQL
- `data/tick_counter.py`: Sistema de conteo exacto de ticks para Boom 1000 y Crash 500
- `indicators/`: Implementación de indicadores técnicos (RSI, ATR, Chaikin Money Flow, Volumen, Liquidez, Overlap de sesiones)
- `models/neural_network.py`: Modelos de redes neuronales para análisis profesional
- `dashboard/dashboard.py`: Visualización de datos, indicadores y eventos relevantes en Streamlit
- `utils/helpers.py`: Funciones auxiliares y utilidades

## 4. Flujo de Datos
1. **Descarga de datos** desde la API usando credenciales proporcionadas (ID, Token)
2. **Almacenamiento** en MySQL para persistencia y análisis histórico
3. **Procesamiento** de datos para cálculo de indicadores técnicos y conteo de ticks
4. **Análisis** con redes neuronales para generar señales y predicciones
5. **Visualización** en dashboard interactivo con Streamlit

## 5. Indicadores Técnicos Implementados
- **Liquidez**
- **Volumen de Ticks (Tick Volume)**
- **Sesiones de Trading (London/NY Overlap, 8-12 GMT)**
- **RSI (21 periodos, niveles 10/80)**
- **ATR (Rango Verdadero Promedio)**
- **Chaikin Money Flow**
- **Conteo de Ticks**: Precisión garantizada, sin pérdida de datos
- **Detección de Explosiones/Vela Fuerte**: Registro de hora, fecha y precio de eventos significativos

## 6. Sistema de Conteo de Ticks
- Un tick equivale a 0.01 unidades de precio
- El sistema mide la diferencia entre precio inicial y final, dividiéndola por 0.01
- Boom 1000: Cada 1000 ticks, pico alcista significativo
- Crash 500: Cada 500 ticks, caída significativa
- Registro exacto para definir stop loss, objetivos y patrones

## 7. Integración con Redes Neuronales
- Modelos profesionales para análisis estadístico avanzado
- Entrenamiento y predicción con datos históricos y en tiempo real
- Generación de señales de compra/venta

## 8. Dashboard Streamlit
- Visualización de todos los indicadores técnicos
- Registro de eventos de explosión/vela fuerte con hora, fecha y precio
- Paneles para Boom 1000 y Crash 500
- Interfaz amigable y profesional

## 9. Seguridad y Fiabilidad
- Sistema robusto para evitar pérdida de datos en conteo de ticks
- Almacenamiento seguro en MySQL
- Validación de datos y manejo de errores

## 10. Requisitos
- Python >= 3.8
- Streamlit
- MySQL Connector
- Bibliotecas de Machine Learning (TensorFlow, Keras, scikit-learn)
- API Deriv (credenciales necesarias)

## 11. Credenciales API
- ID: 101392
- Tipo de cuenta: VRTC14353449
- Token: 3vuW8vrzSDlaiOi

## 12. Próximos Pasos
- Implementar cada módulo según la arquitectura
- Solicitar información adicional si se requiere (por ejemplo, estructura de datos específica, preferencias de visualización, detalles de la API)

---
¿Falta información relevante para la documentación? Si tienes requisitos específicos, ejemplos de datos, o preferencias de visualización, por favor proporciónalos.