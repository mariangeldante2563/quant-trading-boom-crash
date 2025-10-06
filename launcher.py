import streamlit as st
import os
import sys
import subprocess

# Configuración de página
st.set_page_config(
    page_title="🚀 Trading System Launcher",
    page_icon="🚀",
    layout="centered"
)

# CSS personalizado
st.markdown("""
<style>
.big-button {
    display: inline-block;
    padding: 1rem 2rem;
    margin: 0.5rem;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    text-decoration: none;
    border-radius: 10px;
    font-size: 18px;
    font-weight: bold;
    text-align: center;
    transition: transform 0.3s ease;
}
.big-button:hover {
    transform: translateY(-2px);
}
.feature-box {
    border: 2px solid #e0e0e0;
    border-radius: 10px;
    padding: 1rem;
    margin: 0.5rem 0;
    background: #f9f9f9;
}
</style>
""", unsafe_allow_html=True)

st.title("🚀 Sistema de Trading Cuantitativo")
st.markdown("### Plataforma Completa para BOOM/CRASH")

# Información del sistema
col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="feature-box">
    <h4>🧠 Características Avanzadas</h4>
    <ul>
    <li>✅ <strong>Redes Neuronales</strong> - TensorFlow/Keras</li>
    <li>✅ <strong>Indicadores Técnicos</strong> - RSI, ATR, CMF</li>
    <li>✅ <strong>Análisis Estadístico</strong> - Avanzado</li>
    <li>✅ <strong>Machine Learning</strong> - Predicciones</li>
    <li>✅ <strong>Análisis de Volumen</strong> - Completo</li>
    <li>✅ <strong>Dashboard Interactivo</strong> - Streamlit</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="feature-box">
    <h4>📊 Módulos Disponibles</h4>
    <ul>
    <li>🎯 Dashboard Principal</li>
    <li>📈 Análisis Técnico Avanzado</li>
    <li>🧠 Machine Learning & Predicciones</li>
    <li>📉 Análisis Estadístico</li>
    <li>💹 Análisis de Volumen</li>
    <li>🔧 Diagnóstico del Sistema</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# Botones de lanzamiento
st.subheader("🎮 Seleccionar Plataforma")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🚀 Dashboard Completo", type="primary", use_container_width=True):
        st.info("Iniciando Dashboard Completo...")
        # Cambiar al dashboard completo
        script_path = os.path.join(os.path.dirname(__file__), "dashboard_complete.py")
        st.switch_page(script_path)

with col2:
    if st.button("📊 Dashboard Básico", use_container_width=True):
        st.info("Iniciando Dashboard Básico...")
        script_path = os.path.join(os.path.dirname(__file__), "dashboard.py")
        st.switch_page(script_path)

with col3:
    if st.button("🧪 Dashboard Test", use_container_width=True):
        st.info("Iniciando Dashboard de Pruebas...")
        script_path = os.path.join(os.path.dirname(__file__), "..", "..", "dashboard_test.py")
        st.switch_page(script_path)

st.divider()

# Información técnica
st.subheader("🔧 Información Técnica")

# Verificar módulos
modules_to_check = {
    "Streamlit": "streamlit",
    "Pandas": "pandas",
    "NumPy": "numpy", 
    "TensorFlow": "tensorflow",
    "Scikit-learn": "sklearn",
    "Plotly": "plotly"
}

col1, col2 = st.columns(2)

with col1:
    st.markdown("**📦 Estado de Dependencias:**")
    for name, module in modules_to_check.items():
        try:
            __import__(module)
            st.success(f"✅ {name}")
        except ImportError:
            st.error(f"❌ {name}")

with col2:
    st.markdown("**🐍 Información del Sistema:**")
    st.write(f"Python: {sys.version.split()[0]}")
    st.write(f"Directorio actual: {os.getcwd()}")
    st.write(f"Plataforma: {sys.platform}")

# Comandos útiles
with st.expander("💻 Comandos Útiles"):
    st.code("""
# Instalar dependencias faltantes
pip install tensorflow scikit-learn plotly

# Ejecutar dashboard desde terminal
streamlit run src/dashboard/dashboard_complete.py

# Verificar instalación
python -c "import tensorflow; print('TensorFlow instalado correctamente')"
    """, language="bash")

st.divider()
st.caption("🚀 Sistema desarrollado para trading cuantitativo en BOOM/CRASH")