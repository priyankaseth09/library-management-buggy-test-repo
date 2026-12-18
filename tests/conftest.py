"""Shared pytest fixtures for the library management test suite."""

import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from library import LibrarySystem  # noqa: E402


@pytest.fixture
def library() -> LibrarySystem:
    """Return an empty LibrarySystem with default settings."""
    return LibrarySystem(
        loan_period_days=14,
        daily_fine_rate=0.50,
        grace_period_days=0,
        max_fine=25.00,
    )


@pytest.fixture
def populated_library(library: LibrarySystem) -> LibrarySystem:
    """Return a LibrarySystem pre-populated with sample books and members."""
    library.add_book(
        isbn="978-0-13-235088-4",
        title="Clean Code",
        author="Robert C. Martin",
        category="Software Engineering",
        copies=3,
    )
    library.add_book(
        isbn="978-0-201-61622-4",
        title="The Pragmatic Programmer",
        author="Andrew Hunt",
        category="Software Engineering",
        copies=1,
    )
    library.add_book(
        isbn="978-0-14-028333-4",
        title="1984",
        author="George Orwell",
        category="Fiction",
        copies=2,
    )

    library.register_member(
        member_id="M001",
        name="Alice Johnson",
        email="alice@example.com",
        max_borrow_limit=3,
    )
    library.register_member(
        member_id="M002",
        name="Bob Smith",
        email="bob@example.com",
        max_borrow_limit=2,
    )
    return library
