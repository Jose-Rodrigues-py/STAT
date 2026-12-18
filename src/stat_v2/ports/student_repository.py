# src/stat_v2/ports/student_repository.py
from abc import ABC, abstractmethod
from stat_v2.domain.student import Student

class StudentRepository(ABC):
    @abstractmethod
    def add(self, student: Student) -> Student:
        """Store a new student and return it with its id assigned."""

    @abstractmethod
    def get(self, student_id: int) -> Student | None:
        """Return the student, or None if it doesn't exist."""

    @abstractmethod
    def list_all(self) -> list[Student]:
        """Return every student."""

    @abstractmethod
    def update(self, student: Student) -> None:
        """ Update info about one student """