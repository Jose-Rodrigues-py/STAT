from copy import deepcopy

from stat_v2.domain.draft import Draft
from stat_v2.ports.draft_repository import DraftRepository

class InMemoryDraftRepository(DraftRepository):
    def __init__(self) -> None:
        self._drafts: dict[int, Draft] = {}
        self._next_id = 1

    def add(self, draft: Draft) -> Draft:
        for existing in self._drafts.values():
            same_person = draft.student_id == existing.student_id and draft.lead_id == existing.lead_id
            if same_person and existing.to_send == draft.to_send and existing.reason == draft.reason:
                raise ValueError("A draft with the same person, date, and reason already exists")
            
        entity = deepcopy(draft)
        entity.id = self._next_id
        self._next_id += 1
        self._drafts[entity.id] = entity
        return deepcopy(entity)

    def get(self, draft_id: int) -> Draft | None:
        draft = self._drafts.get(draft_id)
        return deepcopy(draft) if draft is not None else None

    def list_all(self) -> list[Draft]:
        ordered = sorted(self._drafts.values(), key=lambda item: item.id or 0)
        return [deepcopy(item) for item in ordered]

    def update(self, draft: Draft) -> None:
        if draft.id is None or draft.id not in self._drafts:
            raise KeyError(f"Draft {draft.id} does not exist")

        for existing in self._drafts.values():
            if existing.id == draft.id:
                continue
            same_person = draft.student_id == existing.student_id and draft.lead_id == existing.lead_id
            if same_person and existing.to_send == draft.to_send and existing.reason == draft.reason:
                raise ValueError("A draft with the same person, date, and reason already exists")
        
        self._drafts[draft.id] = deepcopy(draft)