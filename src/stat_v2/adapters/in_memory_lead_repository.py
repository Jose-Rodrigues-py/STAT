from copy import deepcopy

from stat_v2.domain.lead import Lead
from stat_v2.ports.lead_repository import LeadRepository

class InMemoryLeadRepository(LeadRepository):
    def __init__(self) -> None:
        self._leads: dict[int, Lead] = {}
        self._next_id = 1

    def add(self, lead: Lead) -> Lead:
        entity = deepcopy(lead)
        entity.id = self._next_id
        self._next_id += 1
        self._leads[entity.id] = entity
        return deepcopy(entity)

    def get(self, lead_id: int) -> Lead | None:
        lead = self._leads.get(lead_id)
        return deepcopy(lead) if lead is not None else None

    def list_all(self) -> list[Lead]:
        ordered = sorted(self._leads.values(), key=lambda item: item.id or 0)
        return [deepcopy(item) for item in ordered]

    def update(self, lead: Lead) -> None:
        if lead.id is None or lead.id not in self._leads:
            raise KeyError(f"Lead {lead.id} does not exist")
        self._leads[lead.id] = deepcopy(lead)