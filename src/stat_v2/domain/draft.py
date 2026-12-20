from dataclasses import dataclass
from datetime import date
from enum import Enum


class DraftStatus(Enum):
    DRAFT = "draft"
    REVISED = "revised"
    DISMISSED = "dismissed"
    SENT = "sent"


class Reason(Enum):
    BIRTHDAY_CHILD = "birthday_child"
    BIRTHDAY = "birthday"
    FOLLOW_UP = "follow_up"
    WELCOME = "welcome"
    RENEWAL = "renewal"
    REACTIVATION = "reactivation"
    OWING = "owing"
    IN_RISK = "in_risk"


@dataclass
class Draft:
    to_send: date
    created_at: date
    reason: Reason
    text: str
    status: DraftStatus = DraftStatus.DRAFT
    id: int | None = None
    student_id: int | None = None
    lead_id: int | None = None
    sent_at: date | None = None

    def __post_init__(self) -> None:
        if (self.student_id is None) == (self.lead_id is None):
            raise ValueError("a draft needs exactly one of student_id and lead_id")

    def is_open(self) -> bool:
        """Still waiting to be sent: not sent and not dismissed."""
        return self.status not in (DraftStatus.SENT, DraftStatus.DISMISSED)

    def change_status(self, new_status: DraftStatus) -> None:
        if new_status == DraftStatus.SENT:
            raise ValueError("cannot change status to sent; use mark_sent instead")
        if self.status == DraftStatus.SENT:
            raise ValueError("cannot change a draft that has been sent")
        if self.status == DraftStatus.DISMISSED:
            raise ValueError("cannot change a draft that has been dismissed")
        if self.status == DraftStatus.REVISED and new_status == DraftStatus.DRAFT:
            raise ValueError("cannot set to draft that which has been revised already")
        self.status = new_status

    def mark_sent(self, when: date) -> None:
        if self.status == DraftStatus.SENT:
            raise ValueError("cannot mark as sent a message that has already been sent")
        if self.status == DraftStatus.DISMISSED:
            raise ValueError("cannot mark as sent a message that has been dismissed")
        self.status = DraftStatus.SENT
        self.sent_at = when

    def already_sent(self) -> bool:
        return self.sent_at is not None

    def to_send_at(self, when: date) -> bool:
        return self.is_open() and self.to_send == when

    def pending(self, when: date) -> bool:
        return self.is_open() and self.to_send < when

    def change_text(self, new_text: str) -> None:
        if self.status == DraftStatus.SENT or self.status == DraftStatus.DISMISSED:
            raise ValueError("cannot edit draft that's already been sent or dismissed")
        self.text = new_text
        self.status = DraftStatus.REVISED
    