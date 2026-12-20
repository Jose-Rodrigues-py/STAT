from datetime import date

from pydantic import BaseModel, ConfigDict

from stat_v2.domain.academy import Academy
from stat_v2.domain.contact import CommunicationChannel
from stat_v2.domain.lead import AgeGroup, LeadStatus, Origin
from stat_v2.domain.program import Program
from stat_v2.domain.student import Payment, State
from stat_v2.domain.draft import DraftStatus, Reason

class ContactOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    when: date
    channel: CommunicationChannel
    answered: bool


class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    text: str
    when: date


class CommentCreate(BaseModel):
    text: str
    when: date | None = None 


class LeadCreate(BaseModel):
    name: str
    phone: str | None = None
    origin: Origin | None = None
    academy: Academy | None = None
    age_group: AgeGroup | None = None
    program: Program | None = None
    next_contact: date | None = None


class LeadChange(BaseModel):
    """Plain fields only. Status changes go through the action routes."""
    phone: str | None = None
    origin: Origin | None = None
    academy: Academy | None = None
    age_group: AgeGroup | None = None
    program: Program | None = None
    next_contact: date | None = None


class LeadContactCreate(BaseModel):
    when: date
    channel: CommunicationChannel
    answered: bool
    outcome: LeadStatus | None = None
    lost_reason: str | None = None


class LostRequest(BaseModel):
    reason: str


class ConvertRequest(BaseModel):
    date_of_birth: date
    payment: Payment
    program: Program
    academy: Academy | None = None
    phone: str | None = None
    start_date: date | None = None


class LeadOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    phone: str | None
    status: LeadStatus
    lost_reason: str | None
    next_contact: date | None
    academy: Academy | None
    age_group: AgeGroup | None
    origin: Origin | None
    program: Program | None
    first_contact: date | None
    last_contact: date | None
    contacts: list[ContactOut]
    comments: list[CommentOut]


class StudentCreate(BaseModel):
    name: str
    phone: str
    date_of_birth: date
    start_date: date
    plan_end: date
    academy: Academy
    payment_type: Payment
    amount_due_cents: int


class StudentChange(BaseModel):
    """ fields that may change in student """
    phone: str 
    teacher: str | None = None
    academy: Academy 
    program: Program | None = None
    next_contact: date | None = None
    pin: str | None = None
    payment_type: Payment
    end_date: date | None = None
    state: State | None = None


class StudentContactCreate(BaseModel):
    when: date
    channel: CommunicationChannel
    answered: bool


class StudentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    phone: str
    date_of_birth: date
    start_date: date
    academy: Academy
    payment_type: Payment
    amount_due_cents: int
    state: State | None = None
    pin: str | None = None
    teacher: str | None = None
    program: Program | None = None
    plan_end: date | None = None
    end_date: date | None = None
    next_contact: date | None = None
    contacts: list[ContactOut]
    comments: list[CommentOut]

class DraftChange(BaseModel):
    text: str

class DraftOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    text: str
    student_id: int | None = None
    lead_id: int | None = None
    reason: Reason
    status: DraftStatus
    to_send: date
    created_at: date
    sent_at: date | None = None
