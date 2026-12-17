from dataclasses import dataclass, field
from enum import Enum
from dateutil.relativedelta import relativedelta
from datetime import date

from stat_v2.domain.contact import Contact, CommunicationChannel
from stat_v2.domain.academy import Academy
from stat_v2.domain.program import Program
from stat_v2.domain.comment import Comment

class Payment(Enum):
    PIF = "pif" # yearly
    MONTHLY = "monthly"
    OTHER = "other" # pack aulas etc

class State(Enum):
    IN_RISK = "in_risk"
    CAUTION = "caution"
    STABLE = "stable"
    VERY_GOOD = "very_good"

@dataclass
class Student: 
    """ fields as optional just to save typing, they aren't optional in the db """
    name: str
    date_of_birth: date | None = None       # age derived from here
    phone: str | None = None

    id: int | None = None
    state: State | None = None
    pin: str | None = None 

    start_date: date | None = None
    plan_end: date | None = None
    end_date: date | None = None    # past students, if active => None, else => date they gave up
    
    academy: Academy | None = None
    teacher: str | None = None
    program: Program | None = None

    contacts: list[Contact] = field(default_factory=list)
    next_contact: date | None = None
    comments: list[Comment] = field(default_factory=list)

    amount_due_cents: int = 0 # is this valid
    payment_type: Payment | None = None
    
    @property
    def last_contact(self) -> date | None:
        return max((c.when for c in self.contacts), default=None)

    @property
    def owes_money(self) -> bool:
        return self.amount_due_cents != 0

    @property
    def is_active(self) -> bool:
            return self.end_date is None and self.start_date is not None
    
    def set_plan_end(self) -> date | None:
        if self.payment_type is None or self.start_date is None:
            raise ValueError
        if self.payment_type == Payment.PIF:
            self.plan_end = self.start_date + relativedelta(years=1)
        else: 
            self.plan_end = self.start_date + relativedelta(months=1)
        return self.plan_end
    
    def add_comment(self, text: str, when: date) -> None:
        self.comments.append(Comment(text, when))

    def age(self, day: date) -> int:
        age = day.year - self.date_of_birth.year

        # Check if the birthday has already occurred this year
        if (day.month, day.day) < (self.date_of_birth.month, self.date_of_birth.day):
            age -= 1
        return age

    def is_birthday(self, day: date) -> bool:
        if self.date_of_birth is None: 
            raise ValueError
        if day.month == self.date_of_birth.month and day.day == self.date_of_birth.day:
            return True
        return False

    def register_payment(self, amount: int) -> int:
        if amount <= 0:
            raise ValueError("Cannot register negative or 0 amount")
        if amount > self.amount_due_cents:
            raise ValueError("Cannot accept more than that's owed")
        self.amount_due_cents -= amount
        return self.amount_due_cents

    def charge(self, amount: int) -> int:
        """ could be made automatically, as in every month it goes up"""
        if amount <= 0:
            raise ValueError("Cannot charge negative or 0 euros")
        self.amount_due_cents += amount
        return self.amount_due_cents

    def log_contact(self, when: date, channel: CommunicationChannel, answered: bool) -> None:
        self.contacts.append(Contact(when, channel, answered))

    def needs_followup(self, when: date) -> bool:
        if not self.is_active:
            return False
        return self.next_contact is not None and self.next_contact <= when

    def welcoming_followup(self, when: date) -> bool:
        """Separate from needs follow-up because of future scripts."""
        if not self.is_active or self.start_date is None:
            return False
        if (when - self.start_date).days == 7:
            return True
        if when == self.start_date + relativedelta(months=1):
            return True
        return False

    def renewal_due(self, when: date) -> bool:
        if not self.is_active or self.payment_type != Payment.PIF or self.plan_end is None:
            return False
        return when <= self.plan_end and self.plan_end <= when + relativedelta(months=1)