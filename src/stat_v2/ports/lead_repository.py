# src/stat_v2/ports/lead_repository.py
from abc import ABC, abstractmethod
from stat_v2.domain.lead import Lead

class LeadRepository(ABC):
    @abstractmethod
    def add(self, lead: Lead) -> Lead:
        """Store a new lead and return it with its id assigned."""

    @abstractmethod
    def get(self, lead_id: int) -> Lead | None:
        """Return the lead, or None if it doesn't exist."""

    @abstractmethod
    def list_all(self) -> list[Lead]:
        """Return every lead."""

    @abstractmethod
    def update(self, lead: Lead) -> None:
        """Persist changes to an existing lead."""