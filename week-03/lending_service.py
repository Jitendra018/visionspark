"""Application service coordinating the lending domain objects."""

from datetime import date

from models import Equipment, Loan, Student


class LendingService:
    def __init__(self) -> None:
        self._students: dict[str, Student] = {}
        self._equipment: dict[str, Equipment] = {}
        self._loans: dict[str, Loan] = {}
        self._next_loan_number = 1

    def register_student(self, student: Student) -> None:
        if not isinstance(student, Student):
            raise TypeError("student must be a Student")
        if student.student_id in self._students:
            raise ValueError(f"duplicate student ID: {student.student_id}")
        self._students[student.student_id] = student

    def register_equipment(self, equipment: Equipment) -> None:
        if not isinstance(equipment, Equipment):
            raise TypeError("equipment must be Equipment")
        if equipment.equipment_id in self._equipment:
            raise ValueError(f"duplicate equipment ID: {equipment.equipment_id}")
        self._equipment[equipment.equipment_id] = equipment

    def get_equipment(self, equipment_id: str) -> Equipment:
        try:
            return self._equipment[equipment_id]
        except KeyError:
            raise KeyError(f"unknown equipment ID: {equipment_id}") from None

    def issue(self, student_id: str, equipment_id: str) -> Loan:
        try:
            student = self._students[student_id]
        except KeyError:
            raise KeyError(f"unknown student ID: {student_id}") from None
        equipment = self.get_equipment(equipment_id)
        if equipment.available_units < 1:
            raise ValueError(f"no available units of {equipment_id}")

        loan_id = f"L{self._next_loan_number}"
        loan = Loan(loan_id, student, equipment, date.today())
        equipment._issue_one()
        self._loans[loan_id] = loan
        self._next_loan_number += 1
        return loan

    def return_loan(self, loan_id: str) -> Loan:
        try:
            loan = self._loans[loan_id]
        except KeyError:
            raise KeyError(f"unknown loan ID: {loan_id}") from None
        if not loan.is_active:
            raise ValueError(f"loan {loan_id} has already been returned")
        loan.equipment._return_one()
        loan.returned_on = date.today()
        return loan
