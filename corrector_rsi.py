#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
sys.path.append(".")
import pandas as pd
import numpy as np
from src.trading_system_manager import TradingSystemManager

def calculate_rsi(prices, period=14):
    """Calcula RSI directamente con una serie de precios"""
    deltas = np.diff(prices)
    seed = deltas[:period+1]
    up = seed[seed>=0].sum()/period
    down = -seed[seed<0].sum()/period
    if down == 0:
        return np.ones_like(prices) * 100
    rs = up/down
    rsi = np.zeros_like(prices)
    rsi[:period] = 100. - 100./(1.+rs)
    
    for i in range(period, len(prices)):
        delta = deltas[i-1]  # El precio en i vs el precio en i-1
        if delta > 0:
            upval = delta
            downval = 0.
        else:
            upval = 0.
            downval = -delta
        
        up = (up*(period-1) + upval)/period
        down = (down*(period-1) + downval)/period
        
        if down == 0:
            rs = 100
        else:
            rs = up/down
        rsi[i] = 100. - 100./(1.+rs)
    
    return rsi

def update_rsi_data():
    manager = TradingSystemManager()
    connector = manager.mysql_connector
    
    # Obtener datos de precio para BOOM1000
    boom_prices = connector.execute_query_df("""
        SELECT close_price, timestamp FROM price_data 
        WHERE symbol_id = 1 
        ORDER BY timestamp DESC 
        LIMIT 50
    """)
    
    # Calcular RSI para BOOM1000
    if not boom_prices.empty:
        boom_prices = boom_prices.sort_values("timestamp")
        boom_prices["rsi"] = calculate_rsi(boom_prices["close_price"].values, period=21)
        
        # Obtener el último RSI calculado
        last_boom_rsi = boom_prices.iloc[-1]["rsi"]
        print(f"BOOM1000 - Último RSI calculado: {last_boom_rsi:.2f}")
        
        # Guardar RSI en la tabla technical_indicators
        indicator_id = connector.insert_technical_indicator(
            symbol_id=1,
            indicator_type="RSI",
            value=float(last_boom_rsi),
            timeframe="1m"
        )
        print(f"RSI para BOOM1000 guardado con ID: {indicator_id}")
    else:
        print("No hay datos de precio para BOOM1000")
    
    # Obtener datos de precio para CRASH500
    crash_prices = connector.execute_query_df("""
        SELECT close_price, timestamp FROM price_data 
        WHERE symbol_id = 2 
        ORDER BY timestamp DESC 
        LIMIT 50
    """)
    
    # Calcular RSI para CRASH500
    if not crash_prices.empty:
        crash_prices = crash_prices.sort_values("timestamp")
        crash_prices["rsi"] = calculate_rsi(crash_prices["close_price"].values, period=21)
        
        # Obtener el último RSI calculado
        last_crash_rsi = crash_prices.iloc[-1]["rsi"]
        print(f"CRASH500 - Último RSI calculado: {last_crash_rsi:.2f}")
        
        # Guardar RSI en la tabla technical_indicators
        indicator_id = connector.insert_technical_indicator(
            symbol_id=2,
            indicator_type="RSI",
            value=float(last_crash_rsi),
            timeframe="1m"
        )
        print(f"RSI para CRASH500 guardado con ID: {indicator_id}")
    else:
        print("No hay datos de precio para CRASH500")

if __name__ == "__main__":
    print("🔄 Actualizando RSI...")
    update_rsi_data()
    print("✅ Actualización RSI completada")
