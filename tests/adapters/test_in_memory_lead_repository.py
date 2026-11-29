from stat_v2.adapters.in_memory_lead_repository import InMemoryLeadRepository
from stat_v2.domain.lead import Lead

def test_added_lead_can_be_retrieved_by_id():
    repo = InMemoryLeadRepository()
    saved = repo.add(Lead(name="Ana"))
    assert repo.get(saved.id) == saved

def test_get_returns_none_for_unknown_id():
    assert InMemoryLeadRepository().get(999) is None