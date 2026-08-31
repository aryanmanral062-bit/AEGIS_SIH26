"""
AEGIS Backend - Relocation Utils
"""
def calculate_remaining(total: int, allocated: int) -> int:
    """Safe calculation of remaining population or capacity."""
    return max(0, total - allocated)
