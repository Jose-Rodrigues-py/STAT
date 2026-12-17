from datetime import date
from stat_v2.domain.lead import Lead
from stat_v2.ports.lead_repository import LeadRepository

def reactivate(lost_since: date, repo: LeadRepository) -> list[Lead]:
    return [
        lead for lead in repo.list_all()
        if lead.is_lost() and not lead.reactivation_sent and lead.phone and lead.last_contact is not None and lead.last_contact >= lost_since
    ]

def follow_ups_due(repo: LeadRepository, today: date) -> list[Lead]:
    return [lead for lead in repo.list_all() if lead.needs_followup(today)]

def send_reactivations(lost_since: date, repo: LeadRepository, sender) -> list[Lead]:
    sent = []
    for lead in reactivate(lost_since, repo):
        try:
            sender.send(lead)
        except Exception:
            continue      
        lead.mark_reactivation_sent()
        repo.update(lead)
        sent.append(lead)
    return sent