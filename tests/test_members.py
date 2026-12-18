"""Tests for member registration, validation, and account status."""

import pytest

from library import (
    DuplicateMemberError,
    InvalidInputError,
    MemberNotFoundError,
    MemberRegistry,
)


def test_register_and_get_member():
    registry = MemberRegistry()
    member = registry.register_member(
        member_id="M100",
        name="Clara Oswald",
        email="clara@example.com",
        max_borrow_limit=4,
    )
    assert member.active is True
    assert member.max_borrow_limit == 4
    assert registry.get_member("M100") is member


def test_register_duplicate_member_raises():
    registry = MemberRegistry()
    registry.register_member("M100", "Clara Oswald", "clara@example.com")
    with pytest.raises(DuplicateMemberError):
        registry.register_member("M100", "Another Person", "other@example.com")


def test_register_member_invalid_email_raises():
    registry = MemberRegistry()
    with pytest.raises(InvalidInputError):
        registry.register_member("M101", "Test User", "invalid-email")


def test_deactivate_and_activate_member():
    registry = MemberRegistry()
    registry.register_member("M100", "Clara Oswald", "clara@example.com")

    deactivated = registry.deactivate_member("M100")
    assert deactivated.active is False
    assert registry.list_members(active_only=True) == []

    reactivated = registry.activate_member("M100")
    assert reactivated.active is True
    assert len(registry.list_members(active_only=True)) == 1


def test_get_unknown_member_raises():
    registry = MemberRegistry()
    with pytest.raises(MemberNotFoundError):
        registry.get_member("UNKNOWN")
