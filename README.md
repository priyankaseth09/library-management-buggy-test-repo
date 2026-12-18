# Library Management System

A modular Python library management system supporting catalog management, member registration, book borrowing and returns, availability tracking, search, and overdue fine calculation.

## Features

- **Catalog Management**: Add books, add copies, remove books or partial copies, check availability, and search by query, title, author, or category.
- **Member Management**: Register library members, configure per-member borrow limits, and activate or deactivate accounts.
- **Circulation**: Borrow books with configurable loan durations, prevent duplicate active loans of the same title, enforce borrow limits, and process returns.
- **Overdue Fines**: Compute billable overdue days and fines with configurable daily rates, grace periods, and per-loan fine caps.

## Project Structure

```text
library-management-test-repo/
├── library/
│   ├── __init__.py
│   ├── catalog.py       # BookCatalog class for inventory and search
│   ├── circulation.py   # LibrarySystem coordinating loans and returns
│   ├── exceptions.py    # Domain-specific exception hierarchy
│   ├── fines.py         # Overdue day and fine calculation helpers
│   ├── members.py       # MemberRegistry for member accounts
│   └── models.py        # Book, Member, and Loan dataclasses
├── tests/
│   ├── conftest.py
│   ├── test_catalog.py
│   ├── test_circulation.py
│   ├── test_fines.py
│   └── test_members.py
├── README.md
├── requirements.txt
└── .gitignore
```

## Setup

Install dependencies in a virtual environment:

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## Running Tests

Run the test suite with `pytest`:

```bash
pytest -v
```
