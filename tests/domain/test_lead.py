import pytest

from datetime import date
from stat_v2.domain.lead import Lead, LeadStatus, Comment, Origin, InvalidTransition
from stat_v2.domain.contact import CommunicationChannel
from tests.services.leads import make_lead

def test_logging_a_contact_marks_lead_as_contacted():
    lead = Lead(name="Ana")
    lead.log_contact_attempt(date(2026, 11, 10), CommunicationChannel.WHATSAPP, True, LeadStatus.CONTACTED)
    assert lead.status == LeadStatus.CONTACTED

def test_logging_failed():
    lead = Lead(name="Ana")
    lead.log_contact_attempt(date(2026, 11, 10), CommunicationChannel.WHATSAPP, False, LeadStatus.TRYING)
    assert lead.status == LeadStatus.TRYING

def test_lead_in_trying_becomes_contacted_after_successful_attempt():
    lead = Lead(name="Ana")
    lead.log_contact_attempt(date(2026, 11, 10), CommunicationChannel.PHONE, True, LeadStatus.TRYING)
    lead.log_contact_attempt( date(2026, 11, 12), CommunicationChannel.PHONE, True, LeadStatus.CONTACTED )
    assert lead.status == LeadStatus.CONTACTED

def test_first_and_last_contact_come_from_logged_contacts():
    lead = Lead(name="Ana")
    lead.log_contact_attempt(date(2026, 11, 10), CommunicationChannel.PHONE, True, LeadStatus.SCHEDULING)
    lead.log_contact_attempt(date(2026, 11, 14), CommunicationChannel.WHATSAPP, True, LeadStatus.SCHEDULING)
    assert lead.first_contact == date(2026, 11, 10)
    assert lead.last_contact == date(2026, 11, 14)

def test_needs_followup_when_next_contact_is_today():
    lead = Lead(name="Ana", next_contact=date(2026, 11, 28))
    assert lead.needs_followup(today=date(2026, 11, 28))

def test_needs_followup_when_next_contact_is_overdue():
    lead = Lead(name="Ana", next_contact=date(2026, 11, 20))
    assert lead.needs_followup(today=date(2026, 11, 28))

def test_does_not_need_followup_when_next_contact_is_in_future():
    lead = Lead(name="Ana", next_contact=date(2026, 12, 1))
    assert not lead.needs_followup(today=date(2026, 11, 28))

def test_lost_lead_never_needs_followup():
    lead = Lead(name="Ana", next_contact=date(2026, 11, 1))
    lead.lost("no time")
    assert not lead.needs_followup(today=date(2026, 11, 28))

def test_book_intro():
    lead = Lead(name="Ana")
    lead.book_intro()
    assert lead.status == LeadStatus.INTRO_BOOKED

def test_cancel_intro():
    lead = Lead(name="Ana")
    lead.book_intro()
    lead.cancel_intro()
    assert lead.status == LeadStatus.INTRO_CANCELLED

def test_cannot_cancel_intro_if_not_booked():
    lead = Lead(name="Ana")
    with pytest.raises(ValueError):
        lead.cancel_intro()

def test_mark_intro_done():
    lead = Lead(name="Ana")
    lead.book_intro()
    lead.mark_intro_done()
    assert lead.status == LeadStatus.INTRO_DONE

def test_cannot_mark_intro_done_if_not_booked():
    lead = Lead(name="Ana")
    with pytest.raises(ValueError):
        lead.mark_intro_done()

def test_new_comment():
    lead = Lead(name="Ana")
    lead.add_comment("wants to exercise", date(2026, 12, 2))
    assert lead.comments == [Comment("wants to exercise", date(2026, 12, 2))]

def test_cannot_contact_lost_lead():
    lead = Lead(name="Ana")
    lead.lost("no time")

    with pytest.raises(ValueError):
        lead.log_contact_attempt( date(2026, 11, 10), CommunicationChannel.PHONE, True, LeadStatus.CONTACTED)

def test_empty_lost_reason_is_not_allowed():
    lead = Lead(name="Ana")
    with pytest.raises(ValueError):
        lead.lost("   ")

def test_log_contact_INTRO():
    lead = Lead(name="Ana")
    lead.log_contact_attempt(date(2026, 11, 10), CommunicationChannel.PHONE, True, LeadStatus.INTRO_BOOKED)
    assert lead.status == LeadStatus.INTRO_BOOKED

def test_log_contact_scheduling_outcome():
    lead = Lead(name="Ana")
    lead.log_contact_attempt(date(2026, 11, 10), CommunicationChannel.PHONE, True, LeadStatus.SCHEDULING)
    assert lead.status == LeadStatus.SCHEDULING

def test_log_contact_lost():
    lead = Lead(name="Ana")
    lead.log_contact_attempt(date(2026, 11, 10), CommunicationChannel.PHONE, True, LeadStatus.LOST, "no time")
    assert lead.status == LeadStatus.LOST

def test_log_contact_won():
    lead = Lead(name="Ana")
    lead.log_contact_attempt(date(2026, 11, 10), CommunicationChannel.PHONE, True, LeadStatus.CLOSED)
    assert lead.status == LeadStatus.CLOSED

def test_reopen_on_lost_lead():
    lead = Lead(name = "Ana", status=LeadStatus.LOST)
    lead.reopen()
    assert lead.status == LeadStatus.REACTIVATED

@pytest.mark.parametrize("status", [s for s in LeadStatus if s != LeadStatus.LOST])
def test_reopen_fails_unless_lost(status):
    with pytest.raises(InvalidTransition):
        Lead(name="Ana", status=status).reopen()

@pytest.mark.parametrize("status", [s for s in LeadStatus if s != LeadStatus.LOST])
def test_mark_reactivation_sent_fails_unless_lost(status):
    with pytest.raises(InvalidTransition):
        make_lead(status=status).mark_reactivation_sent()