from datetime import date
from dataclasses import MISSING, fields

from stat_v2.domain.contact import Contact, CommunicationChannel
from stat_v2.domain.lead import Lead, LeadStatus, AgeGroup, Origin
from stat_v2.domain.comment import Comment
from stat_v2.domain.program import Program
from stat_v2.domain.student import Student, Payment, State
from stat_v2.domain.academy import Academy
from stat_v2.domain.draft import Draft, DraftStatus, Reason
from stat_v2.adapters.in_memory_lead_repository import InMemoryLeadRepository
from stat_v2.services.leads import reactivate

def make_full_lead(**overrides) -> Lead:
    values = dict(
        name="Ana",
        phone="932927296",
        status=LeadStatus.LOST,
        lost_reason="too expensive",
        next_contact=date(2026, 10, 10),
        academy=Academy.CSC,
        age_group=AgeGroup.ADULTS,
        origin=Origin.GOOGLE,
        program=Program.ADULTS,
        comments=[Comment("likes individual classes", date(2026, 9, 9)), Comment("has two children, has to pick them up", date(2026, 9, 19))],
        contacts=[Contact(date(2026, 9, 9), CommunicationChannel.EMAIL, True), Contact(date(2026, 9, 19), CommunicationChannel.PHONE, False)],
    )
    values.update(overrides)
    return Lead(**values)

def make_full_student(**overrides) -> Student:
    values = dict(
        name="Rui",
        phone="+351912345678",
        date_of_birth=date(2012, 3, 4),
        state=State.IN_RISK,
        pin="C0001",
        start_date=date(2025, 9, 1),
        plan_end=date(2026, 9, 1),
        end_date=date(2026, 6, 30),
        academy=Academy.CSC,
        teacher="Prof. Silva",
        program=Program.KIDS_INICIADOS,
        next_contact=date(2026, 12, 10),
        amount_due_cents=4500,
        payment_type = Payment.PIF,
        comments=[Comment("parents prefer WhatsApp", date(2026, 9, 9)), Comment("missed three classes", date(2026, 11, 19))],
        contacts=[Contact(date(2026, 9, 9), CommunicationChannel.WHATSAPP, True),Contact(date(2026, 11, 19), CommunicationChannel.PHONE, False)],
    )
    values.update(overrides)
    return Student(**values)

def make_min_valid_student(**overrides) -> Student:
    values = dict(
        name="Rui",
        phone="+351912345678",
        date_of_birth=date(2012, 3, 4),
        start_date=date(2025, 9, 1),
        academy=Academy.CSC,
        payment_type=Payment.MONTHLY,
        amount_due_cents=0,
    )
    values.update(overrides)
    return Student(**values)

def assert_every_field_is_set(entity) -> None:
    for f in fields(entity):
        if f.name == "id":
            continue
        if f.default is not MISSING:
            default = f.default
        elif f.default_factory is not MISSING:
            default = f.default_factory()
        else:
            default = MISSING
        assert getattr(entity, f.name) != default, f"{f.name} was left at its default"

class FakeSender:
    def __init__(self) -> None:
        self.sent: list[str] = []

    def send(self, lead: Lead) -> None:
        self.sent.append(lead.name)

class FailingSender(FakeSender):
    def __init__(self, fail_for: str) -> None:
        super().__init__()
        self.fail_for = fail_for

    def send(self, lead: Lead) -> None:
        if lead.name == self.fail_for:
            raise RuntimeError("boom")
        super().send(lead)

SINCE = date(2025, 11, 11)

def make_lead(name: str = "ana", status: LeadStatus = LeadStatus.LOST, contact_dates: tuple[date, ...] = (SINCE,), phone: str | None = "+351910000000") -> Lead:
    contacts = [Contact(when=d, channel=CommunicationChannel.WHATSAPP, answered=False) for d in contact_dates]
    extra = {"lost_reason": "other"} if status == LeadStatus.LOST else {}
    return Lead(name=name, status=status, contacts=contacts, phone=phone, **extra)

def candidates(*leads: Lead, since: date = SINCE) -> list[str]:
    repo = InMemoryLeadRepository()
    for lead in leads:
        repo.add(lead)
    return [lead.name for lead in reactivate(since, repo)]


def make_draft(**overrides) -> Draft:
    values = dict(
        to_send=date(2026, 12, 17),
        created_at=date(2026, 12, 16),
        reason=Reason.BIRTHDAY,
        text="Parabéns!",
        student_id=1,
    )
    values.update(overrides)
    return Draft(**values)

def make_full_draft(**overrides) -> Draft:
    values = dict(
        to_send=date(2026, 12, 17),
        created_at=date(2026, 12, 10),
        reason=Reason.RENEWAL,
        text="Olá Ana, o teu plano está perto de terminar.",
        status=DraftStatus.SENT,
        sent_at=date(2026, 12, 17),
        student_id=1,
    )
    values.update(overrides)
    return Draft(**values)