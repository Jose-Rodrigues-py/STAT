from datetime import date

from stat_v2.domain.draft import Draft, Reason, DraftStatus
from stat_v2.ports.draft_repository import DraftRepository

def by_status(repo: DraftRepository, status: DraftStatus) -> list[Draft]:
    return [draft for draft in repo.list_all() if draft.status == status]

def by_reason(repo: DraftRepository, reason: Reason) -> list[Draft]:
    return [draft for draft in repo.list_all() if draft.reason == reason]

def due_today(repo: DraftRepository, when: date) -> list[Draft]:
    return [draft for draft in repo.list_all() if draft.to_send_at(when = when)]

def running_late(repo: DraftRepository, when: date) -> list[Draft]:
    return [draft for draft in repo.list_all() if draft.pending(when = when)]

def get_already_sent(repo: DraftRepository) -> list[Draft]:
    return [draft for draft in repo.list_all() if draft.already_sent()]
