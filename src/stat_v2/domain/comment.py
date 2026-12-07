from dataclasses import dataclass
from datetime import date

@dataclass
class Comment:
    text: str
    when: date