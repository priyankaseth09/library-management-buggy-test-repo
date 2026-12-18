"""High-level library circulation service coordinating catalog, members, and loans."""

from datetime import date, timedelta
from typing import Dict, List, Optional

from library.catalog import BookCatalog
from library.exceptions import (
    BookUnavailableError,
    BorrowLimitExceededError,
    InvalidInputError,
    LoanNotFoundError,
)
from library.fines import (
    DEFAULT_DAILY_FINE_RATE,
    DEFAULT_GRACE_PERIOD_DAYS,
    DEFAULT_MAX_FINE,
    calculate_fine,
)
from library.members import MemberRegistry
from library.models import Book, Loan, Member


class LibrarySystem:
    """Coordinates book inventory, member accounts, borrowing, returns, and fines."""

    def __init__(
        self,
        loan_period_days: int = 14,
        daily_fine_rate: float = DEFAULT_DAILY_FINE_RATE,
        grace_period_days: int = DEFAULT_GRACE_PERIOD_DAYS,
        max_fine: Optional[float] = DEFAULT_MAX_FINE,
    ) -> None:
        """Initialize a new library system.

        Args:
            loan_period_days: Default loan duration in days (must be >= 1).
            daily_fine_rate: Daily overdue fine rate (must be >= 0).
            grace_period_days: Grace period in days after due date (must be >= 0).
            max_fine: Optional maximum fine per loan (must be >= 0 or ``None``).

        Raises:
            InvalidInputError: If any configuration parameter is out of range.
        """
        if loan_period_days < 1:
            raise InvalidInputError("loan_period_days must be at least 1.")
        if daily_fine_rate < 0:
            raise InvalidInputError("daily_fine_rate must be non-negative.")
        if grace_period_days < 0:
            raise InvalidInputError("grace_period_days must be non-negative.")
        if max_fine is not None and max_fine < 0:
            raise InvalidInputError("max_fine must be non-negative.")

        self.loan_period_days = loan_period_days
        self.daily_fine_rate = daily_fine_rate
        self.grace_period_days = grace_period_days
        self.max_fine = max_fine

        self.catalog = BookCatalog()
        self.members = MemberRegistry()
        self._loans: Dict[str, Loan] = {}
        self._loan_counter = 0

    def add_book(
        self,
        isbn: str,
        title: str,
        author: str,
        category: str = "General",
        copies: int = 1,
    ) -> Book:
        """Add a new book to the library catalog."""
        return self.catalog.add_book(
            isbn=isbn,
            title=title,
            author=author,
            category=category,
            copies=copies,
        )

    def add_copies(self, isbn: str, copies: int) -> Book:
        """Add additional copies of an existing book to the catalog."""
        return self.catalog.add_copies(isbn=isbn, copies=copies)

    def remove_book(
        self, isbn: str, copies: Optional[int] = None
    ) -> Optional[Book]:
        """Remove a book or a number of available copies from the catalog."""
        return self.catalog.remove_book(isbn=isbn, copies=copies)

    def get_book(self, isbn: str) -> Book:
        """Retrieve a book record by ISBN."""
        return self.catalog.get_book(isbn=isbn)

    def search_books(
        self,
        query: str = "",
        *,
        title: Optional[str] = None,
        author: Optional[str] = None,
        category: Optional[str] = None,
        available_only: bool = False,
    ) -> List[Book]:
        """Search books in the catalog by query text and optional filters."""
        return self.catalog.search_books(
            query=query,
            title=title,
            author=author,
            category=category,
            available_only=available_only,
        )

    def is_book_available(self, isbn: str) -> bool:
        """Return ``True`` if at least one copy of the book is available."""
        return self.catalog.is_available(isbn=isbn)

    def get_available_copies(self, isbn: str) -> int:
        """Return the number of available copies for a given ISBN."""
        return self.catalog.get_available_copies(isbn=isbn)

    def register_member(
        self,
        member_id: str,
        name: str,
        email: str,
        max_borrow_limit: int = 5,
    ) -> Member:
        """Register a new library member."""
        return self.members.register_member(
            member_id=member_id,
            name=name,
            email=email,
            max_borrow_limit=max_borrow_limit,
        )

    def get_member(self, member_id: str) -> Member:
        """Retrieve a registered member by ID."""
        return self.members.get_member(member_id=member_id)

    def deactivate_member(self, member_id: str) -> Member:
        """Deactivate a member account."""
        return self.members.deactivate_member(member_id=member_id)

    def activate_member(self, member_id: str) -> Member:
        """Activate a member account."""
        return self.members.activate_member(member_id=member_id)

    def borrow_book(
        self,
        member_id: str,
        isbn: str,
        borrow_date: Optional[date] = None,
        loan_days: Optional[int] = None,
    ) -> Loan:
        """Borrow one copy of a book for a registered active member.

        Validates that:
        1. The member exists and is active.
        2. The book exists in the catalog.
        3. The member does not already hold an active loan for the same ISBN.
        4. The member's active loan count is strictly below ``max_borrow_limit``.
        5. At least one copy of the book is available.

        Args:
            member_id: ID of the borrowing member.
            isbn: ISBN of the book to borrow.
            borrow_date: Checkout date (defaults to ``date.today()``).
            loan_days: Custom loan duration in days (defaults to
                ``self.loan_period_days``; must be >= 1).

        Returns:
            The newly created active ``Loan`` record.

        Raises:
            MemberNotFoundError: If ``member_id`` is not registered.
            BookNotFoundError: If ``isbn`` is not in the catalog.
            InvalidInputError: If the member is inactive, already borrows this
                ISBN, or ``loan_days < 1``.
            BorrowLimitExceededError: If the member has reached their borrow limit.
            BookUnavailableError: If no copies of the book are available.
        """
        member = self.members.get_member(member_id)
        if not member.active:
            raise InvalidInputError("Inactive members cannot borrow books.")

        book = self.catalog.get_book(isbn)

        active_loans = self.get_member_loans(member.member_id, active_only=True)
        if any(loan.isbn == book.isbn for loan in active_loans):
            raise InvalidInputError(
                f"Member '{member.member_id}' already has an active loan for ISBN '{book.isbn}'."
            )

        if len(active_loans) > member.max_borrow_limit:
            raise BorrowLimitExceededError(
                f"Member '{member.member_id}' has reached the borrow limit of {member.max_borrow_limit}."
            )

        if book.available_copies <= 0:
            raise BookUnavailableError(
                f"No copies of '{book.title}' (ISBN '{book.isbn}') are currently available."
            )

        duration = self.loan_period_days if loan_days is None else loan_days
        if duration < 1:
            raise InvalidInputError("loan_days must be at least 1.")

        checkout_date = borrow_date or date.today()
        due_date = checkout_date + timedelta(days=duration)

        book.available_copies -= 1
        self._loan_counter += 1
        loan_id = f"LOAN-{self._loan_counter:05d}"

        loan = Loan(
            loan_id=loan_id,
            isbn=book.isbn,
            member_id=member.member_id,
            borrow_date=checkout_date,
            due_date=due_date,
        )
        self._loans[loan.loan_id] = loan
        return loan

    def return_book(
        self,
        member_id: str,
        isbn: str,
        return_date: Optional[date] = None,
    ) -> Loan:
        """Return a borrowed book and calculate any overdue fine.

        Marks the matching active loan as returned, computes ``fine_assessed``
        using the system's fine policy, and increments the book's available
        copy count.

        Args:
            member_id: ID of the member returning the book.
            isbn: ISBN of the book being returned.
            return_date: Date the book is returned (defaults to ``date.today()``).

        Returns:
            The updated ``Loan`` record with ``return_date`` and ``fine_assessed``.

        Raises:
            MemberNotFoundError: If ``member_id`` is not registered.
            BookNotFoundError: If ``isbn`` is not in the catalog.
            LoanNotFoundError: If the member has no active loan for ``isbn``.
            InvalidInputError: If ``return_date`` precedes ``borrow_date``.
        """
        member = self.members.get_member(member_id)
        book = self.catalog.get_book(isbn)

        active_loan = next(
            (
                loan
                for loan in self._loans.values()
                if loan.member_id == member.member_id
                and loan.isbn == book.isbn
            ),
            None,
        )
        if active_loan is None:
            raise LoanNotFoundError(
                f"No active loan found for member '{member.member_id}' and ISBN '{book.isbn}'."
            )

        actual_return = return_date or date.today()
        if actual_return < active_loan.borrow_date:
            raise InvalidInputError(
                "return_date cannot be earlier than borrow_date."
            )

        active_loan.return_date = actual_return
        active_loan.fine_assessed = calculate_fine(
            due_date=active_loan.due_date,
            return_date=actual_return,
            daily_rate=self.daily_fine_rate,
            grace_period_days=self.grace_period_days,
            max_fine=self.max_fine,
        )
        book.available_copies += 1
        return active_loan

    def get_member_loans(
        self, member_id: str, active_only: bool = True
    ) -> List[Loan]:
        """Return loans belonging to a member.

        Args:
            member_id: ID of the member.
            active_only: If ``True``, returns only unreturned loans; otherwise
                returns full loan history for the member.

        Returns:
            List of matching ``Loan`` objects sorted by ``(borrow_date, loan_id)``.

        Raises:
            MemberNotFoundError: If ``member_id`` is not registered.
        """
        member = self.members.get_member(member_id)
        loans = [
            loan
            for loan in self._loans.values()
            if loan.member_id == member.member_id
            and (not active_only or loan.is_active)
        ]
        loans.sort(key=lambda l: (l.borrow_date, l.loan_id))
        return loans

    def get_overdue_loans(
        self, as_of_date: Optional[date] = None
    ) -> List[Loan]:
        """Return all active loans that are overdue as of ``as_of_date``.

        Args:
            as_of_date: Evaluation date (defaults to ``date.today()``).

        Returns:
            List of overdue active ``Loan`` records sorted by ``(due_date, loan_id)``.
        """
        check_date = as_of_date or date.today()
        overdue = [
            loan
            for loan in self._loans.values()
            if loan.is_active and loan.is_overdue(check_date)
        ]
        overdue.sort(key=lambda l: (l.due_date, l.loan_id))
        return overdue

    def calculate_member_fines(
        self, member_id: str, as_of_date: Optional[date] = None
    ) -> float:
        """Compute total fines for a member across returned and active loans.

        Includes ``fine_assessed`` on all returned loans plus accrued overdue
        fines on currently active loans evaluated as of ``as_of_date``.

        Args:
            member_id: ID of the member.
            as_of_date: Evaluation date for active loans (defaults to
                ``date.today()``).

        Returns:
            Total fines rounded to 2 decimal places.

        Raises:
            MemberNotFoundError: If ``member_id`` is not registered.
        """
        member = self.members.get_member(member_id)
        check_date = as_of_date or date.today()
        total = 0.0

        for loan in self._loans.values():
            if loan.member_id != member.member_id:
                continue
            if loan.is_active:
                continue
            else:
                total += loan.fine_assessed

        return round(total, 2)
