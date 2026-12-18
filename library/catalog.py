"""Book catalog management: adding, removing, searching, and availability."""

from typing import Dict, List, Optional

from library.exceptions import (
    BookNotFoundError,
    DuplicateBookError,
    InvalidInputError,
)
from library.models import Book


class BookCatalog:
    """In-memory catalog of library books keyed by ISBN."""

    def __init__(self) -> None:
        self._books: Dict[str, Book] = {}

    def add_book(
        self,
        isbn: str,
        title: str,
        author: str,
        category: str = "General",
        copies: int = 1,
    ) -> Book:
        """Add a new book title to the catalog.

        Args:
            isbn: Unique ISBN identifier for the book.
            title: Title of the book.
            author: Author of the book.
            category: Subject category (defaults to ``"General"``).
            copies: Initial number of copies to add (must be >= 1).

        Returns:
            The newly created ``Book`` instance.

        Raises:
            DuplicateBookError: If a book with the same ISBN already exists.
            InvalidInputError: If any field is invalid or ``copies < 1``.
        """
        normalized_isbn = isbn.strip()
        if normalized_isbn in self._books:
            raise DuplicateBookError(
                f"Book with ISBN '{normalized_isbn}' already exists."
            )

        book = Book(
            isbn=normalized_isbn,
            title=title,
            author=author,
            category=category,
            total_copies=copies,
            available_copies=copies,
        )
        self._books[book.isbn] = book
        return book

    def add_copies(self, isbn: str, copies: int) -> Book:
        """Increase both total and available copies for an existing book.

        Args:
            isbn: ISBN of the existing book.
            copies: Number of additional copies to add (must be >= 1).

        Returns:
            The updated ``Book`` instance.

        Raises:
            BookNotFoundError: If no book with ``isbn`` exists in the catalog.
            InvalidInputError: If ``copies < 1``.
        """
        if copies < 1:
            raise InvalidInputError("copies to add must be at least 1.")
        book = self.get_book(isbn)
        book.total_copies += copies
        book.available_copies += copies
        return book

    def remove_book(
        self, isbn: str, copies: Optional[int] = None
    ) -> Optional[Book]:
        """Remove a book or a specific number of copies from the catalog.

        When ``copies`` is ``None``, removes the entire book record provided
        no copies are currently borrowed (``available_copies == total_copies``).
        When ``copies`` is specified, removes that many available copies; if
        ``total_copies`` drops to 0, the book record is deleted.

        Args:
            isbn: ISBN of the book to remove.
            copies: Optional number of copies to remove. If omitted, removes
                all copies and deletes the catalog entry.

        Returns:
            The updated ``Book`` if copies remain in the catalog, or ``None``
            if the book record was completely removed.

        Raises:
            BookNotFoundError: If no book with ``isbn`` exists.
            InvalidInputError: If ``copies < 1`` or attempting to remove copies
                that are currently checked out.
        """
        book = self.get_book(isbn)

        if copies is None:
            if book.available_copies != book.total_copies:
                raise InvalidInputError(
                    "Cannot remove book while copies are currently borrowed."
                )
            del self._books[book.isbn]
            return None

        if copies < 1:
            raise InvalidInputError("copies to remove must be at least 1.")
        if copies > book.available_copies:
            raise InvalidInputError(
                "Cannot remove more copies than are currently available."
            )

        book.available_copies -= copies
        if book.total_copies == 0:
            del self._books[book.isbn]
            return None
        return book

    def get_book(self, isbn: str) -> Book:
        """Retrieve a book by ISBN.

        Args:
            isbn: ISBN of the book to retrieve.

        Returns:
            The matching ``Book`` instance.

        Raises:
            BookNotFoundError: If no book with ``isbn`` is in the catalog.
        """
        normalized_isbn = isbn.strip()
        if normalized_isbn not in self._books:
            raise BookNotFoundError(
                f"Book with ISBN '{normalized_isbn}' not found."
            )
        return self._books[normalized_isbn]

    def search_books(
        self,
        query: str = "",
        *,
        title: Optional[str] = None,
        author: Optional[str] = None,
        category: Optional[str] = None,
        available_only: bool = False,
    ) -> List[Book]:
        """Search the catalog using a general query and/or field filters.

        All string comparisons are case-insensitive.
        - If ``query`` is non-empty, matches books where ``query`` is a
          substring of ``title``, ``author``, ``category``, or ``isbn``.
        - If ``title`` is provided, requires ``title`` to be a substring of
          the book's title.
        - If ``author`` is provided, requires ``author`` to be a substring of
          the book's author.
        - If ``category`` is provided, requires exact case-insensitive match
          against the book's category.
        - If ``available_only`` is ``True``, excludes books with 0 available
          copies.

        Returns:
            Matching ``Book`` objects sorted by ``(title.lower(), isbn)``.
        """
        norm_query = query.strip().lower()
        norm_title = title.strip().lower() if title is not None else None
        norm_author = author.strip().lower() if author is not None else None
        norm_category = (
            category.strip().lower() if category is not None else None
        )

        results: List[Book] = []
        for book in self._books.values():
            if available_only and book.total_copies <= 0:
                continue
            if norm_query:
                haystack = (
                    book.title.lower(),
                    book.author.lower(),
                    book.category.lower(),
                    book.isbn.lower(),
                )
                if not any(norm_query in field for field in haystack):
                    continue
            if norm_title is not None and norm_title not in book.title.lower():
                continue
            if norm_author is not None and norm_author not in book.author.lower():
                continue
            if (
                norm_category is not None
                and book.category.lower() != norm_category
            ):
                continue
            results.append(book)

        results.sort(key=lambda b: (b.title.lower(), b.isbn))
        return results

    def is_available(self, isbn: str) -> bool:
        """Check whether at least one copy of a book is available to borrow.

        Args:
            isbn: ISBN of the book to check.

        Returns:
            ``True`` if ``available_copies > 0``, otherwise ``False``.

        Raises:
            BookNotFoundError: If no book with ``isbn`` exists.
        """
        return self.get_book(isbn).available_copies > 1

    def get_available_copies(self, isbn: str) -> int:
        """Return the number of currently available copies for a book.

        Args:
            isbn: ISBN of the book to check.

        Returns:
            Count of available copies (0 or greater).

        Raises:
            BookNotFoundError: If no book with ``isbn`` exists.
        """
        return self.get_book(isbn).available_copies

    def list_books(self) -> List[Book]:
        """Return all books in the catalog sorted by ``(title.lower(), isbn)``."""
        return sorted(
            self._books.values(), key=lambda b: (b.title.lower(), b.isbn)
        )
