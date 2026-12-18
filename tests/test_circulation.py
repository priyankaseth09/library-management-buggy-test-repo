"""Tests for borrowing, returning, loan limits, and overdue loan queries."""

from datetime import date

import pytest

from library import (
    BookUnavailableError,
    BorrowLimitExceededError,
    InvalidInputError,
    LibrarySystem,
    LoanNotFoundError,
)


def test_borrow_and_return_book_updates_copies_and_loan(
    populated_library: LibrarySystem,
):
    borrow_dt = date(2026, 3, 1)
    loan = populated_library.borrow_book(
        "M001", "978-0-13-235088-4", borrow_date=borrow_dt
    )
    assert loan.borrow_date == borrow_dt
    assert loan.due_date == date(2026, 3, 15)
    assert loan.is_active is True
    assert populated_library.get_available_copies("978-0-13-235088-4") == 2

    returned = populated_library.return_book(
        "M001", "978-0-13-235088-4", return_date=date(2026, 3, 10)
    )
    assert returned.is_active is False
    assert returned.fine_assessed == 0.0
    assert populated_library.get_available_copies("978-0-13-235088-4") == 3


def test_borrow_book_enforces_max_borrow_limit(library: LibrarySystem):
    library.register_member("M1", "User One", "u1@example.com", max_borrow_limit=2)
    library.add_book("ISBN-1", "Title 1", "Author 1", copies=1)
    library.add_book("ISBN-2", "Title 2", "Author 2", copies=1)
    library.add_book("ISBN-3", "Title 3", "Author 3", copies=1)

    library.borrow_book("M1", "ISBN-1", borrow_date=date(2026, 3, 1))
    library.borrow_book("M1", "ISBN-2", borrow_date=date(2026, 3, 1))

    with pytest.raises(BorrowLimitExceededError):
        library.borrow_book("M1", "ISBN-3", borrow_date=date(2026, 3, 1))


def test_borrow_same_book_twice_simultaneously_raises(
    populated_library: LibrarySystem,
):
    populated_library.borrow_book("M001", "978-0-13-235088-4")
    with pytest.raises(InvalidInputError):
        populated_library.borrow_book("M001", "978-0-13-235088-4")


def test_borrow_unavailable_book_raises(populated_library: LibrarySystem):
    populated_library.borrow_book("M001", "978-0-201-61622-4")
    with pytest.raises(BookUnavailableError):
        populated_library.borrow_book("M002", "978-0-201-61622-4")


def test_inactive_member_cannot_borrow(populated_library: LibrarySystem):
    populated_library.deactivate_member("M001")
    with pytest.raises(InvalidInputError):
        populated_library.borrow_book("M001", "978-0-13-235088-4")


def test_return_without_active_loan_raises(populated_library: LibrarySystem):
    with pytest.raises(LoanNotFoundError):
        populated_library.return_book("M001", "978-0-13-235088-4")


def test_reborrow_and_return_same_book_later(populated_library: LibrarySystem):
    isbn = "978-0-13-235088-4"
    first_loan = populated_library.borrow_book(
        "M001", isbn, borrow_date=date(2026, 1, 1)
    )
    populated_library.return_book("M001", isbn, return_date=date(2026, 1, 5))
    assert not first_loan.is_active

    second_loan = populated_library.borrow_book(
        "M001", isbn, borrow_date=date(2026, 2, 1)
    )
    returned_second = populated_library.return_book(
        "M001", isbn, return_date=date(2026, 2, 10)
    )
    assert returned_second.loan_id == second_loan.loan_id
    assert not second_loan.is_active
    assert populated_library.get_member_loans("M001", active_only=True) == []


def test_get_overdue_loans_excludes_due_date_itself(
    populated_library: LibrarySystem,
):
    loan = populated_library.borrow_book(
        "M001", "978-0-13-235088-4", borrow_date=date(2026, 3, 1)
    )
    assert loan.due_date == date(2026, 3, 15)
    assert populated_library.get_overdue_loans(as_of_date=date(2026, 3, 15)) == []
    overdue = populated_library.get_overdue_loans(as_of_date=date(2026, 3, 16))
    assert [item.loan_id for item in overdue] == [loan.loan_id]
