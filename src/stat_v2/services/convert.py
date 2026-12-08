from datetime import date

from dateutil.relativedelta import relativedelta

from stat_v2.domain.lead import Lead
from stat_v2.domain.program import Program
from stat_v2.domain.student import Payment, State, Student
from stat_v2.ports.lead_repository import LeadRepository
from stat_v2.ports.student_repository import StudentRepository


def convert_lead_to_student(
    repo_leads: LeadRepository, repo_students: StudentRepository,
    lead_id: int, when: date, date_of_birth: date, payment: Payment, program: Program,
) -> Student | None:
    lead = repo_leads.get(lead_id)
    if lead is None:
        return None

    lead.won() 
    plan_length = relativedelta(years=1) if payment == Payment.PIF else relativedelta(months=1)
    saved = repo_students.add(
        Student(
            name=lead.name,
            date_of_birth=date_of_birth,
            phone=lead.phone,
            state=State.VERY_GOOD,
            start_date=when,
            plan_end=when + plan_length,
            academy=lead.academy,
            program=program,
            comments=list(lead.comments),
            payment_type=payment,
        )
    )
    repo_leads.update(lead)
    return saved