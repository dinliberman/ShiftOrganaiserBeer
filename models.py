from enum import Enum
from dataclasses import dataclass
from typing import List, Dict

class Role(Enum):
    WAITER = "מלצר"
    BARTENDER = "ברמן"
    MANAGER = "אחמש"
    HOSTESS = "מארחת"

@dataclass
class Employee:
    name: str
    allowed_roles: List[Role]

@dataclass
class Shift:
    id: str
    name: str
    day: str           # לדוגמה: 'Sunday', 'Friday'
    shift_type: str    # לדוגמה: 'Full', 'Morning', 'Evening'
    required_roles: Dict[Role, int] # מילון שמגדיר תקנים, למשל: {Role.WAITER: 3, Role.BARTENDER: 2}