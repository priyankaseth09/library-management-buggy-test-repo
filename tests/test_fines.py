"""Tests for overdue day calculation and fine computation."""

from datetime import date

import pytest

from library import (
    InvalidInputError,
    LibrarySystem,
    calculate_fine,
    calculate_overdue_days,
)


def test_calculate_overdue_days_on_or_before_due_date():
    due = date(2026, 3, 15)
    assert calculate_overdue_days(due, date(2026, 3, 10)) == 0
    assert calculate_overdue_days(due, date(2026, 3, 15)) == 0


def test_calculate_overdue_days_with_grace_period():
    due = date(2026, 3, 15)
    assert calculate_overdue_days(due, date(2026, 3, 17), grace_period_days=2) == 0
    assert calculate_overdue_days(due, date(2026, 3, 20), grace_period_days=2) == 3


def test_calculate_fine_basic_and_capped():
    due = date(2026, 3, 1)
    assert calculate_fine(due, date(2026, 3, 6), daily_rate=0.50) == 2.50
    assert (
        calculate_fine(due, date(2026, 6, 1), daily_rate=0.50, max_fine=25.00)
        == 25.00
    )


def test_calculate_fine_invalid_inputs():
    due = date(2026, 3, 1)
    with pytest.raises(InvalidInputError):
        calculate_fine(due, date(2026, 3, 5), daily_rate=-1.0)
    with pytest.raises(InvalidInputError):
        calculate_overdue_days(due, date(2026, 3, 5), grace_period_days=-1)


def test_member_fines_include_returned_and_active_overdue_loans(
    populated_library: LibrarySystem,
):
    populated_library.borrow_book(
        "M001", "978-0-13-235088-4", borrow_date=date(2026, 3, 1)
    )
    populated_library.return_book(
        "M001", "978-0-13-235088-4", return_date=date(2026, 3, 19)
    )  # 4 days overdue -> 2.00

    populated_library.borrow_book(
        "M001", "978-0-14-028333-4", borrow_date=date(2026, 3, 1)
    )  # active, due 2026-03-15

    total = populated_library.calculate_member_fines(
        "M001", as_of_date=date(2026, 3, 21)
    )
    assert total == 5.00
