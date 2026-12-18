"""Core data models for books, library members, and loans."""

from dataclasses import dataclass
from datetime import date
from typing import Optional

from library.exceptions import InvalidInputError


@dataclass
class Book:
    """Represents a book title and its copy counts in the library catalog.

    Attributes:
        isbn: Unique ISBN identifier for the book (non-empty string).
        title: Book title (non-empty string).
        author: Book author (non-empty string).
        category: Subject category of the book (defaults to ``"General"``).
        total_copies: Total number of copies owned by the library (must be >= 1).
        available_copies: Number of copies currently available for borrowing
            (must satisfy ``0 <= available_copies <= total_copies``).
    """

    isbn: str
    title: str
    author: str
    category: str = "General"
    total_copies: int = 1
    available_copies: Optional[int] = None

    def __post_init__(self) -> None:
        self.isbn = self.isbn.strip()
        self.title = self.title.strip()
        self.author = self.author.strip()
        self.category = self.category.strip() or "General"

        if not self.isbn:
            raise InvalidInputError("Book ISBN must not be empty.")
        if not self.title:
            raise InvalidInputError("Book title must not be empty.")
        if not self.author:
            raise InvalidInputError("Book author must not be empty.")
        if self.total_copies < 1:
            raise InvalidInputError("total_copies must be at least 1.")

        if self.available_copies is None:
            self.available_copies = self.total_copies

        if self.available_copies < 0 or self.available_copies > self.total_copies:
            raise InvalidInputError(
                "available_copies must be between 0 and total_copies."
            )


@dataclass
class Member:
    """Represents a registered library member.

    Attributes:
        member_id: Unique identifier for the member (non-empty string).
        name: Full name of the member (non-empty string).
        email: Contact email address (must contain ``@`` and a domain dot).
        max_borrow_limit: Maximum simultaneous active loans allowed (>= 1).
        active: Whether the member account is currently active.
    """

    member_id: str
    name: str
    email: str
    max_borrow_limit: int = 5
    active: bool = True

    def __post_init__(self) -> None:
        self.member_id = self.member_id.strip()
        self.name = self.name.strip()
        self.email = self.email.strip()

        if not self.member_id:
            raise InvalidInputError("member_id must not be empty.")
        if not self.name:
            raise InvalidInputError("Member name must not be empty.")
        if "@" not in self.email or "." not in self.email.split("@", 1)[1]:
            raise InvalidInputError("Member email must be a valid email address.")
        if self.max_borrow_limit < 1:
            raise InvalidInputError("max_borrow_limit must be at least 1.")


@dataclass
class Loan:
    """Represents a single borrow transaction for a book copy.

    Attributes:
        loan_id: Unique identifier for the loan record.
        isbn: ISBN of the borrowed book.
        member_id: ID of the borrowing member.
        borrow_date: Date the book was checked out.
        due_date: Date the book is due back.
        return_date: Date the book was returned, or ``None`` if still active.
        fine_assessed: Overdue fine assessed when the book is returned.
    """

    loan_id: str
    isbn: str
    member_id: str
    borrow_date: date
    due_date: date
    return_date: Optional[date] = None
    fine_assessed: float = 0.0

    @property
    def is_active(self) -> bool:
        """Return ``True`` if the book has not yet been returned."""
        return self.return_date is None

    def is_overdue(self, as_of_date: Optional[date] = None) -> bool:
        """Return ``True`` if the loan is past its due date.

        For returned loans, compares ``return_date`` against ``due_date``.
        For active loans, compares ``as_of_date`` (defaulting to
        ``date.today()``) against ``due_date``. A loan is overdue only when
        the comparison date is strictly greater than ``due_date``.
        """
        check_date = (
            self.return_date
            if self.return_date is not None
            else (as_of_date or date.today())
        )
        return check_date >= self.due_date
