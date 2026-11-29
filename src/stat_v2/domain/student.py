from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from stat_v2.domain.contact import Contact, CommunicationChannel
from dateutil.relativedelta import relativedelta

class Academy(Enum): # should move this into another file (avoid repetition?)
    CO = "campo_ourique"
    RTL = "restelo"
    CSC = "cascais"
    CP = "campo_pequeno"
    PDN = "parque_nacoes"
    PRT = "porto"

class Payment(Enum):
    PIF = "pif" # yearly
    MONTHLY = "monthly"

class State(Enum):
    IN_RISK = "in_risk"
    CAUTION = "caution"
    STABLE = "stable"
    VERY_GOOD = "very_good"

class Program(Enum):
    TINY_TIGERS = "tiny_tigers"
    TIGERS_INICIADOS = "tigers_iniciados"
    KIDS_INICIADOS = "kids_iniciados"
    KIDS_AVANCADO = "kids_avancados"
    TEENS = "teens"
    ADULTS = "adultos"
    LEGENDS = "legends"

@dataclass
class Comment: # should move this into another file (avoid repetition?)
    text: str
    when: date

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
    end_date: date | None = None    # past students, if active == None, else == date
    
    academy: Academy | None = None
    teacher: str | None = None
    program: Program | None = None

    contacts: list[Contact] = field(default_factory=list)
    next_contact: date | None = None
    comments: list[Comment] = field(default_factory=list)

    amount_due_cents: int | None = None
    payment_type: Payment | None = None
    
    @property
    def last_contact(self) -> date | None:
        return max((c.when for c in self.contacts), default=None)

    @property
    def owes_money(self) -> bool:
        return self.amount_due_cents != 0

    def is_active(self) -> bool:
            return self.end_date == None and self.start_date != None
    
    def add_comment(self, text: str, when: date) -> None:
        self.comments.append(Comment(text, when))

    def age(self, day: date) -> int:
        age = day.year - self.date_of_birth.year

        # Check if the birthday has already occurred this year
        if (day.month, day.day) < (self.date_of_birth.month, self.date_of_birth.day):
            age -= 1
        return age

    def is_birthday(self, day: date) -> bool:
        if day.month == self.date_of_birth.month and day.day == self.date_of_birth.day:
            return True
        return False

    def log_contact(self, when: date, channel: CommunicationChannel, answered: bool) -> None:
        self.contacts.append(Contact(when, channel, answered))

    def needs_followup(self, when: date) -> bool:
        if not self.is_active:
            return False
        return self.next_contact is not None and self.next_contact <= when

    def welcoming_followup(self, when: date) -> bool:
        """ seperate from needs follow up because of future scripts"""
        if not self.is_active:
            return False
        if abs((when - self.start_date).days) == 7:
                return True
        months_apart = abs((when.year - self.start_date.year) * 12 + (when.month - self.start_date.month))
        if months_apart == 1 and when.day == self.start_date.day:
            return True

    def renewal_due(self, when: date) -> bool:
        if not self.is_active or self.payment_type != Payment.PIF:
            return False

        renewal_date = self.start_date + relativedelta(years=1)

        return when <= renewal_date <= when + relativedelta(months=1)


"""
in_risk
birthday
birthday offer (later)
in service: 
    - follow up 1 week, 1 month after getting started
    - 1 month prior to yearly plan getting over
    - get all in-risk
    - get all in one type of plan
    - get all who owe money
"""
