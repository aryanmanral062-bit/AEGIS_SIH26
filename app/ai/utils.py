"""
AEGIS Backend - AI Engine Utils
"""
def normalize_value(value: float, min_val: float, max_val: float) -> float:
    """Normalize a value to a 0.0 - 1.0 scale."""
    if value <= min_val: return 0.0
    if value >= max_val: return 1.0
    return (value - min_val) / (max_val - min_val)

def safe_extract(data: dict, key: str, default: float = 0.0) -> float:
    """Safely extract float values from dictionaries."""
    if not data: return default
    try:
        val = data.get(key)
        return float(val) if val is not None else default
    except (ValueError, TypeError):
        return default
