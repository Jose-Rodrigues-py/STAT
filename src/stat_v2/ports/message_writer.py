from abc import ABC, abstractmethod

class ModelUnavailable(Exception):
    pass

class MessageWriter(ABC):
    @abstractmethod
    def write(self, system: str, user: str) -> str: ...