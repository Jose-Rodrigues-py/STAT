from datetime import date

from sqlalchemy import Date, Enum as SqlEnum, ForeignKey, String, Text, Boolean, false, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from stat_v2.domain.academy import Academy
from stat_v2.domain.contact import CommunicationChannel
from stat_v2.domain.lead import AgeGroup, LeadStatus, Origin
from stat_v2.domain.student import Payment, State
from stat_v2.domain.program import Program
from stat_v2.domain.draft import DraftStatus, Reason

class Base(DeclarativeBase):
    pass

def enum_column(enum_cls):
    return SqlEnum(enum_cls, native_enum=False, length=30, values_callable=lambda e: [member.value for member in e])

class LeadCommentRow(Base):
    __tablename__ = "lead_comment"
    id: Mapped[int] = mapped_column(primary_key=True)
    lead_id: Mapped[int] = mapped_column(ForeignKey("lead.id"), index=True)
    when: Mapped[date] = mapped_column(Date)
    text: Mapped[str] = mapped_column(Text)


class LeadContactRow(Base):
    __tablename__ = "lead_contact"
    id: Mapped[int] = mapped_column(primary_key=True)
    lead_id: Mapped[int] = mapped_column(ForeignKey("lead.id"), index=True)
    when: Mapped[date] = mapped_column(Date)
    channel: Mapped[CommunicationChannel] = mapped_column(enum_column(CommunicationChannel))
    answered: Mapped[bool]


class StudentCommentRow(Base):
    __tablename__ = "student_comment"
    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("student.id"), index=True)
    when: Mapped[date] = mapped_column(Date)
    text: Mapped[str] = mapped_column(Text)


class StudentContactRow(Base):
    __tablename__ = "student_contact"
    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("student.id"), index=True)
    when: Mapped[date] = mapped_column(Date)
    channel: Mapped[CommunicationChannel] = mapped_column(enum_column(CommunicationChannel))
    answered: Mapped[bool]


class LeadRow(Base):
    __tablename__ = "lead"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    phone: Mapped[str | None] = mapped_column(String(20))
    status: Mapped[LeadStatus] = mapped_column(enum_column(LeadStatus))
    lost_reason: Mapped[str | None] = mapped_column(Text)
    next_contact: Mapped[date | None] = mapped_column(Date)
    academy: Mapped[Academy | None] = mapped_column(enum_column(Academy))
    age_group: Mapped[AgeGroup | None] = mapped_column(enum_column(AgeGroup))
    origin: Mapped[Origin | None] = mapped_column(enum_column(Origin))
    program: Mapped[Program | None] = mapped_column(enum_column(Program))
    reactivation_sent: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default = false())

    comments: Mapped[list[LeadCommentRow]] = relationship(cascade="all, delete-orphan", order_by="LeadCommentRow.id")
    contacts: Mapped[list[LeadContactRow]] = relationship(cascade="all, delete-orphan", order_by="LeadContactRow.id")


class StudentRow(Base):
    __tablename__ = "student"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    phone: Mapped[str] = mapped_column(String(20))
    date_of_birth: Mapped[date] = mapped_column(Date)
    start_date: Mapped[date] = mapped_column(Date)
    academy: Mapped[Academy] = mapped_column(enum_column(Academy))
    payment_type: Mapped[Payment] = mapped_column(enum_column(Payment))
    amount_due_cents: Mapped[int]

    state: Mapped[State | None] = mapped_column(enum_column(State))
    pin: Mapped[str | None] = mapped_column(String(20))
    teacher: Mapped[str | None] = mapped_column(String(100))
    program: Mapped[Program | None] = mapped_column(enum_column(Program))
    plan_end: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    next_contact: Mapped[date | None] = mapped_column(Date)

    comments: Mapped[list[StudentCommentRow]] = relationship(cascade="all, delete-orphan", order_by="StudentCommentRow.id")
    contacts: Mapped[list[StudentContactRow]] = relationship(cascade="all, delete-orphan", order_by="StudentContactRow.id")


class DraftRow(Base):
    __tablename__ = "draft"
    __table_args__ = (
        CheckConstraint(
            "(CASE WHEN lead_id IS NOT NULL THEN 1 ELSE 0 END + "
            "CASE WHEN student_id IS NOT NULL THEN 1 ELSE 0 END) = 1",
            name="ck_draft_exactly_one_person",
        ),
        UniqueConstraint("lead_id", "reason", "to_send", name="uq_draft_lead_reason_to_send"),
        UniqueConstraint("student_id", "reason", "to_send", name="uq_draft_student_reason_to_send"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int | None] = mapped_column(ForeignKey("student.id"), index=True)
    lead_id: Mapped[int | None] = mapped_column(ForeignKey("lead.id"), index=True)
    to_send: Mapped[date] = mapped_column(Date, nullable=False)
    created_at: Mapped[date] = mapped_column(Date, nullable=False, default=date.today)
    status: Mapped[DraftStatus] = mapped_column(enum_column(DraftStatus), nullable=False, default=DraftStatus.DRAFT)
    reason: Mapped[Reason] = mapped_column(enum_column(Reason), nullable=False)
    text: Mapped[str | None] = mapped_column(Text)
    sent_at: Mapped[date | None] = mapped_column(Date)