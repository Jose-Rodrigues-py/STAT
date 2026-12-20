from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from stat_v2.adapters.postgres_lead_repository import PostgresLeadRepository
from stat_v2.adapters.postgres_student_repository import PostgresStudentRepository
from stat_v2.adapters.postgres_draft_repository import PostgresDraftRepository
from stat_v2.db.session import get_session
from stat_v2.domain.lead import Lead
from stat_v2.domain.student import Student
from stat_v2.domain.draft import Draft
from stat_v2.ports.lead_repository import LeadRepository
from stat_v2.ports.student_repository import StudentRepository
from stat_v2.ports.draft_repository import DraftRepository
from stat_v2.ports.message_writer import MessageWriter
from stat_v2.adapters.ollama_message_writer import OllamaMessageWriter

def get_lead_repo(session: Session = Depends(get_session)) -> LeadRepository:
    return PostgresLeadRepository(session)

def get_student_repo(session: Session = Depends(get_session)) -> StudentRepository:
    return PostgresStudentRepository(session)

def get_lead_or_404(lead_id: int, repo: LeadRepository = Depends(get_lead_repo)) -> Lead:
    lead = repo.get(lead_id)
    if lead is None:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead

def get_student_or_404(student_id: int, repo: StudentRepository = Depends(get_student_repo)) -> Student:
    student = repo.get(student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return student

def get_message_writer() -> MessageWriter:
    return OllamaMessageWriter()

def get_draft_repo(session: Session = Depends(get_session)) -> DraftRepository:
    return PostgresDraftRepository(session)

def get_draft_or_404(draft_id: int, repo: DraftRepository = Depends(get_draft_repo)) -> Draft:
    draft = repo.get(draft_id)
    if draft is None:
        raise HTTPException(status_code=404, detail="Draft not found")
    return draft