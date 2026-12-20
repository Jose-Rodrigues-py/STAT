"""
AI generated
"""

from datetime import date
import pytest

from stat_v2.domain.draft import Draft, DraftStatus, Reason

TODAY = date(2026, 12, 17)


def make_draft(**overrides) -> Draft:
    values = dict(
        to_send=TODAY,
        created_at=date(2026, 12, 16),
        reason=Reason.BIRTHDAY,
        text="Parabéns!",
        student_id=1,
    )
    values.update(overrides)
    return Draft(**values)


# --- creation

def test_new_draft_starts_as_draft_and_unsent():
    draft = make_draft()
    assert draft.status == DraftStatus.DRAFT
    assert draft.sent_at is None
    assert draft.id is None


def test_draft_for_a_lead_is_valid():
    draft = make_draft(student_id=None, lead_id=3)
    assert draft.lead_id == 3


def test_draft_needs_a_person():
    with pytest.raises(ValueError):
        make_draft(student_id=None, lead_id=None)


def test_draft_cannot_belong_to_a_lead_and_a_student():
    with pytest.raises(ValueError):
        make_draft(student_id=1, lead_id=2)


# --- change_status

@pytest.mark.parametrize("start, new", [
    (DraftStatus.DRAFT, DraftStatus.REVISED),
    (DraftStatus.DRAFT, DraftStatus.DISMISSED),
    (DraftStatus.REVISED, DraftStatus.DISMISSED),
    (DraftStatus.DRAFT, DraftStatus.DRAFT),
    (DraftStatus.REVISED, DraftStatus.REVISED),
])
def test_allowed_status_changes(start, new):
    draft = make_draft(status=start)
    draft.change_status(new)
    assert draft.status == new


@pytest.mark.parametrize("start", list(DraftStatus))
def test_cannot_change_status_to_sent(start):
    draft = make_draft(status=start)
    with pytest.raises(ValueError):
        draft.change_status(DraftStatus.SENT)
    assert draft.status == start
    assert draft.sent_at is None


def test_revised_cannot_go_back_to_draft():
    draft = make_draft(status=DraftStatus.REVISED)
    with pytest.raises(ValueError):
        draft.change_status(DraftStatus.DRAFT)
    assert draft.status == DraftStatus.REVISED


@pytest.mark.parametrize("new", [DraftStatus.DRAFT, DraftStatus.REVISED, DraftStatus.DISMISSED])
def test_sent_draft_cannot_change(new):
    draft = make_draft()
    draft.mark_sent(TODAY)
    with pytest.raises(ValueError):
        draft.change_status(new)
    assert draft.status == DraftStatus.SENT


@pytest.mark.parametrize("new", [DraftStatus.DRAFT, DraftStatus.REVISED])
def test_dismissed_draft_cannot_change(new):
    draft = make_draft(status=DraftStatus.DISMISSED)
    with pytest.raises(ValueError):
        draft.change_status(new)
    assert draft.status == DraftStatus.DISMISSED


# --- mark_sent

@pytest.mark.parametrize("start", [DraftStatus.DRAFT, DraftStatus.REVISED])
def test_mark_sent_sets_status_and_date(start):
    draft = make_draft(status=start)
    draft.mark_sent(TODAY)
    assert draft.status == DraftStatus.SENT
    assert draft.sent_at == TODAY
    assert draft.already_sent()


def test_cannot_mark_sent_twice_and_date_is_kept():
    draft = make_draft()
    draft.mark_sent(TODAY)
    with pytest.raises(ValueError):
        draft.mark_sent(date(2026, 12, 20))
    assert draft.sent_at == TODAY


def test_cannot_mark_a_dismissed_draft_as_sent():
    draft = make_draft(status=DraftStatus.DISMISSED)
    with pytest.raises(ValueError):
        draft.mark_sent(TODAY)
    assert draft.status == DraftStatus.DISMISSED
    assert draft.sent_at is None
    assert not draft.already_sent()


def test_unsent_draft_is_not_already_sent():
    assert not make_draft().already_sent()


# --- is_open

@pytest.mark.parametrize("status, expected", [
    (DraftStatus.DRAFT, True),
    (DraftStatus.REVISED, True),
    (DraftStatus.DISMISSED, False),
    (DraftStatus.SENT, False),
])
def test_is_open(status, expected):
    assert make_draft(status=status).is_open() is expected


# --- due today

@pytest.mark.parametrize("to_send, expected", [
    (date(2026, 12, 16), False),  # yesterday
    (date(2026, 12, 17), True),   # today
    (date(2026, 12, 18), False),  # tomorrow
])
def test_to_send_at(to_send, expected):
    assert make_draft(to_send=to_send).to_send_at(TODAY) is expected


@pytest.mark.parametrize("status", [DraftStatus.SENT, DraftStatus.DISMISSED])
def test_closed_draft_is_not_due_today(status):
    assert make_draft(status=status).to_send_at(TODAY) is False


def test_revised_draft_is_still_due_today():
    assert make_draft(status=DraftStatus.REVISED).to_send_at(TODAY) is True


# --- running late

@pytest.mark.parametrize("to_send, expected", [
    (date(2026, 12, 16), True),   # yesterday
    (date(2026, 12, 17), False),  # today is not late yet
    (date(2026, 12, 18), False),  # tomorrow
])
def test_pending(to_send, expected):
    assert make_draft(to_send=to_send).pending(TODAY) is expected


@pytest.mark.parametrize("status", [DraftStatus.SENT, DraftStatus.DISMISSED])
def test_closed_draft_is_never_late(status):
    draft = make_draft(to_send=date(2026, 12, 1), status=status)
    assert draft.pending(TODAY) is False


def test_sending_a_late_draft_removes_it_from_late():
    draft = make_draft(to_send=date(2026, 12, 1))
    assert draft.pending(TODAY)
    draft.mark_sent(TODAY)
    assert not draft.pending(TODAY)

# --- change text

@pytest.mark.parametrize("status", [DraftStatus.SENT, DraftStatus.DISMISSED])
def test_closed_draft_raises(status):
    draft = make_draft(status = status)
    with pytest.raises(ValueError):
        draft.change_text(new_text = "olá")

@pytest.mark.parametrize("status", [DraftStatus.REVISED, DraftStatus.DRAFT])
def test_change_text_works(status):
    draft = make_draft(status = status)
    draft.change_text(new_text="olá.")
    assert draft.text == "olá."
    assert draft.status == DraftStatus.REVISED