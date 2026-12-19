"""
AI generated
"""

from collections import namedtuple
from dataclasses import replace
from datetime import date
from itertools import count

import pytest

from stat_v2.adapters.in_memory_draft_repository import InMemoryDraftRepository
from stat_v2.adapters.postgres_draft_repository import PostgresDraftRepository
from stat_v2.adapters.postgres_lead_repository import PostgresLeadRepository
from stat_v2.adapters.postgres_student_repository import PostgresStudentRepository
from stat_v2.domain.draft import DraftStatus, Reason
from stat_v2.domain.lead import Lead

from tests.helpers import make_draft, make_full_draft, make_min_valid_student

World = namedtuple("World", "repo new_student new_lead") # a fixture, a shorthand form of creating a class


@pytest.fixture(params=["memory", "postgres"])
def world(request):
    """A repository, plus ways to get ids of people that really exist.
    The database has foreign keys, so a draft can only point at a real student or lead."""
    if request.param == "memory":
        ids = count(1)
        return World(InMemoryDraftRepository(), lambda: next(ids), lambda: next(ids))
    session = request.getfixturevalue("session")
    students = PostgresStudentRepository(session)
    leads = PostgresLeadRepository(session)
    return World(
        PostgresDraftRepository(session),
        lambda: students.add(make_min_valid_student()).id,
        lambda: leads.add(Lead(name="Ana")).id,
    )


@pytest.fixture
def repo(world):
    return world.repo


@pytest.fixture
def student_id(world):
    return world.new_student()


@pytest.fixture
def lead_id(world):
    return world.new_lead()


def test_add_assigns_an_id(repo, student_id):
    saved = repo.add(make_draft(student_id=student_id))
    assert saved.id is not None


def test_added_draft_can_be_retrieved_by_id(repo, student_id):
    saved = repo.add(make_draft(student_id=student_id))
    assert repo.get(saved.id) == saved


def test_get_returns_none_for_unknown_id(repo):
    assert repo.get(999) is None


def test_get_returns_copy(repo, student_id):
    saved = repo.add(make_draft(student_id=student_id, text="original"))
    fetched = repo.get(saved.id)
    fetched.text = "Mutated"

    assert repo.get(saved.id).text == "original"


def test_add_stores_and_returns_copy(repo, student_id):
    original = make_draft(student_id=student_id, text="original")
    saved = repo.add(original)

    original.text = "Mutated original"
    saved.text = "Mutated saved"

    assert repo.get(saved.id).text == "original"


def test_full_draft_survives_add_and_get_for_a_student(repo, student_id):
    draft = make_full_draft(student_id=student_id)
    saved = repo.add(draft)
    assert repo.get(saved.id) == replace(draft, id=saved.id)


def test_full_draft_survives_add_and_get_for_a_lead(repo, lead_id):
    draft = make_full_draft(student_id=None, lead_id=lead_id, reason=Reason.REACTIVATION)
    saved = repo.add(draft)
    assert repo.get(saved.id) == replace(draft, id=saved.id)


def test_update_persists_change(repo, student_id):
    saved = repo.add(make_draft(student_id=student_id))
    saved.text = "Edited by staff"
    saved.change_status(DraftStatus.REVISED)
    repo.update(saved)

    updated = repo.get(saved.id)
    assert updated.text == "Edited by staff"
    assert updated.status == DraftStatus.REVISED


def test_update_persists_sending(repo, student_id):
    saved = repo.add(make_draft(student_id=student_id))
    saved.mark_sent(date(2026, 12, 17))
    repo.update(saved)

    updated = repo.get(saved.id)
    assert updated.status == DraftStatus.SENT
    assert updated.sent_at == date(2026, 12, 17)


def test_update_only_changes_that_draft(repo, student_id):
    first = repo.add(make_draft(student_id=student_id, reason=Reason.BIRTHDAY))
    second = repo.add(make_draft(student_id=student_id, reason=Reason.OWING))

    first.text = "Changed"
    repo.update(first)

    assert repo.get(second.id) == second


def test_update_raises_key_error_for_unknown_id(repo, student_id):
    with pytest.raises(KeyError):
        repo.update(make_draft(student_id=student_id, id=999))


def test_update_raises_key_error_for_none_id(repo, student_id):
    with pytest.raises(KeyError):
        repo.update(make_draft(student_id=student_id, id=None))


def test_list_all_empty(repo):
    assert repo.list_all() == []


def test_list_all_returns_copies(repo, world):
    first = repo.add(make_draft(student_id=world.new_student(), text="one"))
    second = repo.add(make_draft(student_id=world.new_student(), text="two"))

    items = repo.list_all()
    assert len(items) == 2
    items[0].text = "Mutated"

    assert repo.get(first.id).text == "one"
    assert repo.get(second.id).text == "two"


def test_list_all_ordered_by_id(repo, world):
    first = repo.add(make_draft(student_id=world.new_student()))
    second = repo.add(make_draft(student_id=world.new_student()))
    third = repo.add(make_draft(student_id=world.new_student()))

    third.text = "Third updated"
    repo.update(third)

    assert [item.id for item in repo.list_all()] == [first.id, second.id, third.id]


# --- duplicates: same person + same reason + same send date

def test_duplicate_draft_for_a_student_is_rejected(repo, student_id):
    repo.add(make_draft(student_id=student_id))
    with pytest.raises(ValueError):
        repo.add(make_draft(student_id=student_id, text="a different text"))
    assert len(repo.list_all()) == 1


def test_duplicate_draft_for_a_lead_is_rejected(repo, lead_id):
    repo.add(make_draft(student_id=None, lead_id=lead_id, reason=Reason.FOLLOW_UP))
    with pytest.raises(ValueError):
        repo.add(make_draft(student_id=None, lead_id=lead_id, reason=Reason.FOLLOW_UP))
    assert len(repo.list_all()) == 1


def test_same_person_can_have_a_draft_for_another_reason(repo, student_id):
    repo.add(make_draft(student_id=student_id, reason=Reason.BIRTHDAY))
    repo.add(make_draft(student_id=student_id, reason=Reason.OWING))
    assert len(repo.list_all()) == 2


def test_same_person_and_reason_can_have_a_draft_for_another_date(repo, student_id):
    repo.add(make_draft(student_id=student_id, to_send=date(2026, 12, 17)))
    repo.add(make_draft(student_id=student_id, to_send=date(2027, 12, 17)))
    assert len(repo.list_all()) == 2


def test_different_people_can_have_the_same_reason_and_date(repo, world):
    repo.add(make_draft(student_id=world.new_student()))
    repo.add(make_draft(student_id=world.new_student()))
    assert len(repo.list_all()) == 2


def test_update_cannot_create_a_duplicate(repo, student_id):
    repo.add(make_draft(student_id=student_id, reason=Reason.BIRTHDAY))
    other = repo.add(make_draft(student_id=student_id, reason=Reason.OWING))

    other.reason = Reason.BIRTHDAY
    with pytest.raises(ValueError):
        repo.update(other)