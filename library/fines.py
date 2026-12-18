"""Overdue day counting and fine calculation utilities."""

from datetime import date
from typing import Optional

from library.exceptions import InvalidInputError

DEFAULT_DAILY_FINE_RATE = 0.50
DEFAULT_GRACE_PERIOD_DAYS = 0
DEFAULT_MAX_FINE = 25.00


def calculate_overdue_days(
    due_date: date,
    return_date: date,
    grace_period_days: int = DEFAULT_GRACE_PERIOD_DAYS,
) -> int:
    """Calculate the number of billable overdue days for a loan.

    Args:
        due_date: The scheduled due date of the loan.
        return_date: The actual or reference date being evaluated.
        grace_period_days: Number of days after ``due_date`` during which no
            overdue days are billed (must be >= 0).

    Returns:
        ``0`` if ``return_date <= due_date`` or if total days late does not
        exceed ``grace_period_days``. Otherwise returns
        ``(return_date - due_date).days - grace_period_days``.

    Raises:
        InvalidInputError: If ``grace_period_days < 0``.
    """
    if grace_period_days < 0:
        raise InvalidInputError("grace_period_days must be non-negative.")

    if return_date <= due_date:
        return 0

    days_late = (return_date - due_date).days
    if days_late <= grace_period_days:
        return 0

    return days_late


def calculate_fine(
    due_date: date,
    return_date: date,
    daily_rate: float = DEFAULT_DAILY_FINE_RATE,
    grace_period_days: int = DEFAULT_GRACE_PERIOD_DAYS,
    max_fine: Optional[float] = DEFAULT_MAX_FINE,
) -> float:
    """Calculate the overdue fine in currency units, rounded to 2 decimal places.

    Args:
        due_date: Scheduled due date for the loan.
        return_date: Actual return date or evaluation date.
        daily_rate: Fine charged per billable overdue day (must be >= 0).
        grace_period_days: Days after ``due_date`` before fines accrue (>= 0).
        max_fine: Optional maximum cap on the fine for a single loan (>= 0),
            or ``None`` for no cap.

    Returns:
        Calculated fine rounded to 2 decimal places, capped at ``max_fine``
        when ``max_fine`` is provided. Returns ``0.0`` when not overdue.

    Raises:
        InvalidInputError: If ``daily_rate < 0``, ``grace_period_days < 0``,
            or ``max_fine < 0``.
    """
    if daily_rate < 0:
        raise InvalidInputError("daily_rate must be non-negative.")
    if max_fine is not None and max_fine < 0:
        raise InvalidInputError("max_fine must be non-negative.")

    overdue_days = calculate_overdue_days(
        due_date=due_date,
        return_date=return_date,
        grace_period_days=grace_period_days,
    )
    if overdue_days == 0:
        return 0.0

    raw_fine = round(overdue_days * daily_rate, 2)
    return raw_fine
