
# Sistema de Trading Cuantitativo para Boom 1000 y Crash 500

Sistema avanzado de trading algorítmico diseñado específicamente para los índices sintéticos Boom 1000 y Crash 500 de Deriv, con una arquitectura modular basada en Python, MySQL y visualización mediante Streamlit.

## Características Principales

- **Conexión API con Deriv**: Integración optimizada con WebSocket para datos en tiempo real
- **Dashboard Interactivo**: Visualización avanzada de datos y métricas de trading
- **Indicadores Técnicos Personalizados**:
  - RSI (Relative Strength Index) optimizado para Boom/Crash
  - ATR (Average True Range) para medición de volatilidad
  - CMF (Chaikin Money Flow) para análisis de volumen y precio
- **Base de Datos Optimizada**: Estructura relacional MySQL con indexación de alto rendimiento
- **Sistema de Gestión de Ticks**: Detección y predicción de patrones en Boom/Crash
- **Mantenimiento Automático**: Scripts para optimizar y mantener la base de datos

## Estructura del Proyecto

```
quant-trading-boom-crash/
├── main.py                    # Punto de entrada principal del sistema
├── config.py                  # Configuración centralizada del sistema
├── run_dashboard.py           # Iniciar el dashboard Streamlit
├── run_stream.py              # Iniciar el streaming de datos
├── run_update_indicators.py   # Actualizar indicadores técnicos
├── setup_symbols.py           # Configuración inicial de símbolos
├── system_maintenance.py      # Herramientas de mantenimiento
├── database_schema.sql        # Esquema de la base de datos
│
├── docs/                      # Documentación técnica
│   ├── DATABASE_DOCUMENTATION.md
│   ├── TECHNICAL_INDICATORS_DOCS.md
│   └── ...
│
├── logs/                      # Archivos de registro
│   ├── dashboard.log
│   └── deriv_stream.log
│
├── src/                       # Código fuente principal
│   ├── main.py                # Aplicación principal
│   ├── trading_system_manager.py # Gestor central del sistema
│   │
│   ├── dashboard/             # Componentes del dashboard
│   │   └── dashboard.py       # Dashboard Streamlit
│   │
│   ├── data/                  # Manejo de datos
│   │   ├── deriv_websocket.py # Cliente WebSocket para Deriv
│   │   ├── mysql_connector.py # Conector optimizado para MySQL
│   │   ├── tick_counter.py    # Contador de ticks básico
│   │   └── tick_counter_advanced.py # Contador avanzado con análisis
│   │
│   ├── indicators/            # Indicadores técnicos
│   │   ├── atr.py             # Average True Range
│   │   ├── chaikin_money_flow.py # Chaikin Money Flow
│   │   ├── rsi.py             # Relative Strength Index
│   │   └── volume.py          # Análisis de volumen
│   │
│   ├── models/                # Modelos de datos
│   │   ├── database_models.py # Modelos para la base de datos
│   │   └── neural_network.py  # Modelos de redes neuronales
│   │
│   └── utils/                 # Utilidades
│       └── helpers.py         # Funciones auxiliares
│
├── scripts/                   # Scripts de utilidad
│   ├── database_maintenance.py # Mantenimiento de la base de datos
│   ├── stream_deriv_data.py   # Streaming de datos desde Deriv
│   ├── setup_dependencies.py  # Instalación de dependencias
│   └── ...
│
└── tests/                     # Tests unitarios y de integración
    ├── test_api_connection.py
    └── test_database_connection.py
├── update_rsi.py              # Acceso rápido a actualización de RSI
├── config.py                  # Configuración global del sistema
├── requirements.txt           # Dependencias del proyecto
├── DATABASE_DOCUMENTATION.md  # Documentación de la base de datos
├── TECHNICAL_INDICATORS_DOCS.md # Documentación de indicadores
├── scripts/                   # Scripts de utilidad y mantenimiento
│   ├── database_maintenance.py # Mantenimiento de la base de datos
│   └── update_indicators.py   # Script para actualización de indicadores
└── src/
    ├── main.py                # Punto de entrada de la aplicación
    ├── trading_system_manager.py # Gestor central del sistema
    ├── data/                  # Módulos de manejo de datos
    │   ├── fetch_api.py       # Descarga de datos desde la API
    │   ├── mysql_connector.py # Conexión optimizada a la base de datos MySQL
    │   └── tick_counter.py    # Lógica de conteo de ticks
    ├── models/                # Modelos de machine learning
    │   ├── database_models.py # Modelos de entidades de BD
    │   └── neural_network.py  # Implementación de red neuronal
    ├── indicators/            # Indicadores técnicos optimizados
    │   ├── rsi.py             # Índice de Fuerza Relativa (dual: pandas/numpy)
    │   ├── atr.py             # Rango Verdadero Promedio
    │   ├── chaikin_money_flow.py # Flujo de Dinero Chaikin
    │   └── volume.py          # Análisis de volumen
    ├── dashboard/             # Dashboard en Streamlit
    │   └── dashboard.py       # Implementación del dashboard
    └── utils/                 # Funciones auxiliares
        └── helpers.py         # Funciones de ayuda
```


## Instrucciones de Instalación

1. **Clonar el repositorio**
   ```bash
   git clone <url-del-repositorio>
   cd quant-trading-boom-crash
   ```

2. **Instalar dependencias**
   Asegúrate de tener Python 3.9+ y MySQL 8.0+ instalados, luego ejecuta:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configurar la base de datos**
   ```bash
   # Importar el esquema
   mysql -u root -p < database_schema.sql
   ```

4. **Configurar API y Base de Datos**
   Actualiza el archivo `config.py` con tus credenciales:
   
   ```python
   # API Configuration
   API_TOKEN = "tu_token_api_deriv"
   
   # Database Configuration
   DB_HOST = "localhost"
   DB_USER = "tu_usuario"
   DB_PASSWORD = "tu_password"
   DB_NAME = "quant_trading_deriv"
   DB_PORT = 3306
   
   # App Configuration
   SYMBOLS = ["BOOM1000", "CRASH500"]
   UPDATE_INTERVAL = 60  # segundos
   ```

5. **Ejecutar la aplicación**
   ```bash
   # Dashboard principal
   streamlit run streamlit_dashboard.py
   
   # O ejecutar desde la carpeta src
   streamlit run src/dashboard/dashboard.py
   ```


## Guía de Uso

### Dashboard

El dashboard principal (`streamlit_dashboard.py`) proporciona:
- Visualización de indicadores técnicos en tiempo real
- Gráficos históricos para Boom 1000 y Crash 500
- Panel de control de estrategias de trading
- Alertas configurables de oportunidades de entrada/salida

### Conexión API en Tiempo Real

```bash
# Probar la conexión con la API de Deriv
python test_api_connection.py

# Iniciar streaming de datos en tiempo real
```

## Requisitos del Sistema

- Python 3.8 o superior
- MySQL 8.0 o superior
- Acceso a la API de Deriv con token válido

## Instalación

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/yourusername/quant-trading-boom-crash.git
   cd quant-trading-boom-crash
   ```

2. **Instalar dependencias:**
   ```bash
   python scripts/setup_dependencies.py
   # O alternativamente:
   pip install -r requirements.txt
   ```

3. **Configurar la base de datos:**
   ```bash
   # Importar el esquema de la base de datos
   mysql -u root < database_schema.sql
   ```

4. **Configurar acceso a la API:**
   Editar el archivo `config.py` y actualizar `API_TOKEN` con tu token de Deriv.

5. **Configuración inicial:**
   ```bash
   python main.py setup
   ```

## Uso

El sistema incluye varios componentes que pueden ejecutarse independientemente:

### Iniciar el Dashboard

```bash
python main.py dashboard
# O específicamente:
python run_dashboard.py
```

### Iniciar el Streaming de Datos

```bash
python main.py stream
# Con símbolos específicos:
python main.py stream --symbols BOOM1000 CRASH500
```

### Actualizar Indicadores Técnicos

```bash
python main.py update
# Para un período específico:
python main.py update --days 3
```

### Mantenimiento del Sistema

```bash
python main.py maintenance
# O tareas específicas:
python main.py maintenance --optimize-db --backup
```

## Desarrollo y Contribuciones

Para contribuir al proyecto:

1. Crea un fork del repositorio
2. Crea una rama para tu característica (`git checkout -b feature/nueva-caracteristica`)
3. Realiza tus cambios y haz commit (`git commit -m 'Añadir nueva característica'`)
4. Sube los cambios a tu fork (`git push origin feature/nueva-caracteristica`)
5. Abre un Pull Request

### Convenciones de Código

- Seguir PEP 8 para el estilo de código Python
- Documentar todas las funciones con docstrings
- Mantener un registro de cambios en los commits

## Licencia

Este proyecto está licenciado bajo la Licencia MIT - ver el archivo LICENSE para más detalles.

## Agradecimientos

- [Deriv API](https://api.deriv.com/) por proporcionar acceso a datos en tiempo real
- [Streamlit](https://streamlit.io/) por las herramientas de visualización
- Comunidad de Python y trading algorítmico por recursos e inspiración
```

### Actualización de Indicadores

```bash
# Actualización única de RSI
python update_rsi.py

# Actualización automática de RSI cada minuto
python update_rsi.py --auto-update

# Actualización de todos los indicadores
python update_indicators.py --all
```

### Mantenimiento de Base de Datos

```bash
# Backup de la base de datos
python scripts/database_maintenance.py --backup

# Limpieza de datos antiguos (mantiene últimos 30 días)
python scripts/database_maintenance.py --clean --days-to-keep 30

# Optimización de tablas
python scripts/database_maintenance.py --optimize
```

### Principales Componentes

1. **mysql_connector.py**: Proporciona conexión optimizada con manejo de reconexión automática
2. **rsi.py**: Implementación dual (pandas/numpy) del indicador RSI con rendimiento optimizado
3. **trading_system_manager.py**: Orquesta el sistema completo coordinando los diversos módulos

## Documentación Adicional

Para información más detallada sobre aspectos específicos del proyecto:

- [DATABASE_DOCUMENTATION.md](docs/DATABASE_DOCUMENTATION.md): Estructura y relaciones de la base de datos
- [TECHNICAL_INDICATORS_DOCS.md](docs/TECHNICAL_INDICATORS_DOCS.md): Información detallada sobre los indicadores técnicos
- [DOCUMENTACION_PROYECTO.md](docs/DOCUMENTACION_PROYECTO.md): Visión general y arquitectura del sistema
- [PERFORMANCE_OPTIMIZATIONS.md](docs/PERFORMANCE_OPTIMIZATIONS.md): Optimizaciones de rendimiento implementadas
- [BEST_PRACTICES.md](docs/BEST_PRACTICES.md): Buenas prácticas de desarrollo y mantenimiento
- [UNIT_TESTING_SUMMARY.md](docs/UNIT_TESTING_SUMMARY.md): Resumen de pruebas unitarias y cobertura
- [SQL_OPTIMIZATION.md](docs/SQL_OPTIMIZATION.md): Optimizaciones específicas para la base de datos

## Mejoras y Optimizaciones

Consulte [OPTIMIZATIONS_SUMMARY.md](OPTIMIZATIONS_SUMMARY.md) para un resumen completo de todas las mejoras y optimizaciones realizadas en el proyecto.

## Licencia

Este proyecto es software propietario. Todos los derechos reservados.