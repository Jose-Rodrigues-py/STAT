from datetime import date
from stat_v2.domain.lead import Lead
from stat_v2.ports.lead_repository import LeadRepository

def follow_ups_due(repo: LeadRepository, today: date) -> list[Lead]:
    return [lead for lead in repo.list_all_open() if lead.needs_followup(today)]
