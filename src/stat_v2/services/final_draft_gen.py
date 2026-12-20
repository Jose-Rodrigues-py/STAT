from datetime import date
from typing import Iterable

from stat_v2.services.students import (
    by_state, 
    owing_money,
    by_birthday_today,
    children_birthday,
    by_renewals,
    by_follow_up,
    by_welcoming_follow_up,
)
from stat_v2.services.leads import reactivate, follow_ups_due
from stat_v2.services.messages import draft_message
from stat_v2.domain.draft import Draft, Reason
from stat_v2.domain.student import Student, State
from stat_v2.domain.lead import Lead
from stat_v2.ports.draft_repository import DraftRepository
from stat_v2.ports.student_repository import StudentRepository
from stat_v2.ports.lead_repository import LeadRepository
from stat_v2.ports.message_writer import MessageWriter

Person = Student | Lead

# These stay true day after day, so one open draft is enough.
# The other reasons (birthdays, welcome) are tied to a date: one draft per date.
ONGOING_REASONS = {
    Reason.IN_RISK,
    Reason.OWING,
    Reason.RENEWAL,
    Reason.FOLLOW_UP,
    Reason.REACTIVATION,
}

def owner_ids(person: Person) -> tuple[int | None, int | None]:
    if isinstance(person, Student):
        return person.id, None
    if isinstance(person, Lead):
        return None, person.id
    raise TypeError(f"unsupported person type: {type(person).__name__}")

def already_exists(person: Person, reason: Reason, existing: list[Draft], when: date) -> bool:
    student_id, lead_id = owner_ids(person)
    for draft in existing:
        if draft.student_id != student_id or draft.lead_id != lead_id or draft.reason != reason:
            continue
        if draft.to_send == when:
            return True
        if reason in ONGOING_REASONS and draft.is_open():
            return True
    return False

def create_drafts(people: Iterable[Person], reason: Reason, writer: MessageWriter, draft_repo: DraftRepository, when: date) -> list[Draft]:
    existing = draft_repo.list_all()
    created: list[Draft] = []

    for person in people:
        if already_exists(person, reason, existing, when):
            continue

        student_id, lead_id = owner_ids(person)
        text = draft_message(writer, person, reason, when)  # ModelUnavailable propagates
        draft = Draft(
            to_send=when,
            created_at=when,
            reason=reason,
            text=text,
            student_id=student_id,
            lead_id=lead_id,
        )

        saved = draft_repo.add(draft)
        existing.append(saved)
        created.append(saved)

    return created

# --- students

def create_for_in_risk(writer: MessageWriter, student_repo: StudentRepository, draft_repo: DraftRepository, when: date) -> list[Draft]:
    return create_drafts(by_state(student_repo, State.IN_RISK), Reason.IN_RISK, writer, draft_repo, when)

def create_for_owing(writer: MessageWriter, student_repo: StudentRepository, draft_repo: DraftRepository, when: date) -> list[Draft]:
    return create_drafts(owing_money(student_repo), Reason.OWING, writer, draft_repo, when)

def create_for_birthday_adult(writer: MessageWriter, student_repo: StudentRepository, draft_repo: DraftRepository, when: date) -> list[Draft]:
    return create_drafts(by_birthday_today(student_repo, when=when), Reason.BIRTHDAY, writer, draft_repo, when)

def create_for_birthday_children(writer: MessageWriter, student_repo: StudentRepository, draft_repo: DraftRepository, when: date) -> list[Draft]:
    return create_drafts(children_birthday(student_repo, when=when), Reason.BIRTHDAY_CHILD, writer, draft_repo, when)

def create_for_renewals(writer: MessageWriter, student_repo: StudentRepository, draft_repo: DraftRepository, when: date) -> list[Draft]:
    return create_drafts(by_renewals(student_repo, when=when), Reason.RENEWAL, writer, draft_repo, when)

def create_for_follow_up(writer: MessageWriter, student_repo: StudentRepository, draft_repo: DraftRepository, when: date) -> list[Draft]:
    return create_drafts(by_follow_up(student_repo, when=when), Reason.FOLLOW_UP, writer, draft_repo, when)

def create_for_welcoming_follow_up(writer: MessageWriter, student_repo: StudentRepository, draft_repo: DraftRepository, when: date) -> list[Draft]:
    return create_drafts(by_welcoming_follow_up(student_repo, when=when), Reason.WELCOME, writer, draft_repo, when)

# --- leads

def create_for_reactivation(writer: MessageWriter, lead_repo: LeadRepository, draft_repo: DraftRepository, lost_since: date, when: date) -> list[Draft]:
    return create_drafts(reactivate(lost_since=lost_since, repo=lead_repo), Reason.REACTIVATION, writer, draft_repo, when)

def create_for_leads_followup(writer: MessageWriter, lead_repo: LeadRepository, draft_repo: DraftRepository, when: date) -> list[Draft]:
    return create_drafts(follow_ups_due(lead_repo, today=when), Reason.FOLLOW_UP, writer, draft_repo, when)

def generate_all_drafts(
    *, writer: MessageWriter, student_repo: StudentRepository, 
    lead_repo: LeadRepository, draft_repo: DraftRepository, 
    lost_since: date, when: date
    ) -> list[Draft]:
    batches = [
        create_for_in_risk(writer, student_repo, draft_repo, when),
        create_for_owing(writer, student_repo, draft_repo, when),
        create_for_birthday_adult(writer, student_repo, draft_repo, when),
        create_for_birthday_children(writer, student_repo, draft_repo, when),
        create_for_renewals(writer, student_repo, draft_repo, when),
        create_for_follow_up(writer, student_repo, draft_repo, when),
        create_for_welcoming_follow_up(writer, student_repo, draft_repo, when),
        create_for_reactivation(writer, lead_repo, draft_repo, lost_since, when),
        create_for_leads_followup(writer, lead_repo, draft_repo, when)
    ]
    return [draft for batch in batches for draft in batch]