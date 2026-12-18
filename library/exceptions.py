"""Custom exceptions for the library management system."""


class LibraryError(Exception):
    """Base exception for all library management domain errors."""


class InvalidInputError(LibraryError, ValueError):
    """Raised when an input argument violates domain validation rules."""


class BookNotFoundError(LibraryError):
    """Raised when a requested book cannot be found in the catalog."""


class DuplicateBookError(LibraryError):
    """Raised when attempting to add a book whose ISBN already exists."""


class MemberNotFoundError(LibraryError):
    """Raised when a requested member cannot be found in the registry."""


class DuplicateMemberError(LibraryError):
    """Raised when attempting to register a member whose ID already exists."""


class BookUnavailableError(LibraryError):
    """Raised when no copies of a requested book are currently available."""


class BorrowLimitExceededError(LibraryError):
    """Raised when a member attempts to exceed their active loan limit."""


class LoanNotFoundError(LibraryError):
    """Raised when no matching active loan exists for a return operation."""
