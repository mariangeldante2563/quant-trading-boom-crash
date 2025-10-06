# Instalación de Dependencias - Sistema de Trading Cuantitativo

## 📦 Dependencias Principales

### Básicas (Ya instaladas)
- streamlit
- pandas
- numpy
- plotly

### Avanzadas (Machine Learning)
```bash
pip install tensorflow
pip install scikit-learn
pip install keras
```

### Análisis Técnico
```bash
pip install ta
pip install yfinance  # Para datos adicionales si es necesario
```

### Opcional (Mejoras de rendimiento)
```bash
pip install numba  # Acelera cálculos numéricos
pip install cython  # Compilación optimizada
```

## 🚀 Instalación Completa

### Opción 1: Comando único
```bash
pip install tensorflow scikit-learn ta numba plotly-express
```

### Opción 2: Desde requirements.txt actualizado
```bash
pip install -r requirements_complete.txt
```

## ✅ Verificación de Instalación

```python
# Verificar TensorFlow
import tensorflow as tf
print(f"TensorFlow: {tf.__version__}")

# Verificar Scikit-learn
import sklearn
print(f"Scikit-learn: {sklearn.__version__}")

# Verificar que GPU está disponible (opcional)
print(f"GPU disponible: {tf.config.list_physical_devices('GPU')}")
```

## 🔧 Solución de Problemas

### Error: TensorFlow no se instala
```bash
# Para Windows
pip install --upgrade pip
pip install tensorflow-cpu  # Versión solo CPU

# Para sistemas con GPU
pip install tensorflow-gpu
```

### Error: Memory issues
```bash
# Instalar versión ligera
pip install tensorflow-lite
```

### Warning: CORS/XSRF
- **Solución**: Es un warning normal de Streamlit, no afecta la funcionalidad
- El dashboard funciona correctamente a pesar de este mensaje

## 📊 Estado Actual

✅ **Completado:**
- Dashboard principal con múltiples vistas
- Redes neuronales (TensorFlow/Keras)  
- Indicadores técnicos avanzados (RSI, ATR, CMF)
- Análisis estadístico avanzado
- Análisis de volumen
- Conexión WebSocket a Deriv
- Machine Learning con predicciones

✅ **Funcionalidades Implementadas:**
- 6 vistas diferentes del dashboard
- Predicciones con redes neuronales
- Señales de trading automatizadas
- Estadísticas de riesgo (VaR, Sharpe, Drawdown)
- Gráficos interactivos con Plotly
- Sistema de fallback para datos sintéticos

## 🎯 Uso

1. **Ejecutar dashboard completo:**
   ```bash
   streamlit run src/dashboard/dashboard_complete.py --server.port 8502
   ```

2. **Acceder via navegador:**
   ```
   http://localhost:8502
   ```

3. **Configurar en sidebar:**
   - Símbolo (BOOM1000, CRASH500, Ambos)
   - Períodos de análisis
   - Parámetros de ML
   - Activar predicciones neuronales

## 🧠 Características de Machine Learning

- **Red Neuronal:** Arquitectura 64→32→16→1 con dropout
- **Preprocessing:** StandardScaler para normalización
- **Métricas:** R², MSE, predicciones futuras
- **Features:** 7 características técnicas avanzadas
- **Entrenamiento:** Configurable 10-200 épocas

## 📈 Indicadores Disponibles

- **RSI:** Relative Strength Index
- **ATR:** Average True Range  
- **CMF:** Chaikin Money Flow
- **Volume Analysis:** Métricas de volumen tick
- **Moving Averages:** MA(10), MA(20)
- **Statistical Measures:** Volatilidad, Skewness, Kurtosis