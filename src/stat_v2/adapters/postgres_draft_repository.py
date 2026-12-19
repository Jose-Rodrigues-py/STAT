from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from typing import NoReturn

from stat_v2.db.mappers import apply_draft_to_row, draft_to_domain
from stat_v2.db.models import DraftRow
from stat_v2.domain.draft import Draft
from stat_v2.ports.draft_repository import DraftRepository

class PostgresDraftRepository(DraftRepository):

    DUPLICATE_CONSTRAINTS = {"uq_draft_student_reason_to_send" ,"uq_draft_lead_reason_to_send"}

    def __init__(self, session: Session) -> None:
        self._session = session

    def _translate_integrity_error(self, exc: IntegrityError) -> NoReturn:
        constraint_name = getattr(getattr(exc.orig, "diag", None), "constraint_name", None)

        if constraint_name in self.DUPLICATE_CONSTRAINTS:
            raise ValueError("Duplicate draft") from exc

        raise exc

    def add(self, draft: Draft) -> Draft:
        row = DraftRow()
        apply_draft_to_row(draft, row)

        try:
            with self._session.begin_nested():
                self._session.add(row)
                self._session.flush()
        except IntegrityError as exc:
            self._translate_integrity_error(exc)

        self._session.refresh(row)
        return draft_to_domain(row)

    def get(self, draft_id: int) -> Draft | None:
        row = self._session.get(DraftRow, draft_id)

        if row is None:
            return None

        return draft_to_domain(row)

    def list_all(self) -> list[Draft]:
        rows = self._session.scalars(select(DraftRow).order_by(DraftRow.id)).all()

        return [draft_to_domain(row) for row in rows]

    def update(self, draft: Draft) -> None:
        if draft.id is None:
            raise KeyError("Cannot update a draft without an id")

        row = self._session.get(DraftRow, draft.id)

        if row is None:
            raise KeyError(f"Draft {draft.id} does not exist")

        try:
            with self._session.begin_nested():
                apply_draft_to_row(draft, row)
                self._session.flush()
        except IntegrityError as exc:
            self._translate_integrity_error(exc)

        self._session.refresh(row)