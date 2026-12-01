from stat_v2.adapters.in_memory_student_repository import InMemoryStudentRepository
from stat_v2.domain.student import Student, State, Payment
from stat_v2.services.students import *

def test_by_state_returns_only_students():
    repo = InMemoryStudentRepository()
    risk = repo.add(Student(name="Risky", state = State.IN_RISK))
    very_good = repo.add(Student(name="Chill", state = State.VERY_GOOD))
    caution = repo.add(Student(name="Caution", state = State.CAUTION))
    stable = repo.add(Student(name="Stable", state = State.STABLE))
    assert by_state(repo, State.IN_RISK) == [risk]
    assert by_state(repo, State.VERY_GOOD) == [very_good]
    assert by_state(repo, State.CAUTION) == [caution]
    assert by_state(repo, State.STABLE) == [stable]

def test_by_payment():
    repo = InMemoryStudentRepository()
    yearly = repo.add(Student(name="Yearly", payment_type = Payment.PIF))
    monthly = repo.add(Student(name = "monthly", payment_type = Payment.MONTHLY))
    assert by_payment_type(repo, Payment.PIF) == [yearly]
    assert by_payment_type(repo, Payment.MONTHLY) == [monthly]

def test_owes_money():
    repo = InMemoryStudentRepository()
    repo.add(Student(name = "good")) # default amount_due_cents is 0
    bad = repo.add(Student(name="bad", amount_due_cents=100))
    assert owing_money(repo) == [bad]

def test_by_birthday():
    repo = InMemoryStudentRepository()
    repo.add(Student(name = "not_today", date_of_birth=date(2006, 10, 10)))
    person = repo.add(Student(name="person", date_of_birth=date(2006, 9, 9)))
    assert by_birthday_today(repo, date(2026, 9, 9)) == [person]

def test_by_renewal():
    repo = InMemoryStudentRepository()
    ana = repo.add(Student(name = "Ana", payment_type=Payment.PIF, start_date=date(2020, 10, 10), plan_end=date(2026, 10, 10)))
    repo.add(Student(name="notAnymore", payment_type=Payment.PIF, start_date=date(2025, 10, 10), end_date=date(2026, 8, 8)))
    repo.add(Student(name="notYet", payment_type=Payment.PIF, start_date=date(2026, 8, 9), plan_end=date(2027, 8, 10)))
    assert by_renewals(repo, date(2026, 9, 10)) == [ana]