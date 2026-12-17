import pytest

from datetime import date
from stat_v2.domain.student import Student, State, Payment
from stat_v2.domain.program import Program
from stat_v2.domain.contact import CommunicationChannel, Contact


TODAY = date(2026, 12, 17)

def make_renewal_student(**overrides) -> Student:
    values = dict(name="Ana", payment_type=Payment.PIF, start_date=date(2026, 1, 1), plan_end=date(2027, 1, 1))
    values.update(overrides)
    return Student(**values)


def test_age():
    student = Student(name="Ana", date_of_birth=date(2002, 10, 12))
    assert 23 == student.age(date(2026, 10, 11))
    assert 24 == student.age(date(2026, 10, 12))

def test_get_birthday():
    student = Student(name="Ana", date_of_birth=date(2002, 10, 12))
    assert True == student.is_birthday(date(2026, 10, 12))
    assert False == student.is_birthday(date(2026, 10, 10))

def test_no_date_of_birth():
    student = Student(name="Ana")
    with pytest.raises(ValueError):
        student.is_birthday(date(2026, 10, 10))

def test_owes():
    student = Student(name="Ana", date_of_birth=date(2002, 10, 12), amount_due_cents=0)
    assert False == student.owes_money
    student.amount_due_cents = 10
    assert True == student.owes_money

def test_is_active():
    student = Student(name="Ana", date_of_birth=date(2002, 10, 12), start_date=date(2023, 10, 10))
    assert True == student.is_active
    student.end_date = date(2026, 10, 10)
    assert False == student.is_active

def test_log_contact():
    student = Student(name="Ana")
    student.log_contact(date(2026, 10, 10), CommunicationChannel.WHATSAPP, True)
    assert date(2026, 10, 10) == student.last_contact
    assert student.contacts == [Contact(date(2026, 10, 10), CommunicationChannel.WHATSAPP, True)]

def test_needs_followup():
    student = Student(name="Ana", next_contact=date(2026, 10, 10), start_date=date(2022, 10, 10))
    assert False == student.needs_followup(date(2026, 9, 10))
    assert True == student.needs_followup(date(2026, 11, 10))

def test_needs_followup_inactive():
    student = Student(name="Ana", start_date=date(2022, 2, 2), next_contact=date(2026, 11, 10), end_date=date(2026, 10, 10))
    assert False == student.needs_followup(date(2026, 12, 10))

def test_welcoming_week():
    student = Student(name="Ana", start_date=date(2026, 10, 10)) # does not have next contact!!
    assert True == student.welcoming_followup(date(2026, 10, 17))

def test_welcoming_month():
    student = Student(name="Ana", start_date=date(2026, 10, 10)) 
    assert True == student.welcoming_followup(date(2026, 11, 10))

def test_renewal_due():
    student = Student(name="Ana", start_date=date(2026, 10, 10), payment_type=Payment.PIF, plan_end=date(2027, 10, 10)) 
    assert False == student.renewal_due(date(2027, 8, 11))
    assert True == student.renewal_due(date(2027, 9, 11))

def test_multi_year_renewal_due():
    student = Student(name="Ana", start_date=date(2023, 10, 10), payment_type=Payment.PIF, plan_end=date(2026, 12, 15))
    assert True == student.renewal_due(date(2026, 11, 29))

def test_followup_one_month_feb():
    student = Student(name="Ana", start_date=date(2025, 1, 31))
    assert True == student.welcoming_followup(date(2025, 2, 28))


@pytest.mark.parametrize("plan_end, expected", [
    (date(2026, 12, 16), False),  # yesterday
    (date(2026, 12, 17), True),   # today
    (date(2027, 1, 17), True),    # exactly one month ahead
    (date(2027, 1, 18), False),   # one day past the window
])
def test_renewal_window(plan_end, expected):
    student = make_renewal_student(plan_end=plan_end)
    assert student.renewal_due(TODAY) is expected

@pytest.mark.parametrize("overrides", [
    {"payment_type": Payment.MONTHLY},
    {"payment_type": Payment.OTHER},
    {"end_date": date(2026, 8, 8)},   # no longer active
    {"start_date": None},             # never started
    {"plan_end": None},
])
def test_renewal_not_due(overrides):
    student = make_renewal_student(**overrides)
    assert student.renewal_due(TODAY) is False