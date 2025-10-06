def format_timestamp(timestamp):
    from datetime import datetime
    return datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')

def log_message(message, log_file='app.log'):
    with open(log_file, 'a') as f:
        f.write(f"{format_timestamp(time.time())} - {message}\n")

def handle_error(error):
    log_message(f"Error: {error}")
    return {"success": False, "error": str(error)}

def calculate_ticks(price_start, price_end):
    return int((price_end - price_start) / 0.01)