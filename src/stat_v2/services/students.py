from datetime import date
from dateutil.relativedelta import relativedelta

from stat_v2.domain.student import Student, State, Payment
from stat_v2.ports.student_repository import StudentRepository

def by_state(repo: StudentRepository, state: State) -> list[Student]:
    return [student for student in repo.list_all() if student.state == state]

def by_payment_type(repo: StudentRepository, payment: Payment) -> list[Student]:
    return [student for student in repo.list_all() if student.payment_type == payment]

def owing_money(repo: StudentRepository) -> list[Student]:
    return [student for student in repo.list_all() if student.owes_money]

def by_birthday_today(repo: StudentRepository, when: date) -> list[Student]: 
    return [student for student in repo.list_all() if student.is_birthday(day = when)]

def children_birthday(repo: StudentRepository, when: date) -> list[Student]:
    """ get children (<= 10 years old ) whose birthday is one month from now """
    to_return = []
    for student in repo.list_all():
        if student.age(when) < 10 and student.is_birthday(day = when + relativedelta(months = 1)):
            to_return.append(student)
    return to_return

def by_renewals(repo: StudentRepository, when: date) -> list[Student]:
    return [student for student in repo.list_all() if student.plan_end and student.renewal_due(when= when)]

def by_follow_up(repo: StudentRepository, when: date) -> list[Student]:
    return [student for student in repo.list_all() if student.needs_followup(when = when)]

def by_welcoming_follow_up(repo: StudentRepository, when: date) -> list[Student]:
    return [student for student in repo.list_all() if student.welcoming_followup(when = when)]

def get_all_students(repo: StudentRepository) -> list[Student]:
    return [student for student in repo.list_all()]