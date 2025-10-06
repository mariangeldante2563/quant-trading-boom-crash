"""
Módulo optimizado para cálculo de RSI (Relative Strength Index)
Incluye tres implementaciones:
1. calculate_rsi_pandas: Usa pandas para el cálculo (mejor para DataFrames)
2. calculate_rsi_numpy: Usa numpy para el cálculo (mejor para arrays)
3. calculate_rsi_numba: Usa numba para el cálculo (máxima eficiencia, ideal para procesamiento en tiempo real)
"""

import pandas as pd
import numpy as np
from typing import Union, Optional

try:
    from numba import jit  # type: ignore
    NUMBA_AVAILABLE = True
except Exception:
    NUMBA_AVAILABLE = False
    # Mensaje discreto para no romper en entornos sin numba
    # print("Numba no está disponible. Para mejor rendimiento, instale numba: pip install numba")

def calculate_rsi_pandas(data: pd.DataFrame, period: int = 14, price_col: str = 'close') -> pd.Series:
    """
    Calcula el RSI utilizando pandas
    
    Args:
        data: DataFrame con datos de precio
        period: Período para el cálculo (default 14)
        price_col: Nombre de la columna que contiene los precios
    
    Returns:
        Serie de pandas con los valores de RSI
    """
    delta = data[price_col].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()

    # Evitar división por cero
    loss = loss.replace(0, np.finfo(float).eps)
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))

    return rsi

def calculate_rsi_numpy(prices: np.ndarray, period: int = 14) -> Union[float, np.ndarray]:
    """
    Calcula el RSI utilizando numpy (más eficiente para arrays)
    
    Esta implementación está altamente optimizada para rendimiento:
    1. Evita bucles en Python donde sea posible
    2. Utiliza operaciones vectorizadas de numpy
    3. Maneja casos especiales como divisiones por cero
    
    Args:
        prices: Array de numpy con los precios
        period: Período para el cálculo (default 14)
    
    Returns:
        El último valor de RSI si se requiere un solo valor,
        o el array completo de RSI si se necesitan todos los valores
    """
    # Asegurar que sea un numpy array
    prices = np.asarray(prices, dtype=float)
    
    # Pre-asignar array de resultados con NaN
    rsi = np.full_like(prices, np.nan)
    
    # Necesitamos al menos period+1 valores para calcular un RSI
    if len(prices) <= period:
        return rsi
    
    # Calcular cambios de precio de manera vectorizada
    deltas = np.diff(prices)
    
    # Separar ganancias y pérdidas
    gains = np.maximum(deltas, 0)
    losses = -np.minimum(deltas, 0)
    
    # Inicializar medias móviles para la primera ventana
    avg_gain = np.array([np.mean(gains[:period])])
    avg_loss = np.array([np.mean(losses[:period])])
    
    # Calcular primer valor de RSI
    if avg_loss[0] != 0:
        rs = avg_gain[0] / avg_loss[0]
    else:
        rs = np.inf
    rsi[period] = 100 - (100 / (1 + rs))
    
    # Vectorizar cálculo para el resto de valores
    # Usando máscaras para evitar divisiones por cero
    for i in range(period + 1, len(prices)):
        avg_gain = np.append(avg_gain, (avg_gain[-1] * (period - 1) + gains[i - 1]) / period)
        avg_loss = np.append(avg_loss, (avg_loss[-1] * (period - 1) + losses[i - 1]) / period)
        
        if avg_loss[-1] != 0:
            rs = avg_gain[-1] / avg_loss[-1]
        else:
            rs = np.inf
        
        rsi[i] = 100 - (100 / (1 + rs))
    
    return rsi


if NUMBA_AVAILABLE:
    @jit(nopython=True)
    def _numba_calculate_rsi(prices, period):
        """
        Implementación JIT-compilada del cálculo de RSI usando Numba.
        Esta función es para uso interno, llamada desde calculate_rsi_numba.
        
        Args:
            prices: Array con precios (numpy array)
            period: Período para el cálculo
        
        Returns:
            Array con valores de RSI
        """
        # Pre-asignar arrays
        rsi = np.full(len(prices), np.nan)
        gains = np.zeros(len(prices))
        losses = np.zeros(len(prices))
        
        # Calcular cambios
        for i in range(1, len(prices)):
            change = prices[i] - prices[i-1]
            if change > 0:
                gains[i] = change
            elif change < 0:
                losses[i] = -change
        
        # Inicializar medias
        avg_gain = np.mean(gains[1:period+1])
        avg_loss = np.mean(losses[1:period+1])
        
        # Calcular primer RSI
        if avg_loss != 0:
            rs = avg_gain / avg_loss
        else:
            rs = 1000000.0  # Simular infinito
        rsi[period] = 100.0 - (100.0 / (1.0 + rs))
        
        # Calcular resto de RSI
        for i in range(period+1, len(prices)):
            avg_gain = ((avg_gain * (period-1)) + gains[i]) / period
            avg_loss = ((avg_loss * (period-1)) + losses[i]) / period
            
            if avg_loss != 0:
                rs = avg_gain / avg_loss
            else:
                rs = 1000000.0  # Simular infinito
            
            rsi[i] = 100.0 - (100.0 / (1.0 + rs))
        
        return rsi
    
    def calculate_rsi_numba(prices, period=14):
        """
        Calcula el RSI usando implementación compilada con Numba.
        Esta es la implementación más rápida, ideal para cálculos en tiempo real.
        
        Args:
            prices: Array o lista de precios
            period: Período para el cálculo (default 14)
        
        Returns:
            Array con valores de RSI
        """
        prices_array = np.asarray(prices, dtype=np.float64)
        return _numba_calculate_rsi(prices_array, period)


# Alias por defecto - usamos la implementación más eficiente disponible
if NUMBA_AVAILABLE:
    calculate_rsi = calculate_rsi_numba
else:
    calculate_rsi = calculate_rsi_numpy  # Caemos en numpy como segunda opción

def add_rsi_to_dataframe(data: pd.DataFrame, period: int = 14, price_col: str = 'close') -> pd.DataFrame:
    """
    Añade una columna de RSI al DataFrame
    
    Args:
        data: DataFrame con datos de precio
        period: Período para el cálculo (default 14)
        price_col: Nombre de la columna que contiene los precios
    
    Returns:
        DataFrame con la columna 'RSI' añadida
    """
    data['RSI'] = calculate_rsi_pandas(data, period, price_col)
    return data

def get_last_rsi(prices: Union[pd.DataFrame, np.ndarray], period: int = 14) -> Optional[float]:
    """
    Obtiene el último valor de RSI de una serie de precios
    
    Args:
        prices: DataFrame o array con datos de precios
        period: Período para el cálculo (default 14)
    
    Returns:
        Último valor de RSI o None si no hay suficientes datos
    """
    if isinstance(prices, pd.DataFrame):
        if 'close' in prices.columns:
            rsi = calculate_rsi_pandas(prices, period)
            return rsi.iloc[-1] if not rsi.empty and not pd.isna(rsi.iloc[-1]) else None
        else:
            return None
    else:
        # Asumir que es un array o lista
        if len(prices) > period:
            rsi = calculate_rsi_numpy(prices, period)
            return rsi[-1] if not np.isnan(rsi[-1]) else None
        else:
            return None