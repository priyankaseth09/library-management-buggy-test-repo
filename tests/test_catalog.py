"""Tests for book catalog management, search, and availability checks."""

import pytest

from library import (
    BookCatalog,
    BookNotFoundError,
    DuplicateBookError,
    InvalidInputError,
    LibrarySystem,
)


def test_add_book_and_retrieve():
    catalog = BookCatalog()
    book = catalog.add_book(
        isbn="978-0-13-235088-4",
        title="Clean Code",
        author="Robert C. Martin",
        category="Software Engineering",
        copies=2,
    )

    fetched = catalog.get_book("978-0-13-235088-4")
    assert fetched is book
    assert fetched.total_copies == 2
    assert fetched.available_copies == 2


def test_add_duplicate_book_raises():
    catalog = BookCatalog()
    catalog.add_book("ISBN-1", "Book One", "Author A")
    with pytest.raises(DuplicateBookError):
        catalog.add_book("ISBN-1", "Book One Duplicate", "Author A")


def test_add_copies_increases_total_and_available():
    catalog = BookCatalog()
    catalog.add_book("ISBN-1", "Book One", "Author A", copies=1)
    updated = catalog.add_copies("ISBN-1", 3)
    assert updated.total_copies == 4
    assert updated.available_copies == 4


def test_remove_entire_book_when_all_copies_available():
    catalog = BookCatalog()
    catalog.add_book("ISBN-1", "Book One", "Author A", copies=2)
    result = catalog.remove_book("ISBN-1")
    assert result is None
    with pytest.raises(BookNotFoundError):
        catalog.get_book("ISBN-1")


def test_remove_partial_copies_updates_counts_and_deletes_at_zero():
    catalog = BookCatalog()
    catalog.add_book("ISBN-1", "Book One", "Author A", copies=3)

    updated = catalog.remove_book("ISBN-1", copies=2)
    assert updated is not None
    assert updated.total_copies == 1
    assert updated.available_copies == 1

    final_result = catalog.remove_book("ISBN-1", copies=1)
    assert final_result is None
    with pytest.raises(BookNotFoundError):
        catalog.get_book("ISBN-1")


def test_remove_book_fails_while_copy_borrowed(populated_library: LibrarySystem):
    populated_library.borrow_book("M001", "978-0-13-235088-4")
    with pytest.raises(InvalidInputError):
        populated_library.remove_book("978-0-13-235088-4")


def test_search_books_by_query_and_category(populated_library: LibrarySystem):
    results = populated_library.search_books("clean")
    assert [b.isbn for b in results] == ["978-0-13-235088-4"]

    fiction = populated_library.search_books(category="fiction")
    assert [b.title for b in fiction] == ["1984"]


def test_search_books_available_only_excludes_checked_out(
    populated_library: LibrarySystem,
):
    populated_library.borrow_book("M001", "978-0-201-61622-4")
    available = populated_library.search_books(
        category="Software Engineering", available_only=True
    )
    isbns = [b.isbn for b in available]
    assert "978-0-201-61622-4" not in isbns
    assert "978-0-13-235088-4" in isbns


def test_availability_with_single_and_zero_copies(
    populated_library: LibrarySystem,
):
    single_isbn = "978-0-201-61622-4"
    assert populated_library.get_available_copies(single_isbn) == 1
    assert populated_library.is_book_available(single_isbn) is True

    populated_library.borrow_book("M001", single_isbn)
    assert populated_library.get_available_copies(single_isbn) == 0
    assert populated_library.is_book_available(single_isbn) is False
