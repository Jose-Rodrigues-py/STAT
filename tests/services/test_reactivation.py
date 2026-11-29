from stat_v2.adapters.in_memory_lead_repository import InMemoryLeadRepository
from stat_v2.domain.lead import Lead, LeadStatus
from stat_v2.services.reactivation import reactivate

def test_reactivation_returns_only_lost_leads():
    repo = InMemoryLeadRepository()
    lost = repo.add(Lead(name="lost", status=LeadStatus.LOST))
    repo.add(Lead(name = "open", status = LeadStatus.SCHEDULING))
    repo.add(Lead(name = "won", status = LeadStatus.CLOSED))
    assert reactivate(repo) == [lost]