#!/usr/bin/env python3
"""
Pruebas unitarias para el módulo deriv_websocket
"""

import sys
import os
import unittest
import asyncio
from unittest.mock import patch, MagicMock
from pathlib import Path

# Agregar directorio raíz al path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Importar el módulo a probar
from src.data.deriv_websocket import DerivWebSocketClient


class TestDerivWebSocketClient(unittest.TestCase):
    """Clase de pruebas para el cliente WebSocket de Deriv"""

    def setUp(self):
        """Configurar entorno de prueba"""
        self.client = DerivWebSocketClient(api_token="test_token", app_id=12345)
    
    def tearDown(self):
        """Limpiar después de las pruebas"""
        # Cerrar cualquier conexión pendiente
        loop = asyncio.get_event_loop()
        if self.client.websocket:
            loop.run_until_complete(self.client.close())
    
    @patch('src.data.deriv_websocket.websockets.connect')
    async def test_connect(self, mock_connect):
        """Probar la conexión al WebSocket"""
        # Configurar mock
        mock_websocket = MagicMock()
        mock_connect.return_value = mock_websocket
        
        # Llamar al método
        result = await self.client.connect()
        
        # Verificar que se llamó a connect con la URL correcta
        mock_connect.assert_called_once_with(f"wss://ws.derivws.com/websockets/v3?app_id=12345")
        
        # Verificar que la conexión fue exitosa
        self.assertTrue(result)
        self.assertTrue(self.client.is_connected)
        self.assertEqual(self.client.websocket, mock_websocket)
    
    @patch('src.data.deriv_websocket.websockets.connect')
    async def test_authorize(self, mock_connect):
        """Probar la autorización"""
        # Configurar mocks
        mock_websocket = MagicMock()
        mock_connect.return_value = mock_websocket
        mock_websocket.recv.return_value = '{"authorize": {"email": "test@example.com"}}'
        
        # Conectar primero
        await self.client.connect()
        
        # Llamar al método
        result = await self.client.authorize()
        
        # Verificar que se envió el mensaje correcto
        expected_auth = '{"authorize": "test_token", "req_id": 1}'
        mock_websocket.send.assert_called_once()
        args = mock_websocket.send.call_args[0][0]
        self.assertIn('"authorize": "test_token"', args)
        
        # Verificar que la autorización fue exitosa
        self.assertTrue(result)
        self.assertTrue(self.client.authorized)
    
    @patch('src.data.deriv_websocket.websockets.connect')
    async def test_subscribe_ticks(self, mock_connect):
        """Probar la suscripción a ticks"""
        # Configurar mocks
        mock_websocket = MagicMock()
        mock_connect.return_value = mock_websocket
        mock_websocket.recv.return_value = '{"authorize": {"email": "test@example.com"}}'
        
        # Configurar cliente
        await self.client.connect()
        await self.client.authorize()
        
        # Mock para callback
        callback = MagicMock()
        
        # Llamar al método
        req_id = await self.client.subscribe_ticks("BOOM1000", callback)
        
        # Verificar que se envió la suscripción correcta
        mock_websocket.send.assert_called()
        last_call = mock_websocket.send.call_args_list[-1][0][0]
        self.assertIn('"ticks": "BOOM1000"', last_call)
        self.assertIn('"subscribe": 1', last_call)
        
        # Verificar que se registró la suscripción
        self.assertIn(req_id, self.client.active_streams)
        self.assertEqual(self.client.active_streams[req_id]["symbol"], "BOOM1000")
        self.assertTrue(self.client.active_streams[req_id]["active"])
        
        # Verificar que se registró el callback
        self.assertIn(req_id, self.client.callbacks)
        self.assertEqual(self.client.callbacks[req_id], callback)


# Funciones para ejecutar pruebas asíncronas
def run_async_test(test_case):
    """Ejecuta una prueba asíncrona"""
    loop = asyncio.get_event_loop()
    loop.run_until_complete(test_case())


if __name__ == "__main__":
    unittest.main()