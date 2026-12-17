from datetime import date, timedelta

import pytest

# adjust imports to your project layout
from stat_v2.domain.lead import Contact, CommunicationChannel, Lead, LeadStatus
from stat_v2.services.leads import follow_ups_due, send_reactivations
from stat_v2.adapters.in_memory_lead_repository import InMemoryLeadRepository
from tests.helpers import make_lead, candidates, SINCE, FakeSender

# --- inclusion

def test_lost_lead_with_phone_and_recent_contact_is_a_candidate():
    assert candidates(make_lead("eligible")) == ["eligible"]

@pytest.mark.parametrize(
    "last_contact, expected",
    [
        pytest.param(SINCE - timedelta(days=1), False, id="day_before_excluded"),
        pytest.param(SINCE, True, id="same_day_included"),
        pytest.param(SINCE + timedelta(days=1), True, id="day_after_included"),
    ],
)
def test_contact_date_boundary(last_contact: date, expected: bool):
    result = candidates(make_lead("ana", contact_dates=(last_contact,)))
    assert (result == ["ana"]) is expected


def test_uses_most_recent_contact_regardless_of_order():
    # documents how last_contact is computed: must be max(), not the last item
    lead = make_lead("ana", contact_dates=(SINCE + timedelta(days=5), SINCE - timedelta(days=100)))
    assert candidates(lead) == ["ana"]

# --- exclusion

@pytest.mark.parametrize(
    "lead",
    [
        pytest.param(make_lead(phone=None), id="phone_none"),
        pytest.param(make_lead(phone=""), id="phone_empty_string"),
        pytest.param(make_lead(contact_dates=()), id="no_contacts"),
        pytest.param(
            make_lead(contact_dates=(SINCE - timedelta(days=30),)),
            id="only_old_contacts",
        ),
    ],
)
def test_lost_lead_failing_a_requirement_is_excluded(lead: Lead):
    assert candidates(lead) == []


@pytest.mark.parametrize("status", [s for s in LeadStatus if s != LeadStatus.LOST])
def test_non_lost_leads_are_never_candidates(status: LeadStatus):
    assert candidates(make_lead(status=status)) == []

# --- whole-repo behaviour

def test_empty_repo_returns_empty_list():
    assert candidates() == []


def test_mixed_repo_returns_only_eligible_leads():
    result = candidates(
        make_lead("eligible_1"),
        make_lead("no_phone", phone=None),
        make_lead("not_lost", status=LeadStatus.NEW),
        make_lead("eligible_2", contact_dates=(SINCE + timedelta(days=3),)),
        make_lead("too_old", contact_dates=(SINCE - timedelta(days=60),)),
    )
    assert sorted(result) == ["eligible_1", "eligible_2"]


def test_lead_with_reactivation_sent_is_excluded():
    already_sent = make_lead("already_sent")
    already_sent.mark_reactivation_sent()
    pending = make_lead("pending", phone="+351910000001")
    assert candidates(already_sent, pending) == ["pending"]


def test_send_twice_calls_sender_once_per_lead():
    repo = InMemoryLeadRepository()
    repo.add(make_lead("ana"))
    repo.add(make_lead("rui", phone="+351910000001"))
    sender = FakeSender()

    send_reactivations(SINCE, repo, sender)
    send_reactivations(SINCE, repo, sender)

    assert sorted(sender.sent) == ["ana", "rui"]

def test_follow_ups_due_returns_only_leads_that_need_one():
    repo = InMemoryLeadRepository()
    due = repo.add(Lead(name="Due", next_contact=date(2026, 11, 28)))
    repo.add(Lead(name="Later", next_contact=date(2026, 12, 20)))
    assert follow_ups_due(repo, date(2026, 11, 28)) == [due]