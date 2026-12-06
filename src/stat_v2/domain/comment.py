from dataclasses import dataclass
from datetime import date

@dataclass
class Comment: # should move this into another file (avoid repetition?)
    text: str
    when: date