#!/usr/bin/env python3
"""
Clase TickCounter avanzada para analizar ticks de Deriv
Incluye lógica para detectar patrones en BOOM1000 y CRASH500
"""

from datetime import datetime, timedelta, timezone
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TickCounter:
    """
    Contador de ticks avanzado con detección de patrones
    Utilizado para analizar movimientos en BOOM1000 y CRASH500
    """
    
    def __init__(self, db_connector=None, boom_threshold: int = 1000, crash_threshold: int = 500):
        """
        Inicializa el contador de ticks
        
        Args:
            db_connector: Conector a la base de datos MySQL (opcional)
            boom_threshold: Umbral de ticks para eventos significativos en BOOM
            crash_threshold: Umbral de ticks para eventos significativos en CRASH
        """
        self.db = db_connector
        self.boom_threshold = boom_threshold
        self.crash_threshold = crash_threshold
        
        # Contadores actuales
        self.boom_ticks = 0
        self.crash_ticks = 0
        
        # Precios anteriores
        self.last_boom_price = None
        self.last_crash_price = None
        
        # Historial de ticks (últimos 100)
        self.boom_tick_history = []
        self.crash_tick_history = []
        
        # Eventos significativos
        self.boom_events = []
        self.crash_events = []
        
        # Patrones detectados
        self.boom_patterns = []
        self.crash_patterns = []
        
        logger.info("TickCounter inicializado correctamente")
    
    def process_boom_tick(self, price: float) -> Dict[str, Any]:
        """
        Procesa un tick de BOOM1000
        
        Args:
            price: Precio actual del tick
            
        Returns:
            Diccionario con información del tick procesado
        """
        # Si es el primer tick, inicializar
        if self.last_boom_price is None:
            self.last_boom_price = price
            return {"price": price, "ticks": 0, "significant": False}
            
        # Calcular diferencia en ticks
        tick_size = 0.01  # Tamaño del tick para BOOM1000
        price_diff = price - self.last_boom_price
        ticks_diff = abs(int(price_diff / tick_size))
        
        # Actualizar contadores
        if price_diff > 0:
            self.boom_ticks += ticks_diff
        else:
            self.boom_ticks = 0
            
        # Registrar en historial
        timestamp = datetime.now(timezone.utc)
        tick_info = {
            "timestamp": timestamp,
            "price": price,
            "price_prev": self.last_boom_price,
            "price_diff": price_diff,
            "ticks": ticks_diff,
            "counter": self.boom_ticks
        }
        
        # Mantener historial acotado
        self.boom_tick_history.append(tick_info)
        if len(self.boom_tick_history) > 100:
            self.boom_tick_history.pop(0)
            
        # Comprobar si es un evento significativo
        is_significant = False
        if self.boom_ticks >= self.boom_threshold:
            is_significant = True
            event = {
                "timestamp": timestamp,
                "price": price,
                "ticks": self.boom_ticks,
                "type": "BOOM_SPIKE"
            }
            self.boom_events.append(event)
            logger.info(f"EVENTO SIGNIFICATIVO BOOM: {self.boom_ticks} ticks - Precio: {price}")
            
            # Resetear contador después del evento
            self.boom_ticks = 0
        
        # Actualizar precio anterior
        self.last_boom_price = price
        
        # Devolver información del tick
        return {
            "price": price,
            "ticks": self.boom_ticks,
            "significant": is_significant,
            "timestamp": timestamp
        }
    
    def process_crash_tick(self, price: float) -> Dict[str, Any]:
        """
        Procesa un tick de CRASH500
        
        Args:
            price: Precio actual del tick
            
        Returns:
            Diccionario con información del tick procesado
        """
        # Si es el primer tick, inicializar
        if self.last_crash_price is None:
            self.last_crash_price = price
            return {"price": price, "ticks": 0, "significant": False}
            
        # Calcular diferencia en ticks
        tick_size = 0.01  # Tamaño del tick para CRASH500
        price_diff = price - self.last_crash_price
        ticks_diff = abs(int(price_diff / tick_size))
        
        # Actualizar contadores
        if price_diff < 0:
            self.crash_ticks += ticks_diff
        else:
            self.crash_ticks = 0
            
        # Registrar en historial
        timestamp = datetime.now(timezone.utc)
        tick_info = {
            "timestamp": timestamp,
            "price": price,
            "price_prev": self.last_crash_price,
            "price_diff": price_diff,
            "ticks": ticks_diff,
            "counter": self.crash_ticks
        }
        
        # Mantener historial acotado
        self.crash_tick_history.append(tick_info)
        if len(self.crash_tick_history) > 100:
            self.crash_tick_history.pop(0)
            
        # Comprobar si es un evento significativo
        is_significant = False
        if self.crash_ticks >= self.crash_threshold:
            is_significant = True
            event = {
                "timestamp": timestamp,
                "price": price,
                "ticks": self.crash_ticks,
                "type": "CRASH_DROP"
            }
            self.crash_events.append(event)
            logger.info(f"EVENTO SIGNIFICATIVO CRASH: {self.crash_ticks} ticks - Precio: {price}")
            
            # Resetear contador después del evento
            self.crash_ticks = 0
        
        # Actualizar precio anterior
        self.last_crash_price = price
        
        # Devolver información del tick
        return {
            "price": price,
            "ticks": self.crash_ticks,
            "significant": is_significant,
            "timestamp": timestamp
        }
    
    def get_boom_events(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Obtiene los últimos eventos significativos de BOOM"""
        return self.boom_events[-limit:]
    
    def get_crash_events(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Obtiene los últimos eventos significativos de CRASH"""
        return self.crash_events[-limit:]
        
    def get_summary(self) -> Dict[str, Any]:
        """Obtiene un resumen del estado actual de los contadores"""
        return {
            "boom_ticks": self.boom_ticks,
            "crash_ticks": self.crash_ticks,
            "boom_last_price": self.last_boom_price,
            "crash_last_price": self.last_crash_price,
            "boom_events_count": len(self.boom_events),
            "crash_events_count": len(self.crash_events)
        }
    
    def save_to_database(self, symbol_id: int, tick_info: Dict[str, Any]) -> bool:
        """
        Guarda información de ticks en la base de datos
        
        Args:
            symbol_id: ID del símbolo en la base de datos
            tick_info: Información del tick a guardar
            
        Returns:
            True si se guardó correctamente, False en caso contrario
        """
        if self.db is None:
            logger.warning("No hay conexión a la base de datos para guardar ticks")
            return False
            
        try:
            query = """
            INSERT INTO tick_counter (
                symbol_id, timestamp, price_from, price_to, tick_count,
                direction, significant_event, spike_pattern
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            params = (
                symbol_id,
                tick_info["timestamp"],
                tick_info.get("price_prev", 0),
                tick_info["price"],
                tick_info.get("ticks", 0),
                "UP" if tick_info["price"] > tick_info.get("price_prev", 0) else "DOWN",
                1 if tick_info.get("significant", False) else 0,
                "BOOM_SPIKE" if symbol_id == 1 else "CRASH_DROP"
            )
            
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                conn.commit()
                
            return True
            
        except Exception as e:
            logger.error(f"Error guardando tick en base de datos: {e}")
            return False