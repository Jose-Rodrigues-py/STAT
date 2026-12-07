from sqlalchemy.orm import Session
from sqlalchemy import select

from stat_v2.db.mappers import apply_student_to_row, student_to_domain
from stat_v2.db.models import StudentRow
from stat_v2.domain.student import Student
from stat_v2.ports.student_repository import StudentRepository


class PostgresStudentRepository(StudentRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, student: Student) -> Student:
        row = StudentRow()
        apply_student_to_row(student, row)
        self._session.add(row)
        self._session.flush()     
        self._session.refresh(row)
        return student_to_domain(row)
        
    def get(self, student_id: int) -> Student | None: 
        row = self._session.get(StudentRow, student_id)
        if row is None: 
            return None
        return student_to_domain(row)
        
    def list_all(self) -> list[Student]: 
        rows = self._session.scalars(select(StudentRow).order_by(StudentRow.id)).all()
        return [student_to_domain(row) for row in rows]
    
    def update(self, student: Student) -> None:
        if student.id is None:
            raise KeyError("Cannot update a student without an id")
        row = self._session.get(StudentRow, student.id)  
        if row is None:
            raise KeyError(f"Student {student.id} does not exist")
        apply_student_to_row(student, row)                    # changes its attributes
        self._session.flush()                           # the UPDATE is sent here
        self._session.refresh(row)