"""The classroom view consumes only existing conclusions, never network identifiers."""
from types import SimpleNamespace

import pytest

from gui.pages.classroom import describe, OPEN, OWE, PERSONAL, UNKNOWN


@pytest.mark.parametrize("profiles,expected", [
    (("Mạng mở",), OPEN), (("OWE",), OWE),
    (("WPA2-Personal",), PERSONAL), ((), UNKNOWN),
])
def test_classroom_profiles(profiles, expected):
    assert describe(SimpleNamespace(profiles=profiles, missing=())) == expected


def test_partial_and_mixed_do_not_default_to_open():
    for profiles in [("Mạng mở",), ("WPA2-Personal",)]:
        assert describe(SimpleNamespace(profiles=profiles, missing=("partial",))) == UNKNOWN
    mixed = describe(SimpleNamespace(profiles=("Mạng mở", "WPA2-Personal"), missing=()))
    assert mixed.access == UNKNOWN.access and mixed.encryption == UNKNOWN.encryption


def test_authentication_and_encryption_are_independent():
    assert OPEN.access == OWE.access and OPEN.encryption != OWE.encryption
    assert OWE.encryption == PERSONAL.encryption and OWE.access != PERSONAL.access
    enterprise = describe(SimpleNamespace(profiles=("WPA2-Enterprise",), missing=()))
    assert enterprise.access != PERSONAL.access
