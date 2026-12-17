from datetime import date

from dateutil.relativedelta import relativedelta

from stat_v2.domain.lead import Lead
from stat_v2.domain.program import Program
from stat_v2.domain.student import Payment, State, Student, Academy
from stat_v2.ports.lead_repository import LeadRepository
from stat_v2.ports.student_repository import StudentRepository


def convert_lead_to_student(
    repo_leads: LeadRepository, repo_students: StudentRepository,
    lead_id: int, when: date, date_of_birth: date, payment: Payment, program: Program,
    academy: Academy | None = None, phone: str | None = None,
) -> Student | None:
    lead = repo_leads.get(lead_id)
    if lead is None:
        return None

    final_academy = academy or lead.academy
    final_phone = phone or lead.phone
    if final_academy is None:
        raise ValueError("A student needs an academy")
    if not final_phone:
        raise ValueError("A student needs a phone")

    lead.won()

    to_add = Student(
        name=lead.name,
        date_of_birth=date_of_birth,
        phone=final_phone,
        state=State.VERY_GOOD,
        start_date=when,
        academy=final_academy,
        program=program,
        comments=list(lead.comments),
        payment_type=payment,
    )
    to_add.set_plan_end()
    saved = repo_students.add(to_add)
    repo_leads.update(lead)
    return saved