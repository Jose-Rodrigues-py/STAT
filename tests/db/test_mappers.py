from dataclasses import replace
from datetime import date

from stat_v2.db.models import LeadRow, StudentRow, DraftRow
from stat_v2.domain.contact import Contact, CommunicationChannel
from stat_v2.domain.comment import Comment
from stat_v2.domain.draft import DraftStatus, Reason

from tests.helpers import make_full_student, make_full_lead, make_lead
from stat_v2.db.mappers import lead_to_domain, student_to_domain, apply_lead_to_row, apply_student_to_row, apply_draft_to_row, draft_to_domain

from tests.helpers import make_draft, make_full_draft


def test_lead_round_trip():
    lead = make_full_lead()
    row = LeadRow()
    apply_lead_to_row(lead, row)
    assert lead_to_domain(row) == lead


def test_lead_id_is_carried_over():
    lead = make_full_lead()
    row = LeadRow()
    apply_lead_to_row(lead, row)
    row.id = 7 
    assert lead_to_domain(row) == replace(lead, id=7)


def test_lead_list_order_is_preserved_by_the_mappers():
    first = Contact(date(2026, 9, 9), CommunicationChannel.EMAIL, True)
    later = Contact(date(2026, 9, 19), CommunicationChannel.PHONE, True)
    note_a = Comment("a", date(2026, 9, 9))
    note_b = Comment("b", date(2026, 9, 19))
    lead = make_full_lead(contacts=[later, first], comments=[note_b, note_a])

    row = LeadRow()
    apply_lead_to_row(lead, row)
    restored = lead_to_domain(row)

    assert restored.contacts == [later, first]
    assert restored.comments == [note_b, note_a]


def test_lead_empty_lists_stay_empty_lists():
    lead = make_full_lead(comments=[], contacts=[])
    row = LeadRow()
    apply_lead_to_row(lead, row)
    restored = lead_to_domain(row)
    assert restored.contacts == []
    assert restored.comments == []


def test_student_round_trip():
    student = make_full_student()
    row = StudentRow()
    apply_student_to_row(student, row)
    assert student_to_domain(row) == student

def test_student_id_is_carried_over():
    student = make_full_student()
    row = StudentRow()
    apply_student_to_row(student, row)
    row.id = 7
    assert student_to_domain(row) == replace(student, id=7)

def test_student_list_order_is_preserved_by_the_mappers():
    first = Contact(date(2026, 9, 9), CommunicationChannel.EMAIL, True)
    later = Contact(date(2026, 9, 19), CommunicationChannel.PHONE, True)
    note_a = Comment("a", date(2026, 9, 9))
    note_b = Comment("b", date(2026, 9, 19))
    student = make_full_student(contacts=[later, first], comments=[note_b, note_a])

    row = StudentRow()
    apply_student_to_row(student, row)
    restored = student_to_domain(row)

    assert restored.contacts == [later, first]
    assert restored.comments == [note_b, note_a]

def test_student_empty_lists_stay_empty_lists():
    student = make_full_student(comments=[], contacts=[])
    row = StudentRow()
    apply_student_to_row(student, row)
    restored = student_to_domain(row)
    assert restored.contacts == []
    assert restored.comments == []

def test_draft_round_trip_for_a_student():
    draft = make_full_draft()
    row = DraftRow()
    apply_draft_to_row(draft, row)
    assert draft_to_domain(row) == draft


def test_draft_round_trip_for_a_lead():
    draft = make_full_draft(student_id=None, lead_id=4, reason=Reason.REACTIVATION)
    row = DraftRow()
    apply_draft_to_row(draft, row)
    assert draft_to_domain(row) == draft


def test_unsent_draft_keeps_sent_at_empty():
    draft = make_draft()
    row = DraftRow()
    apply_draft_to_row(draft, row)
    assert row.sent_at is None
    assert draft_to_domain(row).sent_at is None


def test_draft_id_is_carried_over():
    draft = make_full_draft()
    row = DraftRow()
    apply_draft_to_row(draft, row)
    row.id = 7
    assert draft_to_domain(row) == replace(draft, id=7)


def test_draft_status_and_reason_survive_the_mapper():
    draft = make_draft(status=DraftStatus.REVISED, reason=Reason.WELCOME)
    row = DraftRow()
    apply_draft_to_row(draft, row)
    restored = draft_to_domain(row)
    assert restored.status == DraftStatus.REVISED
    assert restored.reason == Reason.WELCOME