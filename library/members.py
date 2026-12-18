"""Member registration and account status management."""

from typing import Dict, List

from library.exceptions import (
    DuplicateMemberError,
    MemberNotFoundError,
)
from library.models import Member


class MemberRegistry:
    """In-memory registry of library members keyed by member ID."""

    def __init__(self) -> None:
        self._members: Dict[str, Member] = {}

    def register_member(
        self,
        member_id: str,
        name: str,
        email: str,
        max_borrow_limit: int = 5,
    ) -> Member:
        """Register a new library member.

        Args:
            member_id: Unique identifier for the member.
            name: Full name of the member.
            email: Valid email address for the member.
            max_borrow_limit: Maximum simultaneous active loans allowed (>= 1).

        Returns:
            The newly created ``Member`` instance.

        Raises:
            DuplicateMemberError: If a member with ``member_id`` already exists.
            InvalidInputError: If any member field fails validation.
        """
        normalized_id = member_id.strip()
        if member_id in self._members:
            raise DuplicateMemberError(
                f"Member with ID '{normalized_id}' is already registered."
            )

        member = Member(
            member_id=normalized_id,
            name=name,
            email=email,
            max_borrow_limit=max_borrow_limit,
            active=True,
        )
        self._members[member.member_id] = member
        return member

    def get_member(self, member_id: str) -> Member:
        """Retrieve a registered member by ID.

        Args:
            member_id: Unique identifier of the member.

        Returns:
            The matching ``Member`` instance.

        Raises:
            MemberNotFoundError: If no member with ``member_id`` exists.
        """
        normalized_id = member_id.strip()
        if normalized_id not in self._members:
            raise MemberNotFoundError(
                f"Member with ID '{normalized_id}' not found."
            )
        return self._members[normalized_id]

    def deactivate_member(self, member_id: str) -> Member:
        """Deactivate a member account so they can no longer borrow books.

        Args:
            member_id: Unique identifier of the member.

        Returns:
            The updated ``Member`` instance with ``active=False``.

        Raises:
            MemberNotFoundError: If no member with ``member_id`` exists.
        """
        member = self.get_member(member_id)
        member.active = False
        return member

    def activate_member(self, member_id: str) -> Member:
        """Reactivate a previously deactivated member account.

        Args:
            member_id: Unique identifier of the member.

        Returns:
            The updated ``Member`` instance with ``active=True``.

        Raises:
            MemberNotFoundError: If no member with ``member_id`` exists.
        """
        member = self.get_member(member_id)
        member.active = True
        return member

    def list_members(self, active_only: bool = False) -> List[Member]:
        """Return registered members sorted by ``member_id``.

        Args:
            active_only: When ``True``, only active members are included.
        """
        members = [
            m
            for m in self._members.values()
            if not active_only or m.active
        ]
        members.sort(key=lambda m: m.member_id)
        return members
