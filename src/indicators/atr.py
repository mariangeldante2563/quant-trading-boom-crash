def calculate_atr(prices, period=14):
    """
    ATR clásico basado en una estructura de precios tipo lista de tuplas/listas
    donde cada elemento debe permitir acceso por índices: [open, high, low, close].
    Se mantiene por compatibilidad con código previo.
    """
    atr_values = []
    for i in range(len(prices)):
        if i < period:
            atr_values.append(None)
            continue

        high = max(prices[i - period + 1:i + 1], key=lambda x: x[1])[1]
        low = min(prices[i - period + 1:i + 1], key=lambda x: x[2])[2]
        close = prices[i - 1][3]

        tr = max(high - low, abs(high - close), abs(low - close))
        atr_values.append(tr)

    # Promedio simple de True Range
    atr = [None] * period + [sum(atr_values[i - period + 1:i + 1]) / period for i in range(period - 1, len(atr_values))]

    return atr

def get_atr(prices, period=14):
    atr = calculate_atr(prices, period)
    return atr[-1] if atr else None


# --- Nuevas utilidades DataFrame-friendly ---
def atr_from_dataframe(df, period: int = 14, high_col: str = 'high_price', low_col: str = 'low_price', close_col: str = 'close_price'):
    """
    Calcula ATR (Average True Range) a partir de un DataFrame con columnas de OHLC.

    Args:
        df: DataFrame con columnas de OHLC
        period: Período para el cálculo del ATR
        high_col, low_col, close_col: Nombres de columnas en el DataFrame

    Returns:
        Serie de ATR (pandas Series) alineada con el índice del DataFrame
    """
    import pandas as pd
    import numpy as np

    if df is None or df.empty:
        return pd.Series(dtype=float)

    high = df[high_col].astype(float)
    low = df[low_col].astype(float)
    close = df[close_col].astype(float)

    prev_close = close.shift(1)
    tr1 = (high - low).abs()
    tr2 = (high - prev_close).abs()
    tr3 = (low - prev_close).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

    # ATR como media móvil exponencial (Wilder) para mayor suavidad
    atr = tr.ewm(alpha=1/period, adjust=False, min_periods=period).mean()
    return atr