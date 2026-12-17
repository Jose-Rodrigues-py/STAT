from dataclasses import dataclass, field
from datetime import date
from enum import Enum

from stat_v2.domain.contact import Contact, CommunicationChannel
from stat_v2.domain.academy import Academy
from stat_v2.domain.comment import Comment

class InvalidTransition(ValueError):
    pass

class LeadStatus(Enum):
    NEW = "new"
    CONTACTED = "contacted"
    TRYING = "trying"
    INTRO_BOOKED = "intro_booked"
    INTRO_CANCELLED = "intro_cancelled"
    INTRO_DONE = "intro_done"
    SCHEDULING = "scheduling"
    LOST = "lost"
    CLOSED = "closed"
    CLOSING = "closing"
    INVALID = "invalid"
    REACTIVATED = "reactivated"

class AgeGroup(Enum):
    ADULTS = "adults"
    KIDS = "kids"
    TEENS = "teens"

class Origin(Enum):
    OTHER = "other"
    WOM = "word_of_mouth"
    SOCIALS = "socials"
    GOOGLE = "google"
    WI = "walk_in"
    REF = "referral"
    EV = "event"

@dataclass
class Lead:
    name: str
    id: int | None = None
    phone: str | None = None
    status: LeadStatus = LeadStatus.NEW
    lost_reason: str | None = None
    next_contact: date | None = None
    origin: Origin | None = None
    age_group: AgeGroup | None = None
    comments: list[Comment] = field(default_factory=list)
    contacts: list[Contact] = field(default_factory=list)
    program: str | None = None
    academy: Academy | None = None
    reactivation_sent: bool = False

    @property
    def first_contact(self) -> date | None:
        return min((c.when for c in self.contacts), default=None)

    @property
    def last_contact(self) -> date | None:
        return max((c.when for c in self.contacts), default=None)

    def is_not_lost(self) -> bool:
        if self.status == LeadStatus.LOST:
            return False
        return True

    def is_lost(self) -> bool:
        return self.status == LeadStatus.LOST

    def set_next_contact(self, when: date) -> None: # might be useful long term (for automating things)
        self.next_contact = when

    def needs_followup(self, today: date) -> bool:
        if self.status == LeadStatus.LOST:
            return False
        return self.next_contact is not None and self.next_contact <= today

    def log_contact_attempt(self, when: date, channel: CommunicationChannel, success: bool, outcome: LeadStatus | None = None, lost_reason: str | None = None) -> None:
        if self.status == LeadStatus.LOST:
            raise ValueError("Cannot contact a closed lead")
        
        self.contacts.append(Contact(when, channel, success))
        if self.status in (LeadStatus.NEW, LeadStatus.TRYING):
            self.status = LeadStatus.CONTACTED if success else LeadStatus.TRYING
        if success:
            if outcome == LeadStatus.INTRO_BOOKED:
                self.book_intro()
            elif outcome == LeadStatus.SCHEDULING:
                self.scheduling()
            elif outcome == LeadStatus.LOST:
                self.lost(lost_reason or "")
            elif outcome == LeadStatus.CLOSED:
                self.won()

    def scheduling(self) -> None:
        # does not need verification, because a new lead may go to that step directly, without having to go through contacted
        if self.is_not_lost():
            self.status = LeadStatus.SCHEDULING

    def book_intro(self) -> None:
        # does not need verification, because a new lead may book directly, without having to go through contacted
        if self.is_not_lost():
            self.status = LeadStatus.INTRO_BOOKED

    def mark_intro_done(self) -> None:
        if self.status != LeadStatus.INTRO_BOOKED:
            raise ValueError("cannot mark an intro done if it hadn't been booked yet.")
        self.status = LeadStatus.INTRO_DONE

    def cancel_intro(self) -> None:
        if self.status != LeadStatus.INTRO_BOOKED:
            raise ValueError("cannot cancel an intro if it hadn't been booked yet.")
        if self.is_not_lost():
            self.status = LeadStatus.INTRO_CANCELLED

    def lost(self, reason: str) -> None:
        if not reason.strip():
            raise ValueError("A lost lead needs a reason")
        self.status = LeadStatus.LOST
        self.lost_reason = reason

    def won(self) -> None:
        if self.is_lost():
            raise InvalidTransition("cannot close a lost lead")
        if self.status == LeadStatus.CLOSED:
            raise InvalidTransition("cannot close a lead that's already closed")
        self.status = LeadStatus.CLOSED

    def add_comment(self, text: str, when: date) -> None:
        if self.is_not_lost():
            self.comments.append(Comment(text, when))

    def reopen(self) -> None:
        if self.is_not_lost():
            raise InvalidTransition(f"cannot reopen a lead in state {self.status}")
        self.status = LeadStatus.REACTIVATED

    def mark_reactivation_sent(self) -> None:
        if not self.is_lost():
            raise InvalidTransition(f"cannot reactivate a lead in state {self.status}")
        self.reactivation_sent = True