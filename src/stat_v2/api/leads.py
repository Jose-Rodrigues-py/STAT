from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from stat_v2.api.get_repos import get_lead_or_404, get_lead_repo, get_student_repo, get_message_writer
from stat_v2.api.schemas import (
    CommentCreate,
    ConvertRequest,
    LeadChange,
    LeadContactCreate,
    LeadCreate,
    LeadOut,
    LostRequest,
    StudentOut,
    DraftOut
)
from stat_v2.db.session import get_session
from stat_v2.domain.academy import Academy
from stat_v2.domain.lead import Lead, LeadStatus
from stat_v2.domain.draft import Reason
from stat_v2.ports.lead_repository import LeadRepository
from stat_v2.ports.student_repository import StudentRepository
from stat_v2.ports.message_writer import MessageWriter
from stat_v2.services.convert import convert_lead_to_student
from stat_v2.services.leads import follow_ups_due, reactivate
from stat_v2.services.messages import draft_message

router = APIRouter(prefix="/leads", tags=["Leads"])


def _save(lead: Lead, repo: LeadRepository, session: Session) -> LeadOut:
    repo.update(lead)
    session.commit()
    return LeadOut.model_validate(lead)

@router.post("", response_model=LeadOut, status_code=status.HTTP_201_CREATED)
def add_lead(body: LeadCreate, repo: LeadRepository = Depends(get_lead_repo), session: Session = Depends(get_session)):
    """Adds a lead."""
    saved = repo.add(Lead(**body.model_dump()))
    session.commit()
    return LeadOut.model_validate(saved)


@router.get("", response_model=list[LeadOut])
def list_leads(status_filter: LeadStatus | None = Query(None, alias="status"), academy: Academy | None = None,
    limit: int = Query(100, ge=1, le=500), repo: LeadRepository = Depends(get_lead_repo)):
    """Lists leads, optionally filtered by status and/or academy."""
    leads = repo.list_all()
    if status_filter is not None:
        leads = [lead for lead in leads if lead.status == status_filter]
    if academy is not None:
        leads = [lead for lead in leads if lead.academy == academy]
    return [LeadOut.model_validate(lead) for lead in leads[:limit]]


@router.get("/reactive", response_model = list[LeadOut])
def get_leads_to_reactive(lost_since: date, repo: LeadRepository = Depends(get_lead_repo)):
    """ retuns all leads lost since 'lost_since' """       
    return [LeadOut.model_validate(l) for l in reactivate(lost_since, repo)]


@router.get("/follow-ups", response_model=list[LeadOut])
def leads_to_follow_up(repo: LeadRepository = Depends(get_lead_repo)):
    """Leads that need to be followed up today."""
    return [LeadOut.model_validate(lead) for lead in follow_ups_due(repo, date.today())]


@router.get("/{lead_id}", response_model=LeadOut)
def get_lead(lead: Lead = Depends(get_lead_or_404)):
    """Returns one lead."""
    return LeadOut.model_validate(lead)


@router.patch("/{lead_id}", response_model=LeadOut)
def change_lead(body: LeadChange, lead: Lead = Depends(get_lead_or_404), repo: LeadRepository = Depends(get_lead_repo), session: Session = Depends(get_session)):
    """Changes plain fields. Only the fields sent are changed; an explicit null clears one."""
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(lead, field, value)
    return _save(lead, repo, session)


@router.post("/{lead_id}/reopen", response_model = LeadOut)
def reopen_lead(lead: Lead = Depends(get_lead_or_404), repo: LeadRepository = Depends(get_lead_repo), session: Session = Depends(get_session)):
    """ sets lead status as REACTIVATED, to be called if reactivated lead answers """
    lead.reopen()
    return _save(lead, repo, session)


@router.post("/{lead_id}/contacts", response_model=LeadOut)
def add_contact(body: LeadContactCreate, lead: Lead = Depends(get_lead_or_404), repo: LeadRepository = Depends(get_lead_repo), session: Session = Depends(get_session)):
    """Logs a contact attempt, with an optional outcome."""
    lead.log_contact_attempt(body.when, body.channel, body.answered, body.outcome, body.lost_reason)
    return _save(lead, repo, session)


@router.post("/{lead_id}/comments", response_model=LeadOut)
def add_comment(body: CommentCreate, lead: Lead = Depends(get_lead_or_404), repo: LeadRepository = Depends(get_lead_repo), session: Session = Depends(get_session)):
    lead.add_comment(body.text, body.when or date.today())
    return _save(lead, repo, session)


@router.post("/{lead_id}/scheduling", response_model=LeadOut)
def set_scheduling(lead: Lead = Depends(get_lead_or_404), repo: LeadRepository = Depends(get_lead_repo), session: Session = Depends(get_session)):
    lead.scheduling()
    return _save(lead, repo, session)


@router.post("/{lead_id}/intro", response_model=LeadOut)
def book_intro(lead: Lead = Depends(get_lead_or_404), repo: LeadRepository = Depends(get_lead_repo), session: Session = Depends(get_session)):
    lead.book_intro()
    return _save(lead, repo, session)


@router.post("/{lead_id}/intro/cancel", response_model=LeadOut)
def cancel_intro(lead: Lead = Depends(get_lead_or_404), repo: LeadRepository = Depends(get_lead_repo), session: Session = Depends(get_session)):
    lead.cancel_intro()
    return _save(lead, repo, session)


@router.post("/{lead_id}/intro/done", response_model=LeadOut)
def mark_intro_done(lead: Lead = Depends(get_lead_or_404), repo: LeadRepository = Depends(get_lead_repo), session: Session = Depends(get_session)):
    lead.mark_intro_done()
    return _save(lead, repo, session)


@router.post("/{lead_id}/lost", response_model=LeadOut)
def lose_lead(body: LostRequest, lead: Lead = Depends(get_lead_or_404),
              repo: LeadRepository = Depends(get_lead_repo), session: Session = Depends(get_session)
):
    lead.lost(body.reason)
    return _save(lead, repo, session)


@router.post("/{lead_id}/convert", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
def convert_lead(lead_id: int, body: ConvertRequest, repo_lead: LeadRepository = Depends(get_lead_repo),
    repo_student: StudentRepository = Depends(get_student_repo), session: Session = Depends(get_session)
):
    """Turns a lead into a student. Both writes share one transaction."""
    student = convert_lead_to_student(
        repo_leads = repo_lead,
        repo_students = repo_student,
        lead_id = lead_id,
        when = body.start_date or date.today(),
        date_of_birth = body.date_of_birth,
        payment = body.payment,
        program = body.program,
        academy = body.academy, 
        phone = body.phone
    )
    if student is None:
        raise HTTPException(status_code=404, detail="Lead not found")
    session.commit()
    return StudentOut.model_validate(student)

## AI

@router.post("/{lead_id}/draft", response_model=DraftOut)
def draft_for_lead(reason: Reason, lead: Lead = Depends(get_lead_or_404), writer: MessageWriter = Depends(get_message_writer)):
    return DraftOut(text=draft_message(writer, lead, reason, date.today()))