from stat_v2.adapters.in_memory_lead_repository import InMemoryLeadRepository
from stat_v2.domain.lead import Lead
from stat_v2.services.follow_ups import follow_ups_due
from datetime import date

def test_follow_ups_due_returns_only_leads_that_need_one():
    repo = InMemoryLeadRepository()
    due = repo.add(Lead(name="Due", next_contact=date(2026, 11, 28)))
    repo.add(Lead(name="Later", next_contact=date(2026, 12, 20)))
    assert follow_ups_due(repo, date(2026, 11, 28)) == [due]