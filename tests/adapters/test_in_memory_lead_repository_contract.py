import pytest
from datetime import date
from dataclasses import replace

from stat_v2.adapters.postgres_lead_repository import PostgresLeadRepository
from stat_v2.adapters.in_memory_lead_repository import InMemoryLeadRepository
from stat_v2.domain.lead import Lead
from stat_v2.domain.contact import Contact, CommunicationChannel
from stat_v2.domain.comment import Comment

from tests.helpers import make_full_lead, make_lead

@pytest.fixture(params=["memory", "postgres"])
def repo(request):
    if request.param == "memory":
        return InMemoryLeadRepository()
    session = request.getfixturevalue("session")
    return PostgresLeadRepository(session)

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

def test_full_lead_survives_add_and_get(repo):
    lead = make_full_lead()
    saved = repo.add(lead)
    assert saved.id is not None
    assert repo.get(saved.id) == replace(lead, id=saved.id)

def test_children_keep_their_order(repo):
    later_contact = Contact(date(2026, 9, 19), CommunicationChannel.PHONE, True)
    earlier_contact = Contact(date(2026, 9, 9), CommunicationChannel.EMAIL, False)
    later_note = Comment("later", date(2026, 9, 19))
    earlier_note = Comment("earlier", date(2026, 9, 9))
    lead = make_full_lead(contacts=[later_contact, earlier_contact], comments=[later_note, earlier_note],)

    saved = repo.add(lead)
    fetched = repo.get(saved.id)

    for result in (saved, fetched):
        assert result.contacts == [later_contact, earlier_contact]
        assert result.comments == [later_note, earlier_note]

def test_update_replaces_children(repo):
    saved = repo.add(make_full_lead())      # two contacts, two comments
    kept_contact = saved.contacts[0]
    kept_comment = saved.comments[0]

    saved.contacts = [kept_contact]
    saved.comments = [kept_comment]
    repo.update(saved)

    fetched = repo.get(saved.id)
    assert fetched.contacts == [kept_contact]
    assert fetched.comments == [kept_comment]


def test_update_adds_a_contact(repo):
    saved = repo.add(make_full_lead())
    new_contact = Contact(date(2026, 11, 2), CommunicationChannel.WHATSAPP, True)

    saved.contacts.append(new_contact)
    repo.update(saved)

    fetched = repo.get(saved.id)
    assert len(fetched.contacts) == 3
    assert fetched.contacts[-1] == new_contact


def test_reactivation_sent_flag_round_trips(repo):
    lead = repo.add(make_lead())
    lead.mark_reactivation_sent()
    repo.update(lead)
    assert repo.get(lead.id).reactivation_sent == True