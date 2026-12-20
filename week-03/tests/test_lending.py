import unittest

from lending_service import LendingService
from models import Equipment, Student


class LendingServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.service = LendingService()
        self.student = Student("S1", "Asha")
        self.equipment = Equipment("E1", "Digital multimeter", units=2)
        self.service.register_student(self.student)
        self.service.register_equipment(self.equipment)

    def test_issue_and_return_restore_available_units(self) -> None:
        loan = self.service.issue("S1", "E1")
        self.assertEqual(self.equipment.available_units, 1)
        self.assertIs(loan.student, self.student)
        self.assertTrue(loan.is_active)
        self.service.return_loan(loan.loan_id)
        self.assertEqual(self.equipment.available_units, 2)
        self.assertFalse(loan.is_active)

    def test_issue_without_available_units_changes_nothing(self) -> None:
        equipment = Equipment("E0", "Unavailable item", units=0)
        self.service.register_equipment(equipment)
        with self.assertRaises(ValueError):
            self.service.issue("S1", "E0")
        self.assertEqual(equipment.available_units, 0)

    def test_unknown_student_does_not_change_stock(self) -> None:
        with self.assertRaises(KeyError):
            self.service.issue("UNKNOWN", "E1")
        self.assertEqual(self.equipment.available_units, 2)

    def test_unknown_equipment_is_rejected(self) -> None:
        with self.assertRaises(KeyError):
            self.service.issue("S1", "UNKNOWN")

    def test_duplicate_return_does_not_change_stock(self) -> None:
        loan = self.service.issue("S1", "E1")
        self.service.return_loan(loan.loan_id)
        before = self.equipment.available_units
        with self.assertRaises(ValueError):
            self.service.return_loan(loan.loan_id)
        self.assertEqual(self.equipment.available_units, before)

    def test_duplicate_ids_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.service.register_student(Student("S1", "Another student"))
        with self.assertRaises(ValueError):
            self.service.register_equipment(Equipment("E1", "Another item", 1))


if __name__ == "__main__":
    unittest.main()
