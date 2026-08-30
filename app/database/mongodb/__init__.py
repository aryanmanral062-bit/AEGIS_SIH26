"""
MongoDB package.
Re-exports the most commonly used symbols so callers can write:
    from app.database.mongodb import get_database
"""

from app.database.mongodb.connection import (
    close_mongodb_connection,
    connect_to_mongodb,
    get_client,
    get_database,
)

__all__ = [
    "connect_to_mongodb",
    "close_mongodb_connection",
    "get_database",
    "get_client",
]
