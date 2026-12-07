from datetime import date
from dataclasses import MISSING, fields

from stat_v2.domain.contact import Contact, CommunicationChannel
from stat_v2.domain.lead import Lead, LeadStatus, AgeGroup, Origin
from stat_v2.domain.comment import Comment
from stat_v2.domain.program import Program
from stat_v2.domain.student import Student, Payment, State
from stat_v2.domain.academy import Academy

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

