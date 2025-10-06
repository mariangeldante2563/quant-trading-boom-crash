#!/usr/bin/env python3
"""
Pruebas unitarias para el módulo de conexión a MySQL
"""

import unittest
from unittest.mock import patch, MagicMock
import sys
import os
import pandas as pd
from pathlib import Path

# Agregar directorio raíz al path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Importar el módulo a probar
from src.data.mysql_connector import MySQLConnector


class TestMySQLConnector(unittest.TestCase):
    """Pruebas unitarias para el conector MySQL"""
    
    @patch('src.data.mysql_connector.pooling.MySQLConnectionPool')
    def setUp(self, mock_pool):
        """Configurar entorno de prueba con conexión simulada"""
        # Configurar mock para el pool de conexiones
        self.mock_pool = mock_pool
        self.mock_pool.return_value.get_connection.return_value = MagicMock()
        
        # Crear instancia del conector
        self.connector = MySQLConnector(
            host='localhost',
            port=3306,
            user='test_user',
            password='test_password',
            database='test_db',
            pool_size=5
        )
    
    def test_init(self):
        """Probar la inicialización del conector"""
        # Verificar que se creó el pool
        self.mock_pool.assert_called_once()
        
        # Verificar argumentos del constructor
        args = self.mock_pool.call_args[1]
        self.assertEqual(args['pool_name'], 'quant_trading_pool')
        self.assertEqual(args['pool_size'], 5)
        
        # Verificar configuración de la conexión
        db_config = args['pool_reset_session']
        self.assertEqual(db_config['host'], 'localhost')
        self.assertEqual(db_config['port'], 3306)
        self.assertEqual(db_config['user'], 'test_user')
        self.assertEqual(db_config['password'], 'test_password')
        self.assertEqual(db_config['database'], 'test_db')
        
    @patch('src.data.mysql_connector.pooling.MySQLConnectionPool')
    def test_get_connection(self, mock_pool):
        """Probar la obtención de una conexión desde el pool"""
        # Configurar mock
        mock_connection = MagicMock()
        mock_pool.return_value.get_connection.return_value = mock_connection
        
        # Crear conector
        connector = MySQLConnector(
            host='localhost',
            port=3306,
            user='test_user',
            password='test_password',
            database='test_db'
        )
        
        # Obtener conexión
        with connector._get_connection() as conn:
            # Verificar que se solicitó una conexión al pool
            mock_pool.return_value.get_connection.assert_called_once()
            
            # Verificar que la conexión devuelta es la correcta
            self.assertEqual(conn, mock_connection)
    
    @patch('src.data.mysql_connector.pooling.MySQLConnectionPool')
    def test_execute_query(self, mock_pool):
        """Probar la ejecución de una consulta"""
        # Configurar mocks
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_pool.return_value.get_connection.return_value = mock_connection
        mock_connection.cursor.return_value.__enter__.return_value = mock_cursor
        mock_cursor.fetchall.return_value = [('row1',), ('row2',)]
        mock_cursor.description = [('column1',)]
        
        # Crear conector
        connector = MySQLConnector(
            host='localhost',
            port=3306,
            user='test_user',
            password='test_password',
            database='test_db'
        )
        
        # Ejecutar consulta
        result = connector.execute_query("SELECT * FROM test_table")
        
        # Verificar que se ejecutó la consulta correcta
        mock_cursor.execute.assert_called_once_with("SELECT * FROM test_table", None)
        
        # Verificar que se obtuvo el resultado correcto
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 2)
        self.assertEqual(result, [('row1',), ('row2',)])
    
    @patch('src.data.mysql_connector.pooling.MySQLConnectionPool')
    def test_execute_query_with_params(self, mock_pool):
        """Probar la ejecución de una consulta con parámetros"""
        # Configurar mocks
        mock_connection = MagicMock()
        mock_cursor = MagicMock()
        mock_pool.return_value.get_connection.return_value = mock_connection
        mock_connection.cursor.return_value.__enter__.return_value = mock_cursor
        mock_cursor.fetchall.return_value = [('value1',)]
        
        # Crear conector
        connector = MySQLConnector(
            host='localhost',
            port=3306,
            user='test_user',
            password='test_password',
            database='test_db'
        )
        
        # Ejecutar consulta con parámetros
        params = {'id': 1}
        connector.execute_query("SELECT value FROM test_table WHERE id = %(id)s", params)
        
        # Verificar que se ejecutó la consulta con los parámetros correctos
        mock_cursor.execute.assert_called_once_with(
            "SELECT value FROM test_table WHERE id = %(id)s", 
            params
        )


if __name__ == "__main__":
    unittest.main()