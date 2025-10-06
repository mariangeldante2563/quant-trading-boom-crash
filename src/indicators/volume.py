def calculate_tick_volume(price_data):
    tick_volume = []
    for i in range(1, len(price_data)):
        movement = price_data[i] - price_data[i - 1]
        ticks = movement / 0.01
        tick_volume.append(ticks)
    return tick_volume

def analyze_volume(tick_volume):
    if not tick_volume:
        return 0.0, 0.0, 0.0
    average_volume = sum(tick_volume) / max(len(tick_volume), 1)
    high_volume_threshold = average_volume * 1.5
    low_volume_threshold = average_volume * 0.5
    return average_volume, high_volume_threshold, low_volume_threshold

def get_volume_metrics(price_data):
    tick_volume = calculate_tick_volume(price_data)
    average_volume, high_volume_threshold, low_volume_threshold = analyze_volume(tick_volume)
    return {
        "tick_volume": tick_volume,
        "average_volume": average_volume,
        "high_volume_threshold": high_volume_threshold,
        "low_volume_threshold": low_volume_threshold
    }