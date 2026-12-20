"""Domain entities for the college laboratory lending system."""

from dataclasses import dataclass
from datetime import date


def _require_text(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string")


@dataclass(frozen=True)
class Student:
    student_id: str
    name: str

    def __post_init__(self) -> None:
        _require_text(self.student_id, "student_id")
        _require_text(self.name, "name")


class Equipment:
    """Equipment identity and available stock, changed only through operations."""

    def __init__(self, equipment_id: str, name: str, units: int) -> None:
        _require_text(equipment_id, "equipment_id")
        _require_text(name, "name")
        if type(units) is not int or units < 0:
            raise ValueError("units must be a non-negative integer")
        self._equipment_id = equipment_id
        self._name = name
        self._available_units = units

    @property
    def equipment_id(self) -> str:
        return self._equipment_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def available_units(self) -> int:
        return self._available_units

    def _issue_one(self) -> None:
        if self._available_units < 1:
            raise ValueError(f"no available units of {self._equipment_id}")
        self._available_units -= 1

    def _return_one(self) -> None:
        self._available_units += 1


@dataclass
class Loan:
    loan_id: str
    student: Student
    equipment: Equipment
    borrowed_on: date
    returned_on: date | None = None

    def __post_init__(self) -> None:
        _require_text(self.loan_id, "loan_id")
        if not isinstance(self.student, Student):
            raise TypeError("student must be a Student")
        if not isinstance(self.equipment, Equipment):
            raise TypeError("equipment must be Equipment")
        if not isinstance(self.borrowed_on, date):
            raise TypeError("borrowed_on must be a date")
        if self.returned_on is not None and not isinstance(self.returned_on, date):
            raise TypeError("returned_on must be a date or None")

    @property
    def is_active(self) -> bool:
        return self.returned_on is None
