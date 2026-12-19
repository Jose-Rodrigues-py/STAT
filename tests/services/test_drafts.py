from datetime import date

from stat_v2.adapters.in_memory_draft_repository import InMemoryDraftRepository
from stat_v2.domain.draft import DraftStatus, Reason
from stat_v2.services.drafts import by_reason, by_status, due_today, get_already_sent, running_late

from tests.helpers import make_draft

TODAY = date(2026, 12, 17)


def repo_with(*drafts) -> InMemoryDraftRepository:
    repo = InMemoryDraftRepository()
    for draft in drafts:
        repo.add(draft)
    return repo


def student_ids(drafts) -> list[int]:
    return [draft.student_id for draft in drafts]


def test_by_status_returns_only_that_status():
    repo = repo_with(
        make_draft(student_id=1),
        make_draft(student_id=2, status=DraftStatus.REVISED),
        make_draft(student_id=3, status=DraftStatus.DISMISSED),
    )
    assert student_ids(by_status(repo, DraftStatus.REVISED)) == [2]


def test_by_status_empty_when_none_match():
    repo = repo_with(make_draft(student_id=1))
    assert by_status(repo, DraftStatus.SENT) == []


def test_by_reason_returns_only_that_reason():
    repo = repo_with(
        make_draft(student_id=1, reason=Reason.BIRTHDAY),
        make_draft(student_id=2, reason=Reason.OWING),
        make_draft(student_id=3, reason=Reason.OWING),
    )
    assert student_ids(by_reason(repo, Reason.OWING)) == [2, 3]


def test_due_today_returns_only_drafts_for_today():
    repo = repo_with(
        make_draft(student_id=1, to_send=date(2026, 12, 16)),
        make_draft(student_id=2, to_send=TODAY),
        make_draft(student_id=3, to_send=date(2026, 12, 18)),
    )
    assert student_ids(due_today(repo, TODAY)) == [2]


def test_due_today_ignores_sent_and_dismissed_drafts():
    sent = make_draft(student_id=2, to_send=TODAY)
    sent.mark_sent(TODAY)
    repo = repo_with(
        make_draft(student_id=1, to_send=TODAY),
        sent,
        make_draft(student_id=3, to_send=TODAY, status=DraftStatus.DISMISSED),
        make_draft(student_id=4, to_send=TODAY, status=DraftStatus.REVISED),
    )
    assert student_ids(due_today(repo, TODAY)) == [1, 4]


def test_running_late_returns_only_older_open_drafts():
    repo = repo_with(
        make_draft(student_id=1, to_send=date(2026, 12, 1)),
        make_draft(student_id=2, to_send=TODAY),
        make_draft(student_id=3, to_send=date(2026, 12, 30)),
    )
    assert student_ids(running_late(repo, TODAY)) == [1]


def test_running_late_ignores_sent_and_dismissed_drafts():
    sent = make_draft(student_id=2, to_send=date(2026, 12, 1))
    sent.mark_sent(date(2026, 12, 2))
    repo = repo_with(
        make_draft(student_id=1, to_send=date(2026, 12, 1)),
        sent,
        make_draft(student_id=3, to_send=date(2026, 12, 1), status=DraftStatus.DISMISSED),
    )
    assert student_ids(running_late(repo, TODAY)) == [1]


def test_get_already_sent_returns_only_sent_drafts():
    sent = make_draft(student_id=2)
    sent.mark_sent(TODAY)
    repo = repo_with(
        make_draft(student_id=1),
        sent,
        make_draft(student_id=3, status=DraftStatus.DISMISSED),
    )
    assert student_ids(get_already_sent(repo)) == [2]


def test_services_on_an_empty_repository():
    repo = InMemoryDraftRepository()
    assert by_status(repo, DraftStatus.DRAFT) == []
    assert by_reason(repo, Reason.BIRTHDAY) == []
    assert due_today(repo, TODAY) == []
    assert running_late(repo, TODAY) == []
    assert get_already_sent(repo) == []