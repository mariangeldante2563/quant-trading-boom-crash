#!/usr/bin/env python3
"""
Script para benchmarking de los diferentes métodos de cálculo de RSI
Compara el rendimiento de las implementaciones pandas, numpy y numba
"""

import sys
import os
import time
import numpy as np
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

# Agregar directorio raíz al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Importar implementaciones de RSI
from src.indicators.rsi import calculate_rsi_pandas, calculate_rsi_numpy
try:
    from src.indicators.rsi import calculate_rsi_numba  # type: ignore
    HAS_NUMBA = True
except Exception:
    calculate_rsi_numba = None  # type: ignore
    HAS_NUMBA = False


def generate_test_data(size, volatility=0.01):
    """
    Genera datos de prueba que simulan precios de acciones
    
    Args:
        size: Número de puntos de datos a generar
        volatility: Volatilidad de los precios (default 0.01)
    
    Returns:
        DataFrame con datos simulados y array numpy
    """
    # Generar precios con caminata aleatoria
    np.random.seed(42)  # Para reproducibilidad
    returns = np.random.normal(0, volatility, size)
    price = 100 * np.exp(np.cumsum(returns))
    
    # Crear DataFrame
    dates = pd.date_range('2023-01-01', periods=size)
    df = pd.DataFrame({
        'date': dates,
        'close': price
    })
    df.set_index('date', inplace=True)
    
    return df, price


def benchmark_rsi_implementations(sizes=[1000, 10000, 50000, 100000], periods=[14, 28], runs=3):
    """
    Realiza benchmark de las diferentes implementaciones de RSI
    
    Args:
        sizes: Lista de tamaños de datos a probar
        periods: Lista de períodos RSI a probar
        runs: Número de ejecuciones para promediar
    
    Returns:
        DataFrame con resultados del benchmark
    """
    results = []
    implementations = [
        ('pandas', calculate_rsi_pandas),
        ('numpy', calculate_rsi_numpy)
    ]
    
    # Añadir numba si está disponible
    if HAS_NUMBA and callable(calculate_rsi_numba):
        implementations.append(('numba', calculate_rsi_numba))
    
    print("Iniciando benchmark de implementaciones de RSI...")
    
    for size in sizes:
        print(f"\nProbando con tamaño de datos: {size}")
        
        # Generar datos una vez para cada tamaño
        df, price_array = generate_test_data(size)
        
        for period in periods:
            print(f"  Período RSI: {period}")
            
            for name, func in implementations:
                # Primera ejecución para compilación JIT si es numba
                if name == 'numba':
                    _ = func(price_array, period)
                
                # Benchmark
                times = []
                for _ in range(runs):
                    if name == 'pandas':
                        start = time.time()
                        _ = func(df, period)
                        times.append(time.time() - start)
                    else:
                        start = time.time()
                        _ = func(price_array, period)
                        times.append(time.time() - start)
                
                avg_time = sum(times) / len(times)
                print(f"    {name}: {avg_time:.6f} segundos")
                
                # Almacenar resultados
                results.append({
                    'implementation': name,
                    'data_size': size,
                    'period': period,
                    'avg_time': avg_time
                })
    
    # Convertir a DataFrame
    results_df = pd.DataFrame(results)
    return results_df


def plot_benchmark_results(results):
    """
    Visualiza los resultados del benchmark
    
    Args:
        results: DataFrame con resultados del benchmark
    """
    plt.figure(figsize=(12, 8))
    
    # Agrupar por tamaño e implementación
    pivot = results.pivot_table(
        index='data_size', 
        columns='implementation', 
        values='avg_time',
        aggfunc='mean'  # Promedio sobre los diferentes períodos
    )
    
    # Gráfico de líneas
    pivot.plot(marker='o', ax=plt.gca())
    
    plt.title('Comparación de rendimiento entre implementaciones de RSI')
    plt.xlabel('Tamaño de datos')
    plt.ylabel('Tiempo de ejecución (segundos)')
    plt.grid(True, alpha=0.3)
    plt.xscale('log')
    plt.yscale('log')
    plt.legend(title='Implementación')
    
    # Guardar gráfico
    plt.tight_layout()
    plt.savefig('rsi_benchmark_results.png')
    print("\nGráfico guardado como 'rsi_benchmark_results.png'")
    
    # También mostrar speedup
    if 'numba' in pivot.columns and 'pandas' in pivot.columns:
        speedup = pivot['pandas'] / pivot['numba']
        print("\nAceleración de Numba vs Pandas:")
        for size, value in speedup.items():
            print(f"  Tamaño {size}: {value:.2f}x más rápido")


def main():
    """Función principal"""
    # Ejecutar benchmark
    results = benchmark_rsi_implementations()
    
    # Visualizar resultados
    plot_benchmark_results(results)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())