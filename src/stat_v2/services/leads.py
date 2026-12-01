from datetime import date
from stat_v2.domain.lead import Lead
from stat_v2.ports.lead_repository import LeadRepository

def reactivate(repo: LeadRepository) -> list[Lead]:
    return [lead for lead in repo.list_all() if not lead.is_not_lost()]

def follow_ups_due(repo: LeadRepository, today: date) -> list[Lead]:
    return [lead for lead in repo.list_all() if lead.needs_followup(today)]
