from stat_v2.domain.lead import Lead
from stat_v2.ports.lead_repository import LeadRepository

class InMemoryLeadRepository(LeadRepository):
    def __init__(self) -> None:
        self._leads: dict[int, Lead] = {}
        self._next_id = 1

    def add(self, lead: Lead) -> Lead:
        lead.id = self._next_id
        self._leads[lead.id] = lead
        self._next_id += 1
        return lead

    def get(self, lead_id: int) -> Lead | None:
        return self._leads.get(lead_id)

    def list_all(self) -> list[Lead]:
        return list(self._leads.values())

    def update(self, lead: Lead) -> None:
        if lead.id is None or lead.id not in self._leads:
            raise KeyError(f"Lead {lead.id} does not exist")
        self._leads[lead.id] = lead