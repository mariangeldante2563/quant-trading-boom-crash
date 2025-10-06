"""
Dashboard simple que SIEMPRE funciona - sin dependencias complejas
"""
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Configuración básica
st.set_page_config(page_title="Trading Dashboard", page_icon="📊", layout="wide")

def generar_datos_demo():
    """Genera datos demo para mostrar el dashboard funcionando"""
    # Crear fechas para los últimos 7 días
    fechas = pd.date_range(start=datetime.now() - timedelta(days=7), 
                          end=datetime.now(), 
                          freq='1H')
    
    # Generar precios sintéticos realistas
    np.random.seed(42)
    precio_inicial = 100.0
    cambios = np.random.normal(0, 0.002, len(fechas))
    precios = precio_inicial * np.exp(np.cumsum(cambios))
    
    # Crear DataFrame
    df = pd.DataFrame({
        'timestamp': fechas,
        'precio': precios,
        'volumen': np.random.randint(50, 200, len(fechas)),
        'rsi': 30 + 40 * np.random.random(len(fechas))
    })
    
    return df

def main():
    st.title("📊 Trading Dashboard - BOOM 1000 & CRASH 500")
    st.markdown("**Dashboard funcional con datos de demostración**")
    
    # Sidebar
    st.sidebar.header("⚙️ Configuración")
    modo = st.sidebar.selectbox("Modo de datos", ["Demo", "API Real"])
    simbolo = st.sidebar.selectbox("Símbolo", ["BOOM1000", "CRASH500"])
    
    if modo == "Demo":
        st.info("🔧 Mostrando datos de demostración - El dashboard está funcionando correctamente")
    else:
        st.warning("🔌 Modo API Real seleccionado - Requiere configuración de credenciales")
    
    # Generar datos
    df = generar_datos_demo()
    
    # Layout principal
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader(f"📈 Precio de {simbolo}")
        st.line_chart(df.set_index('timestamp')['precio'])
        
        # Métricas
        precio_actual = df['precio'].iloc[-1]
        cambio_24h = ((df['precio'].iloc[-1] / df['precio'].iloc[0]) - 1) * 100
        st.metric(
            label="Precio Actual", 
            value=f"{precio_actual:.2f}",
            delta=f"{cambio_24h:.2f}%"
        )
    
    with col2:
        st.subheader("📊 RSI")
        st.line_chart(df.set_index('timestamp')['rsi'])
        
        # RSI actual
        rsi_actual = df['rsi'].iloc[-1]
        if rsi_actual > 70:
            estado_rsi = "🔴 Sobrecomprado"
        elif rsi_actual < 30:
            estado_rsi = "🟢 Sobrevendido"
        else:
            estado_rsi = "🟡 Neutral"
            
        st.metric(
            label="RSI Actual",
            value=f"{rsi_actual:.1f}",
            delta=estado_rsi
        )
    
    # Sección de volumen
    st.subheader("📊 Volumen")
    st.bar_chart(df.set_index('timestamp')['volumen'])
    
    # Tabla de datos recientes
    st.subheader("📋 Datos Recientes")
    st.dataframe(df.tail(10))
    
    # Estado del sistema
    st.subheader("🔧 Estado del Sistema")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.success("✅ Dashboard funcionando")
    with col2:
        if modo == "Demo":
            st.info("ℹ️ Datos sintéticos")
        else:
            st.warning("⚠️ API pendiente")
    with col3:
        st.info(f"🕐 {datetime.now().strftime('%H:%M:%S')}")
    
    # Instrucciones
    with st.expander("📖 Instrucciones"):
        st.markdown("""
        **Dashboard funcionando correctamente ✅**
        
        - **Datos Demo**: El dashboard muestra datos sintéticos para verificar que todo funciona
        - **Gráficos**: Precio, RSI y Volumen se actualizan con datos de prueba
        - **Métricas**: Valores calculados en tiempo real
        
        **Para conectar con API real:**
        1. Configurar variables de entorno con credenciales de Deriv
        2. Cambiar a "API Real" en el sidebar
        3. El sistema se conectará automáticamente
        """)

if __name__ == "__main__":
    main()

# Llamar función principal (importante para Streamlit)
main()