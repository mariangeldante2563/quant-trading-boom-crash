#!/usr/bin/env python3
"""
Script optimizado para ejecutar el dashboard completo con todas las características.
Este script garantiza que el dashboard se ejecute correctamente y sea accesible.
"""
import os
import sys
import subprocess
import webbrowser
import time
from pathlib import Path

def main():
    """Ejecutar dashboard completo con verificaciones de seguridad"""
    
    # Configurar directorio de trabajo
    project_dir = Path(__file__).parent
    os.chdir(project_dir)
    
    print("[ROCKET] Iniciando Dashboard Completo Deriv Trading System")
    print(f"[FOLDER] Directorio de trabajo: {project_dir}")
    
    # Verificar archivo del dashboard
    dashboard_file = project_dir / "src" / "dashboard" / "dashboard_complete.py"
    if not dashboard_file.exists():
        print(f"[ERROR] Error: No se encontró {dashboard_file}")
        return False
    
    print(f"[OK] Dashboard encontrado: {dashboard_file}")
    
    # Configurar variables de entorno Python
    env = os.environ.copy()
    env['PYTHONPATH'] = str(project_dir)
    
    # Configurar comando Streamlit
    cmd = [
        sys.executable, "-m", "streamlit", "run",
        str(dashboard_file),
        "--server.port", "8504",
        "--server.address", "localhost",
        "--server.headless", "false",
        "--server.runOnSave", "true",
        "--browser.gatherUsageStats", "false"
    ]
    
    print("[REFRESH] Ejecutando comando:")
    print(" ".join(cmd))
    print("\n" + "="*60)
    
    try:
        # Ejecutar Streamlit
        process = subprocess.Popen(
            cmd,
            env=env,
            cwd=project_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            universal_newlines=True
        )
        
        # Monitorear inicio
        url_found = False
        for line in iter(process.stdout.readline, ''):
            print(line.rstrip())
            
            # Detectar cuando el servidor está listo
            if "You can now view your Streamlit app" in line or "localhost:8504" in line:
                if not url_found:
                    url_found = True
                    print("\n[SUCCESS] Dashboard listo!")
                    print("[GLOBE] Abriendo navegador automáticamente...")
                    time.sleep(2)
                    webbrowser.open("http://localhost:8504")
                    print("\n[CHART] Dashboard disponible en: http://localhost:8504")
                    print("[REFRESH] Actualizaciones automáticas activadas")
                    print("[STOP] Presiona Ctrl+C para detener")
                    print("="*60)
            
            # Verificar si el proceso terminó
            if process.poll() is not None:
                break
        
        process.wait()
        
    except KeyboardInterrupt:
        print("\n[STOP] Deteniendo dashboard...")
        if process:
            process.terminate()
        print("[OK] Dashboard detenido correctamente")
        
    except Exception as e:
        print(f"[ERROR] Error ejecutando dashboard: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        print("\n[ERROR] El dashboard no pudo iniciarse correctamente")
        print("[INFO] Verifica que todas las dependencias estén instaladas")
        print("[INFO] Ejecuta: pip install -r requirements.txt")
        sys.exit(1)
    
    print("\n[OK] Dashboard ejecutado exitosamente")