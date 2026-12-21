from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from stat_v2.api.get_repos import get_lead_repo, get_student_repo, get_message_writer
from stat_v2.api.schemas import DraftOut, DraftChange
from stat_v2.api.get_repos import get_draft_repo, get_draft_or_404
from stat_v2.db.session import get_session
from stat_v2.ports.student_repository import StudentRepository
from stat_v2.ports.lead_repository import LeadRepository
from stat_v2.ports.draft_repository import DraftRepository
from stat_v2.ports.message_writer import MessageWriter, ModelUnavailable
from stat_v2.services.final_draft_gen import generate_all_drafts, create_for_reactivation
from stat_v2.domain.draft import Reason, Draft, DraftStatus
from stat_v2.services.drafts import (
    due_today,
    by_reason,
    by_status,
    running_late,
    get_already_sent
)

router = APIRouter(prefix="/drafts", tags=["Drafts"])

def _save(draft: Draft, repo: DraftRepository, session: Session) -> DraftOut:
    repo.update(draft)
    session.commit()
    return DraftOut.model_validate(draft)

def _many(drafts: list[Draft]) -> list[DraftOut]:
    return [DraftOut.model_validate(draft) for draft in drafts]


@router.get("", response_model=list[DraftOut])
def list_drafts(reason: Reason | None = None, status: DraftStatus | None = None, repo: DraftRepository = Depends(get_draft_repo)):
    if reason is not None and status is not None:
        drafts = [d for d in by_reason(repo, reason) if d.status == status]
    elif reason is not None:
        drafts = by_reason(repo, reason)
    elif status is not None:
        drafts = by_status(repo, status)
    else:
        drafts = repo.list_all()

    return _many(drafts)

@router.post("/generate", response_model=list[DraftOut])
def generate_drafts(
    to_send: date,
    writer: MessageWriter = Depends(get_message_writer), student_repo: StudentRepository = Depends(get_student_repo),
    lead_repo: LeadRepository = Depends(get_lead_repo), draft_repo: DraftRepository = Depends(get_draft_repo),
    session: Session = Depends(get_session),
):
    try:
        drafts = generate_all_drafts(writer=writer, student_repo=student_repo, lead_repo=lead_repo, draft_repo=draft_repo, when=to_send)
    except ModelUnavailable:
        session.commit()
        raise

    session.commit()
    return _many(drafts)

@router.post("/generate/reactivation", response_model=list[DraftOut])
def generate_drafts_for_reactivation(
        lost_since: date, to_send: date,
        writer: MessageWriter = Depends(get_message_writer), student_repo: StudentRepository = Depends(get_student_repo),
        lead_repo: LeadRepository = Depends(get_lead_repo), draft_repo: DraftRepository = Depends(get_draft_repo),
        session: Session = Depends(get_session),
    ):
    if lost_since > date.today():
        raise HTTPException(status_code=422, detail="lost_since cannot be in the future")
    try:
        drafts = create_for_reactivation(writer=writer, lead_repo=lead_repo, draft_repo=draft_repo, lost_since=lost_since,when=to_send)
    except ModelUnavailable:
        session.commit()
        raise

    session.commit()
    return _many(drafts)


@router.get("/due", response_model = list[DraftOut])
def drafts_due_today(repo: DraftRepository = Depends(get_draft_repo)):
    return _many(due_today(repo, date.today()))

@router.get("/late", response_model = list[DraftOut])
def drafts_late(repo: DraftRepository = Depends(get_draft_repo)):
    return _many(running_late(repo, date.today()))

@router.get("/already_sent", response_model = list[DraftOut])
def already_sent(repo: DraftRepository = Depends(get_draft_repo)):
    return _many(get_already_sent(repo))

@router.patch("/{draft_id}/edit_text", response_model = DraftOut)
def edit_text(body: DraftChange, draft: Draft = Depends(get_draft_or_404), repo: DraftRepository = Depends(get_draft_repo), session: Session = Depends(get_session)):
    draft.change_text(body.text)
    return _save(draft, repo, session)

@router.patch("/{draft_id}/dismiss", response_model = DraftOut)
def dismiss(draft: Draft = Depends(get_draft_or_404), repo: DraftRepository = Depends(get_draft_repo), session: Session = Depends(get_session)):
    draft.change_status(DraftStatus.DISMISSED)
    return _save(draft, repo, session)

@router.patch("/{draft_id}/send", response_model = DraftOut)
def send(draft: Draft = Depends(get_draft_or_404), repo: DraftRepository = Depends(get_draft_repo), session: Session = Depends(get_session)):
    draft.mark_sent(date.today())
    return _save(draft, repo, session)