"""
AEGIS Backend - Base Provider
"""
from abc import ABC, abstractmethod

class BaseProvider(ABC):
    @abstractmethod
    async def send(self, recipient: str, subject: str, message: str) -> bool:
        pass
