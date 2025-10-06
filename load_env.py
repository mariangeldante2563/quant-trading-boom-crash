"""
Script para cargar variables de entorno desde archivo .env
"""
import os
from pathlib import Path

def load_env_file():
    """Cargar variables de entorno desde archivo .env"""
    env_file = Path(__file__).parent / '.env'
    
    if not env_file.exists():
        print(f"[ERROR] Archivo .env no encontrado en: {env_file}")
        return False
    
    print(f"[INFO] Cargando variables desde: {env_file}")
    
    try:
        with open(env_file, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                
                # Saltar líneas vacías y comentarios
                if not line or line.startswith('#'):
                    continue
                
                # Procesar líneas con formato KEY=VALUE
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    
                    # Remover comillas si existen
                    if value.startswith('"') and value.endswith('"'):
                        value = value[1:-1]
                    elif value.startswith("'") and value.endswith("'"):
                        value = value[1:-1]
                    
                    # Establecer variable de entorno
                    os.environ[key] = value
                    print(f"[OK] {key} = {value[:10]}{'...' if len(value) > 10 else ''}")
        
        print(f"[SUCCESS] Variables de entorno cargadas exitosamente!")
        return True
        
    except Exception as e:
        print(f"[ERROR] Error cargando archivo .env: {e}")
        return False

def verify_deriv_env():
    """Verificar que las variables de Deriv estén configuradas"""
    required_vars = [
        'DERIV_API_TOKEN',
        'DERIV_ACCOUNT_ID', 
        'DERIV_USER_ID'
    ]
    
    missing_vars = []
    
    print("\n[INFO] Verificando variables de Deriv:")
    for var in required_vars:
        value = os.getenv(var)
        if value:
            print(f"[OK] {var}: {value[:10]}...")
        else:
            print(f"[ERROR] {var}: No configurada")
            missing_vars.append(var)
    
    if missing_vars:
        print(f"\n[WARNING] Variables faltantes: {', '.join(missing_vars)}")
        return False
    else:
        print(f"\n[SUCCESS] Todas las variables de Deriv están configuradas!")
        return True

if __name__ == "__main__":
    print("[INIT] Configurador de Variables de Entorno")
    print("=" * 50)
    
    # Cargar archivo .env
    if load_env_file():
        # Verificar variables
        verify_deriv_env()
        
        print("\n[INFO] Para usar en tu código Python:")
        print("```python")
        print("import os")
        print("from load_env import load_env_file")
        print("load_env_file()  # Cargar variables")
        print("token = os.getenv('DERIV_API_TOKEN')")
        print("```")
    else:
        print("\n[ERROR] No se pudieron cargar las variables de entorno")
    
    print("\n" + "=" * 50)