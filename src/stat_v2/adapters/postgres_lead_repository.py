"""
add(lead): 
    create a LeadRow(), 
    apply the lead to it, 
    add it to the session, 
    flush() (this assigns the id), 
    then reload it and return lead_to_domain(row).
get(id): 
    session.get(LeadRow, id). 
    Return None if it's missing, otherwise the converted lead.
list_all(): 
    select all rows ordered by id
    and convert each one.
update(lead): 
    raise KeyError for an unknown or None id (the contract requires it), 
    otherwise load the row, 
    apply the lead and flush.
"""
from sqlalchemy.orm import Session
from sqlalchemy import select

from stat_v2.db.mappers import apply_lead_to_row, lead_to_domain
from stat_v2.db.models import LeadRow
from stat_v2.domain.lead import Lead
from stat_v2.ports.lead_repository import LeadRepository


class PostgresLeadRepository(LeadRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, lead: Lead) -> Lead:
        row = LeadRow()
        apply_lead_to_row(lead, row)
        self._session.add(row)
        self._session.flush()     
        self._session.refresh(row)
        return lead_to_domain(row)
        
    def get(self, lead_id: int) -> Lead | None: 
        row = self._session.get(LeadRow, lead_id)
        if row is None: 
            return None
        return lead_to_domain(row)
        
    def list_all(self) -> list[Lead]: 
        rows = self._session.scalars(select(LeadRow).order_by(LeadRow.id)).all()
        return [lead_to_domain(row) for row in rows]
    
    def update(self, lead: Lead) -> None:
        if lead.id is None:
            raise KeyError("Cannot update a lead without an id")
        row = self._session.get(LeadRow, lead.id)  
        if row is None:
            raise KeyError(f"Lead {lead.id} does not exist")
        apply_lead_to_row(lead, row)                    # changes its attributes
        self._session.flush()                           # the UPDATE is sent here
        self._session.refresh(row)