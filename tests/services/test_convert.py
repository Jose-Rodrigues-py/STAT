from datetime import date
from dateutil.relativedelta import relativedelta
import pytest

from stat_v2.adapters.in_memory_lead_repository import InMemoryLeadRepository
from stat_v2.adapters.in_memory_student_repository import InMemoryStudentRepository
from stat_v2.domain.lead import Lead, LeadStatus
from stat_v2.domain.student import Payment, Program, State, Student, Academy
from stat_v2.services.convert import convert_lead_to_student


def test_convert_lead_puts_in_student_repo():
    leads_repo = InMemoryLeadRepository()
    students_repo = InMemoryStudentRepository()
    leads_repo.add(Lead(name="Ana", phone="932927297"))
    convert_lead_to_student(
        leads_repo,
        students_repo,
        lead_id=1,
        when=date(2026, 12, 1),
        date_of_birth=date(2002, 10, 1),
        payment=Payment.PIF,
        program=Program.ADULTS,
        academy=Academy.CO
    )
    student = students_repo.get(1)
    assert student.date_of_birth == date(2002, 10, 1)
    assert student.name == "Ana"
    assert student.phone == "932927297"
    assert student.state == State.VERY_GOOD
    assert student.start_date == date(2026, 12, 1)
    assert student.program == Program.ADULTS
    assert student.payment_type == Payment.PIF


def test_convert_unknown_id():
    leads_repo = InMemoryLeadRepository()
    students_repo = InMemoryStudentRepository()
    leads_repo.add(Lead(name="Ana", phone="932927297"))
    assert None == convert_lead_to_student(
        leads_repo,
        students_repo,
        lead_id=2,
        when=date(2026, 12, 1),
        date_of_birth=date(2002, 10, 1),
        payment=Payment.PIF,
        program=Program.ADULTS,
    )
    assert len(students_repo.list_all()) == 0


def test_convert_closed_lead_raises():
    leads_repo = InMemoryLeadRepository()
    students_repo = InMemoryStudentRepository()
    lead = Lead(name="Ana", phone="932927297")
    leads_repo.add(lead)
    lead.won()
    with pytest.raises(ValueError):
        convert_lead_to_student(
            leads_repo,
            students_repo,
            lead_id=1,
            when=date(2026, 12, 1),
            date_of_birth=date(2002, 10, 1),
            payment=Payment.PIF,
            program=Program.ADULTS,
        )
    assert len(students_repo.list_all()) == 0


def test_convert_lost_lead_raises():
    leads_repo = InMemoryLeadRepository()
    students_repo = InMemoryStudentRepository()
    lead = Lead(name="Ana", phone="932927297")
    lead.status = LeadStatus.LOST
    leads_repo.add(lead)
    with pytest.raises(ValueError):
        convert_lead_to_student(
            leads_repo,
            students_repo,
            lead_id=1,
            when=date(2026, 12, 1),
            date_of_birth=date(2002, 10, 1),
            payment=Payment.PIF,
            program=Program.ADULTS,
        )
    assert len(students_repo.list_all()) == 0


def test_convert_twice_raises():
    leads_repo = InMemoryLeadRepository()
    students_repo = InMemoryStudentRepository()
    lead = Lead(name="Ana", phone="932927297")
    leads_repo.add(lead)
    convert_lead_to_student(
        leads_repo,
        students_repo,
        lead_id=1,
        when=date(2026, 12, 1),
        date_of_birth=date(2002, 10, 1),
        payment=Payment.PIF,
        program=Program.ADULTS,
        academy=Academy.CO
    )
    assert len(students_repo.list_all()) == 1
    with pytest.raises(ValueError):
        convert_lead_to_student(
            leads_repo,
            students_repo,
            lead_id=1,
            when=date(2026, 12, 1),
            date_of_birth=date(2002, 10, 1),
            payment=Payment.PIF,
            program=Program.ADULTS,
        )
    assert len(students_repo.list_all()) == 1


def test_pif_plan_end():
    leads_repo = InMemoryLeadRepository()
    students_repo = InMemoryStudentRepository()
    lead = Lead(name="Ana", phone="932927297")
    leads_repo.add(lead)
    convert_lead_to_student(
        leads_repo,
        students_repo,
        lead_id=1,
        when=date(2026, 12, 1),
        date_of_birth=date(2002, 10, 1),
        payment=Payment.PIF,
        program=Program.ADULTS,
        academy=Academy.CO
    )
    student = students_repo.get(1)
    assert student.plan_end == date(2026, 12, 1) + relativedelta(years=1)


def test_monthly_plan_end():
    leads_repo = InMemoryLeadRepository()
    students_repo = InMemoryStudentRepository()
    lead = Lead(name="Ana", phone="932927297")
    leads_repo.add(lead)
    convert_lead_to_student(
        leads_repo,
        students_repo,
        lead_id=1,
        when=date(2026, 12, 1),
        date_of_birth=date(2002, 10, 1),
        payment=Payment.MONTHLY,
        program=Program.ADULTS,
        academy=Academy.CO
    )
    student = students_repo.get(1)
    assert student.plan_end == date(2026, 12, 1) + relativedelta(months=1)


def test_comments_copied_independently():
    leads_repo = InMemoryLeadRepository()
    students_repo = InMemoryStudentRepository()
    lead = Lead(name="Ana", phone="932927297", comments=["First note"])
    leads_repo.add(lead)
    convert_lead_to_student(
        leads_repo,
        students_repo,
        lead_id=1,
        when=date(2026, 12, 1),
        date_of_birth=date(2002, 10, 1),
        payment=Payment.PIF,
        program=Program.ADULTS,
        academy=Academy.CO
    )
    student = students_repo.get(1)
    assert student.comments == ["First note"]
    student.comments.append("Student note")
    assert "Student note" not in lead.comments


def test_lead_marked_closed_after_conversion():
    leads_repo = InMemoryLeadRepository()
    students_repo = InMemoryStudentRepository()
    lead = Lead(name="Ana", phone="932927297")
    leads_repo.add(lead)
    convert_lead_to_student(
        leads_repo,
        students_repo,
        lead_id=1,
        when=date(2026, 12, 1),
        date_of_birth=date(2002, 10, 1),
        payment=Payment.PIF,
        program=Program.ADULTS,
        academy=Academy.CO
    )
    assert leads_repo.get(1).status == LeadStatus.CLOSED

