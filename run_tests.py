#!/usr/bin/env python3
"""
Script para ejecutar todas las pruebas unitarias del proyecto
"""

import unittest
import sys
import os
from pathlib import Path
import argparse
import logging

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Agregar directorio raíz al path
project_root = Path(__file__).parent
sys.path.append(str(project_root))


def discover_and_run_tests(module=None, verbose=False):
    """
    Descubre y ejecuta las pruebas unitarias
    
    Args:
        module: Nombre del módulo específico a probar (None para todos)
        verbose: Si es True, muestra resultados detallados
    
    Returns:
        True si todas las pruebas pasaron, False en caso contrario
    """
    loader = unittest.TestLoader()
    
    # Determinar directorio de pruebas
    test_dir = project_root / 'tests' / 'unit'
    
    if not test_dir.exists():
        logger.error(f"No se encontró el directorio de pruebas: {test_dir}")
        return False
    
    # Descubrir pruebas
    if module:
        logger.info(f"Ejecutando pruebas del módulo: {module}")
        test_pattern = f"test_{module}.py"
        suite = loader.discover(str(test_dir), pattern=test_pattern)
    else:
        logger.info("Ejecutando todas las pruebas unitarias")
        suite = loader.discover(str(test_dir))
    
    # Configurar verbosidad
    verbosity = 2 if verbose else 1
    
    # Ejecutar pruebas
    runner = unittest.TextTestRunner(verbosity=verbosity)
    result = runner.run(suite)
    
    # Mostrar resumen
    logger.info(f"Pruebas completadas: {result.testsRun}")
    if result.failures:
        logger.warning(f"Fallos: {len(result.failures)}")
    if result.errors:
        logger.warning(f"Errores: {len(result.errors)}")
    
    return len(result.failures) == 0 and len(result.errors) == 0


def main():
    """Función principal"""
    parser = argparse.ArgumentParser(description="Ejecuta pruebas unitarias")
    parser.add_argument('--module', help='Módulo específico a probar (ej: rsi, mysql_connector)')
    parser.add_argument('--verbose', action='store_true', help='Muestra resultados detallados')
    
    args = parser.parse_args()
    
    # Ejecutar pruebas
    success = discover_and_run_tests(args.module, args.verbose)
    
    # Salir con código apropiado
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())