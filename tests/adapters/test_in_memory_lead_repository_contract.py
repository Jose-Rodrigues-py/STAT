# just add Postgres later and it will check both repos
# run with: pytest -v

import pytest
from stat_v2.adapters.in_memory_lead_repository import InMemoryLeadRepository
from stat_v2.domain.lead import Lead


@pytest.fixture(params=[InMemoryLeadRepository])
def repo(request):
    return request.param()

def test_added_lead_can_be_retrieved_by_id(repo):
    saved = repo.add(Lead(name="Ana"))
    assert repo.get(saved.id) == saved

def test_get_returns_none_for_unknown_id(repo):
    assert repo.get(999) is None

def test_get_returns_copy(repo):
    saved = repo.add(Lead(name="Ana"))
    fetched = repo.get(saved.id)
    assert fetched is not None
    fetched.name = "Mutated"

    re_fetched = repo.get(saved.id)
    assert re_fetched is not None
    assert re_fetched.name == "Ana"

def test_add_stores_and_returns_copy(repo):
    original = Lead(name="Ana")
    saved = repo.add(original)

    original.name = "Mutated Original"
    saved.name = "Mutated Saved"

    stored = repo.get(saved.id)
    assert stored is not None
    assert stored.name == "Ana"

def test_update_persists_change(repo):
    saved = repo.add(Lead(name="Ana"))
    saved.name = "Updated Ana"
    repo.update(saved)

    updated = repo.get(saved.id)
    assert updated is not None
    assert updated.name == "Updated Ana"

def test_update_raises_key_error_for_unknown_id(repo):
    with pytest.raises(KeyError):
        repo.update(Lead(name="x", id=999))

def test_update_raises_key_error_for_none_id(repo):
    with pytest.raises(KeyError):
        repo.update(Lead(name="x", id=None))

def test_list_all_empty(repo):
    assert repo.list_all() == []

def test_list_all_returns_copies(repo):
    first = repo.add(Lead(name="Ana"))
    second = repo.add(Lead(name="Ben"))

    items = repo.list_all()
    assert len(items) == 2
    items[0].name = "Mutated"

    assert repo.get(first.id).name == "Ana"
    assert repo.get(second.id).name == "Ben"

def test_list_all_ordered_by_id(repo):
    first = repo.add(Lead(name="First"))
    second = repo.add(Lead(name="Second"))
    third = repo.add(Lead(name="Third"))

    third.name = "Third Updated"
    repo.update(third)

    items = repo.list_all()
    assert [item.id for item in items] == [first.id, second.id, third.id]