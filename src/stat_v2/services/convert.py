from datetime import date
from dateutil.relativedelta import relativedelta

from stat_v2.domain.lead import Lead, LeadStatus
from stat_v2.domain.student import Student, Payment, State, Program
from stat_v2.ports.lead_repository import LeadRepository
from stat_v2.ports.student_repository import StudentRepository

def convert_lead_to_student(repo_leads: LeadRepository, repo_students: StudentRepository, lead_id: int, when: date, date_of_birth: date, payment: Payment, program: Program) -> Student | None:
    # should add threads? and a timer to avoid double clicks?
    info = repo_leads.get(lead_id)
    if info is None: 
        return None
    if info.status == LeadStatus.CLOSED or info.status == LeadStatus.LOST:
        raise ValueError
    
    end_of_plan = when
    if payment == Payment.PIF:
        end_of_plan += relativedelta(years=1)
    else: 
        end_of_plan += relativedelta(months=1) 

    new_student = Student(
        name = info.name,
        date_of_birth = date_of_birth,
        phone = info.phone,
        state = State.VERY_GOOD,
        start_date = when,
        plan_end = end_of_plan,
        academy = info.academy,
        program = program,
        comments = list(info.comments), # different copies, so changes to one don't affect the other
        payment_type = payment
        )
    
    info.won() # mark lead as closed
    repo_students.add(new_student)
    repo_leads.update(info) 
    return new_student