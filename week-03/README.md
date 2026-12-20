# Week 3: Object-Oriented Programming

A small in-memory college laboratory lending system. `Equipment` owns its stock
invariant, `Loan` records the borrower and item, and `LendingService` composes
the entities and coordinates issue and return operations. Domain classes do not
prompt for input or print output.

## Requirements and setup

Python 3.11 or newer is required. There are no third-party dependencies.

```bash
python -m venv .venv
```

Activate the environment if desired, then run the commands below from this
directory. On Windows PowerShell, `.venv\Scripts\python.exe` can be used
directly if script activation is restricted.

## Run the example

```bash
python main.py
```

Expected output:

```text
Asha borrowed Digital multimeter
Available units: 1
Available units after return: 2
```

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests cover successful issue and return, unavailable equipment, unknown
identifiers, duplicate IDs, and duplicate returns. Failures check the visible
stock state to ensure rejected operations do not mutate it.

Recorded passing test and sample run output is in [`verification.txt`](verification.txt).

## Class relationship diagram

```mermaid
classDiagram
    class Student {
        +student_id: str
        +name: str
    }
    class Equipment {
        -equipment_id: str
        -name: str
        -available_units: int
        +available_units: int
    }
    class Loan {
        +loan_id: str
        +borrowed_on: date
        +returned_on: date
        +is_active: bool
    }
    class LendingService {
        -students: dict
        -equipment: dict
        -loans: dict
        +register_student(student)
        +register_equipment(equipment)
        +issue(student_id, equipment_id)
        +return_loan(loan_id)
    }
    LendingService o-- Student : registers
    LendingService o-- Equipment : tracks
    LendingService o-- Loan : manages
    Loan --> Student : borrower
    Loan --> Equipment : item
```

## Observations and limitations

- A `Student` and an `Equipment` instance retain independent identity and state.
- The service checks student and equipment IDs and stock before issuing a loan.
- Returning an unknown loan or returning the same loan twice raises an error.
- Data is in memory and disappears when the process exits. This example does
  not handle persistence, concurrent requests, due dates, or overdue reporting.
