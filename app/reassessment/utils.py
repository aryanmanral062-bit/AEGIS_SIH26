"""
AEGIS Backend - Reassessment Utils
"""
def generate_version_string(previous_version: str) -> str:
    """Bumps version string, e.g., v1.0 -> v1.1"""
    try:
        prefix, minor = previous_version.split(".")
        return f"{prefix}.{int(minor) + 1}"
    except:
        return "v1.1"
