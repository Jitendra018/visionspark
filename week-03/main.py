"""Run the sample laboratory lending flow."""

from lending_service import LendingService
from models import Equipment, Student


def main() -> None:
    service = LendingService()
    service.register_student(Student("S1", "Asha"))
    service.register_equipment(Equipment("E1", "Digital multimeter", units=2))

    loan = service.issue("S1", "E1")
    equipment = service.get_equipment("E1")
    print(f"{loan.student.name} borrowed {loan.equipment.name}")
    print(f"Available units: {equipment.available_units}")

    service.return_loan(loan.loan_id)
    print(f"Available units after return: {equipment.available_units}")


if __name__ == "__main__":
    main()
