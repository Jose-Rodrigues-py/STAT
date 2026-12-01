from stat_v2.domain.student import Student
from stat_v2.ports.student_repository import StudentRepository

class InMemoryStudentRepository(StudentRepository):
    def __init__(self) -> None:
        self._students: dict[int, Student] = {}
        self._next_id = 1

    def add(self, student: Student) -> Student:
        student.id = self._next_id
        self._students[student.id] = student
        self._next_id += 1
        return student

    def get(self, student_id: int) -> Student | None:
        return self._students.get(student_id)

    def list_all(self) -> list[Student]:
        return list(self._students.values())