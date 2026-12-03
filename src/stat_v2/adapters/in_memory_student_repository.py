from stat_v2.domain.student import Student
from stat_v2.ports.student_repository import StudentRepository

from copy import deepcopy

class InMemoryStudentRepository(StudentRepository):
    def __init__(self) -> None:
        self._students: dict[int, Student] = {}
        self._next_id = 1

    def add(self, student: Student) -> Student:
        entity = deepcopy(student)
        entity.id = self._next_id
        self._next_id += 1
        self._students[entity.id] = entity
        return deepcopy(entity)

    def get(self, student_id: int) -> Student | None:
        student = self._students.get(student_id)
        return deepcopy(student) if student is not None else None

    def list_all(self) -> list[Student]:
        ordered = sorted(self._students.values(), key = lambda item: item.id or 0)
        return [deepcopy(item) for item in ordered]

    def update(self, student: Student) -> None:
        if student.id is None or student.id not in self._students:
            raise KeyError(f"Student {student.id} does not exist")
        self._students[student.id] = deepcopy(student)