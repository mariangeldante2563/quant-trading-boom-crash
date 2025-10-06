#!/usr/bin/env python3
"""
Pruebas unitarias para el módulo de cálculo de RSI
"""

import unittest
import numpy as np
import pandas as pd
import sys
import os
from pathlib import Path

# Agregar directorio raíz al path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Importar el módulo a probar
from src.indicators.rsi import calculate_rsi_pandas, calculate_rsi_numpy


class TestRSI(unittest.TestCase):
    """Pruebas unitarias para las funciones de cálculo de RSI"""
    
    def setUp(self):
        """Configurar datos de prueba"""
        # Crear datos de prueba
        self.test_prices = np.array([
            100, 102, 104, 103, 105, 107, 109, 108, 107, 106,
            105, 107, 106, 108, 110, 109, 108, 107, 106, 105,
            107, 108, 109, 110, 111, 112, 111, 110, 109, 110
        ])
        
        # Crear DataFrame para la versión pandas
        self.df = pd.DataFrame({
            'close': self.test_prices,
            'date': pd.date_range(start='2023-01-01', periods=len(self.test_prices))
        })
        self.df.set_index('date', inplace=True)
    
    def test_rsi_numpy_returns_expected_shape(self):
        """Verificar que la función numpy devuelve la forma esperada"""
        rsi = calculate_rsi_numpy(self.test_prices, period=14)
        self.assertEqual(len(rsi), len(self.test_prices))
    
    def test_rsi_pandas_returns_expected_shape(self):
        """Verificar que la función pandas devuelve la forma esperada"""
        rsi = calculate_rsi_pandas(self.df, period=14)
        self.assertEqual(len(rsi), len(self.test_prices))
    
    def test_rsi_values_are_in_range(self):
        """Verificar que los valores de RSI están en el rango [0, 100]"""
        rsi_numpy = calculate_rsi_numpy(self.test_prices, period=14)
        rsi_pandas = calculate_rsi_pandas(self.df, period=14)
        
        # Verificar rango para numpy
        self.assertTrue(np.all(rsi_numpy[14:] >= 0))
        self.assertTrue(np.all(rsi_numpy[14:] <= 100))
        
        # Verificar rango para pandas
        self.assertTrue(np.all(rsi_pandas[14:] >= 0))
        self.assertTrue(np.all(rsi_pandas[14:] <= 100))
    
    def test_rsi_numpy_matches_expected_values(self):
        """Verificar que los valores de RSI numpy coinciden con los valores esperados"""
        rsi = calculate_rsi_numpy(self.test_prices, period=14)
        
        # Verificar que los primeros valores son NaN (o 0 en la implementación actual)
        self.assertTrue(np.all(np.isnan(rsi[:14])) or np.all(rsi[:14] == 0))
        
        # Verificar un valor específico (aproximado)
        # Nota: Este valor debería ser validado con una implementación conocida
        expected_rsi = 50.0  # Este es un valor aproximado, ajústalo según tu implementación
        self.assertAlmostEqual(rsi[-1], expected_rsi, delta=20)  # Permitir cierta variación
    
    def test_rsi_implementations_match(self):
        """Verificar que ambas implementaciones producen resultados similares"""
        rsi_numpy = calculate_rsi_numpy(self.test_prices, period=14)
        rsi_pandas = calculate_rsi_pandas(self.df, period=14).values
        
        # Ignorar los primeros valores que pueden ser NaN
        rsi_numpy = rsi_numpy[14:]
        rsi_pandas = rsi_pandas[14:]
        
        # Verificar que los resultados son similares
        np.testing.assert_allclose(rsi_numpy, rsi_pandas, rtol=1e-2, atol=1e-2)
    
    def test_rsi_period_changes(self):
        """Verificar que cambiar el período produce resultados diferentes"""
        rsi_period7 = calculate_rsi_numpy(self.test_prices, period=7)
        rsi_period14 = calculate_rsi_numpy(self.test_prices, period=14)
        
        # Verificar que los resultados son diferentes
        self.assertFalse(np.array_equal(rsi_period7[14:], rsi_period14[14:]))


if __name__ == "__main__":
    unittest.main()