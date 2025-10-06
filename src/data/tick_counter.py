def count_ticks(price_initial, price_final):
    """
    Calculate the number of ticks based on the initial and final price.

    Parameters:
    price_initial (float): The initial price.
    price_final (float): The final price.

    Returns:
    int: The number of ticks.
    """
    tick_size = 0.01
    price_movement = abs(price_final - price_initial)
    return int(price_movement / tick_size)

def significant_tick_event(tick_count):
    """
    Determine if a significant tick event has occurred based on the tick count.

    Parameters:
    tick_count (int): The number of ticks.

    Returns:
    bool: True if a significant event has occurred, False otherwise.
    """
    if tick_count >= 1000:  # Threshold for Boom 1000
        return True
    elif tick_count >= 500:  # Threshold for Crash 500
        return True
    return False

def log_tick_event(price, timestamp):
    """
    Log the tick event with price and timestamp.

    Parameters:
    price (float): The price at which the event occurred.
    timestamp (str): The timestamp of the event.
    """
    # Here you would implement the logic to log the event, e.g., saving to a database or file
    print(f"Tick event logged: Price: {price}, Time: {timestamp}")