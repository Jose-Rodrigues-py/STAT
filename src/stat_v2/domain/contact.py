from dataclasses import dataclass, field
from datetime import date
from enum import Enum

class CommunicationChannel(Enum): 
    PHONE = "phone"
    MESSAGE = "message"
    WHATSAPP = "whatsapp"
    EMAIL = "email"

@dataclass
class Contact:
    when: date
    channel: CommunicationChannel
    answered: bool