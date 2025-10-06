#!/usr/bin/env python3
"""
Prueba de conexión con la API de Deriv
Este script verifica la conectividad y autenticación con la API de Deriv
"""

import asyncio
import logging
import sys
import os
from pathlib import Path

# Configurar logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Agregar directorio raíz al path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

try:
    from config import API_TOKEN, API_KEY
    from src.data.deriv_websocket import DerivWebSocketClient
except ImportError as e:
    logger.error(f"Error importando módulos: {e}")
    sys.exit(1)

async def test_connection():
    """Prueba la conexión con la API de Deriv"""
    
    print("=" * 50)
    print("PRUEBA DE CONEXIÓN API DERIV")
    print("=" * 50)
    
    # Verificar token
    token = API_TOKEN
    if not token or token == "demo_token" or token == "tu_token_api_deriv":
        print("⚠️  ADVERTENCIA: No se ha configurado un token API válido en config.py")
        print("   Token actual:", token)
        return False
    
    # Mostrar token (parcialmente oculto)
    masked_token = token[:4] + "*" * (len(token) - 8) + token[-4:]
    print(f"🔑 Token API: {masked_token}")
    
    # Crear cliente WebSocket
    client = DerivWebSocketClient(api_token=token)
    
    try:
        # Conectar
        print("\n📡 Conectando a API de Deriv...")
        connected = await client.connect()
        
        if not connected:
            print("❌ No se pudo conectar al WebSocket de Deriv")
            return False
        
        print("✅ Conexión establecida")
        
        # Verificar autorización
        if not client.authorized:
            print("❌ No se pudo autorizar con el token proporcionado")
            await client.close()
            return False
        
        print("✅ Autorización exitosa")
        
        # Mostrar información de la cuenta
        if hasattr(client, 'account_info'):
            print("\n📊 INFORMACIÓN DE CUENTA:")
            print(f"   Email: {client.account_info.get('email', 'N/A')}")
            print(f"   Nombre: {client.account_info.get('fullname', 'N/A')}")
            print(f"   Balance: {client.account_info.get('balance', 'N/A')}")
            print(f"   Moneda: {client.account_info.get('currency', 'N/A')}")
        
        # Probar suscripción
        print("\n🔄 Probando suscripción a ticks...")
        
        # Contador para mostrar solo 5 ticks
        tick_count = 0
        max_ticks = 5
        
        async def test_tick_handler(tick):
            nonlocal tick_count
            if tick_count < max_ticks:
                print(f"   ✅ Tick recibido: {tick['symbol']} - {tick['price']} - {tick['datetime']}")
                tick_count += 1
        
        # Suscribirse a BOOM1000
        await client.subscribe_ticks("BOOM1000", test_tick_handler)
        
        # Esperar a recibir algunos ticks (máximo 10 segundos)
        timeout = 10
        start_time = asyncio.get_event_loop().time()
        
        while tick_count < max_ticks and (asyncio.get_event_loop().time() - start_time) < timeout:
            await asyncio.sleep(0.1)
            await client.process_messages()
        
        if tick_count == 0:
            print("   ❌ No se recibieron ticks en el tiempo asignado")
        else:
            print(f"   ✅ Se recibieron {tick_count} ticks correctamente")
        
        # Cerrar conexión
        await client.close()
        
        # Resultado final
        success = tick_count > 0 and client.authorized
        if success:
            print("\n🎉 PRUEBA EXITOSA: La API de Deriv está configurada correctamente")
        else:
            print("\n❌ PRUEBA FALLIDA: Hay problemas con la configuración de la API")
        
        return success
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return False
    finally:
        # Asegurarse de cerrar la conexión
        if client and client.is_connected:
            await client.close()
        
        print("\n" + "=" * 50)

def main():
    """Función principal"""
    result = asyncio.run(test_connection())
    sys.exit(0 if result else 1)

if __name__ == "__main__":
    main()