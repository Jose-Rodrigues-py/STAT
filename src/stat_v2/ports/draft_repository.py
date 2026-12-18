from abc import ABC, abstractmethod
from stat_v2.domain.draft import Draft

class DraftRepository(ABC):
    @abstractmethod
    def add(self, draft: Draft) -> Draft:
        """Store a new draft and return it with its id assigned."""

    @abstractmethod
    def get(self, draft_id: int) -> Draft | None:
        """Return the draft, or None if it doesn't exist."""

    @abstractmethod
    def list_all(self) -> list[Draft]:
        """Return every draft."""

    @abstractmethod
    def update(self, draft: Draft) -> None:
        """ Update information regarding a draft """