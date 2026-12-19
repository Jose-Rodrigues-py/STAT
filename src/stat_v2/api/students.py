from datetime import date

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from stat_v2.api.get_repos import get_student_or_404, get_student_repo, get_message_writer
from stat_v2.api.schemas import (
    CommentCreate,
    StudentContactCreate,
    StudentCreate,
    StudentChange,
    StudentOut,
    DraftOut
)
from stat_v2.db.session import get_session
from stat_v2.domain.student import Payment, State, Student
from stat_v2.domain.draft import Reason
from stat_v2.ports.student_repository import StudentRepository
from stat_v2.ports.message_writer import MessageWriter
from stat_v2.services.students import (
    by_birthday_today,
    by_follow_up,
    by_payment_type,
    by_renewals,
    by_state,
    by_welcoming_follow_up,
    owing_money,
    get_all_students, 
    children_birthday
)
from stat_v2.services.messages import draft_message

router = APIRouter(prefix="/students", tags=["Students"])


def _many(students: list[Student]) -> list[StudentOut]:
    return [StudentOut.model_validate(student) for student in students]


def _save(student: Student, repo: StudentRepository, session: Session) -> StudentOut:
    repo.update(student)
    session.commit()
    return StudentOut.model_validate(student)


@router.post("", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
def add_student(body: StudentCreate, repo: StudentRepository = Depends(get_student_repo), session: Session = Depends(get_session)):
    """Adds a student."""
    to_add = Student(**body.model_dump())
    if body.plan_end is None:
        to_add.set_plan_end()
    saved = repo.add(to_add)
    session.commit()
    return StudentOut.model_validate(saved)


@router.get("", response_model = list[StudentOut])
def get_all(repo: StudentRepository = Depends(get_student_repo)):
    """ for testing the endpoints """
    return _many(get_all_students(repo))


@router.get("/birthdays", response_model=list[StudentOut])
def students_with_birthday_today(repo: StudentRepository = Depends(get_student_repo)):
    return _many(by_birthday_today(repo, date.today()))


@router.get("/children_bday", response_model=list[StudentOut])
def get_children_birthdays(repo: StudentRepository = Depends(get_student_repo)):
    return _many(children_birthday(repo, date.today()))


@router.get("/renewals", response_model=list[StudentOut])
def students_due_for_renewal(repo: StudentRepository = Depends(get_student_repo)):
    return _many(by_renewals(repo, date.today()))


@router.get("/follow-ups", response_model=list[StudentOut])
def students_to_follow_up(repo: StudentRepository = Depends(get_student_repo)):
    return _many(by_follow_up(repo, date.today()))


@router.get("/welcoming-follow-ups", response_model=list[StudentOut])
def students_to_welcome(repo: StudentRepository = Depends(get_student_repo)):
    return _many(by_welcoming_follow_up(repo, date.today()))


@router.get("/owing", response_model=list[StudentOut])
def students_owing_money(repo: StudentRepository = Depends(get_student_repo)):
    return _many(owing_money(repo))


@router.get("/payment-type", response_model=list[StudentOut])
def students_with_payment_type(payment: Payment, repo: StudentRepository = Depends(get_student_repo)):
    return _many(by_payment_type(repo, payment))


@router.get("/state", response_model=list[StudentOut])
def students_with_state(state: State, repo: StudentRepository = Depends(get_student_repo)):
    return _many(by_state(repo, state))


@router.patch("/{student_id}", response_model=StudentOut)
def change_Student(body: StudentChange, student: Student = Depends(get_student_or_404), repo: StudentRepository = Depends(get_student_repo), session: Session = Depends(get_session)):
    """Changes plain fields. Only the fields sent are changed; an explicit null clears one."""
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(student, field, value)
    return _save(student, repo, session)


@router.get("/{student_id}", response_model=StudentOut)
def get_student(student: Student = Depends(get_student_or_404)):
    return StudentOut.model_validate(student)


@router.post("/{student_id}/contacts", response_model=StudentOut)
def add_contact(
    body: StudentContactCreate, student: Student = Depends(get_student_or_404),
    repo: StudentRepository = Depends(get_student_repo), session: Session = Depends(get_session)
):
    student.log_contact(body.when, body.channel, body.answered)
    return _save(student, repo, session)


@router.post("/{student_id}/comments", response_model=StudentOut)
def add_comment(
    body: CommentCreate, student: Student = Depends(get_student_or_404), 
    repo: StudentRepository = Depends(get_student_repo), session: Session = Depends(get_session)
):
    student.add_comment(body.text, body.when or date.today())
    return _save(student, repo, session)


@router.post("/{student_id}/charge-fee", response_model=StudentOut)
def charge(amount: int, student: Student = Depends(get_student_or_404),
    repo: StudentRepository = Depends(get_student_repo), session: Session = Depends(get_session)
    ):
    student.charge(amount)
    return _save(student, repo, session)


@router.post("/{student_id}/register-payment", response_model=StudentOut)
def register_payment(amount: int, student: Student = Depends(get_student_or_404),
    repo: StudentRepository = Depends(get_student_repo), session: Session = Depends(get_session)
    ):
    student.register_payment(amount)
    return _save(student, repo, session)

## AI

@router.post("/{student_id}/draft", response_model=DraftOut)
def draft_for_student(reason: Reason, student: Student = Depends(get_student_or_404), writer: MessageWriter = Depends(get_message_writer)):
    return DraftOut(text=draft_message(writer, student, reason, date.today()))