""" 
map db to the domain and vice-versa 
allows to apply the behaviour defined in the domain to the information in the db. 
only one direction at a time:
db -> domain -> apply behaviour -> db row -> update db

"""

from stat_v2.db.models import LeadRow, LeadCommentRow, LeadContactRow, StudentRow, StudentCommentRow, StudentContactRow, DraftRow
from stat_v2.domain.contact import Contact
from stat_v2.domain.lead import Lead
from stat_v2.domain.comment import Comment
from stat_v2.domain.student import Student
from stat_v2.domain.draft import Draft

def lead_to_domain(row: LeadRow) -> Lead:
    return Lead(
        id=row.id,
        name=row.name,
        phone=row.phone,
        status=row.status,
        lost_reason=row.lost_reason,
        next_contact=row.next_contact,
        academy=row.academy,
        age_group=row.age_group,
        origin=row.origin,
        program=row.program,
        comments=[Comment(text=c.text, when=c.when) for c in row.comments],
        contacts=[Contact(when=c.when, channel=c.channel, answered=c.answered) for c in row.contacts],
        reactivation_sent=row.reactivation_sent,
    )

def apply_lead_to_row(lead: Lead, row: LeadRow) -> None:
    row.name = lead.name
    row.phone = lead.phone
    row.status = lead.status
    row.lost_reason = lead.lost_reason
    row.next_contact = lead.next_contact
    row.academy = lead.academy
    row.age_group = lead.age_group
    row.origin = lead.origin
    row.program = lead.program
    row.comments = [LeadCommentRow(text=c.text, when=c.when) for c in lead.comments]
    row.contacts = [LeadContactRow(when=c.when, channel=c.channel, answered=c.answered) for c in lead.contacts]
    row.reactivation_sent = lead.reactivation_sent

def student_to_domain(row: StudentRow) -> Student:
    return Student(
        id = row.id,
        name = row.name, 
        phone = row.phone,
        date_of_birth = row.date_of_birth,
        start_date = row.start_date,
        academy = row.academy,
        payment_type = row.payment_type,
        amount_due_cents = row.amount_due_cents,
        state = row.state,
        pin = row.pin,
        teacher = row.teacher,
        program = row.program,
        plan_end = row.plan_end,
        end_date = row.end_date,
        next_contact= row.next_contact,
        comments=[Comment(text=c.text, when=c.when) for c in row.comments],
        contacts=[Contact(when=c.when, channel=c.channel, answered=c.answered) for c in row.contacts],
    )

def apply_student_to_row(student: Student, row: StudentRow) -> None:
    row.name = student.name
    row.phone = student.phone
    row.date_of_birth = student.date_of_birth
    row.start_date = student.start_date
    row.academy = student.academy
    row.payment_type = student.payment_type
    row.amount_due_cents = student.amount_due_cents
    row.state = student.state
    row.pin = student.pin
    row.teacher = student.teacher
    row.program = student.program
    row.plan_end = student.plan_end
    row.end_date = student.end_date
    row.next_contact = student.next_contact
    row.comments = [StudentCommentRow(text=c.text, when=c.when) for c in student.comments]
    row.contacts = [StudentContactRow(when=c.when, channel=c.channel, answered=c.answered) for c in student.contacts]


def draft_to_domain(row: DraftRow):
    return Draft(
        to_send = row.to_send,
        created_at = row.created_at,
        reason = row.reason,
        text = row.text,
        status = row.status,
        id = row.id,
        student_id = row.student_id,
        lead_id = row.lead_id,
        sent_at = row.sent_at,
    )

def apply_draft_to_row(draft: Draft, row: DraftRow):
    row.student_id = draft.student_id
    row.lead_id = draft.lead_id
    row.to_send = draft.to_send
    row.created_at = draft.created_at
    row.status = draft.status
    row.reason = draft.reason
    row.text = draft.text
    row.sent_at = draft.sent_at