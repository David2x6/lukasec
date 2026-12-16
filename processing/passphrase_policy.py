"""Local checks on a user-supplied passphrase. Only a closed category can cross this boundary."""
import re

MIN_LENGTH = 12  # Same baseline as the project's PASS-001 (not a WPA minimum).
PERSONAL_AKMS = {"PSK", "PSK-SHA256", "FT-PSK", "SAE", "FT-SAE"}
CRITERION = "Wi-Fi passphrase"
TOPIC = "wifi.passphrase_policy"
OBSERVATIONS = {
    "below_minimum": "Below the project minimum of 12 characters.",
    "repeating": "The entire passphrase repeats a shorter block.",
    "basic_checks_met": "At least 12 characters with no exact whole-block repetition.",
}
ACTIONS = {
    "below_minimum": ("Use a longer, unique passphrase.", "Generate a new, long random passphrase."),
    "repeating": ("Replace the repeated pattern with unrelated words.", "Generate a new, long random passphrase."),
    "basic_checks_met": ("Check that the passphrase is unique to this network.", "Verify that the factory default was changed."),
}


def check_passphrase(value):
    """Count Unicode characters, not UTF-8 bytes. Never retain the value, length or a hash."""
    if not value or re.fullmatch(r"[0-9A-Fa-f]{64}", value):
        return None  # A raw PSK is not a passphrase.
    if len(value) < MIN_LENGTH:
        return "below_minimum"
    if value in (value + value)[1:-1]:
        return "repeating"
    return "basic_checks_met"


def personal_auth_confirmed(link, profile_verified):
    """An accepted personal profile and a negotiated suite are independent facts."""
    akm = link.get("akm")
    return link.get("protocol") != "Open" and (
        akm in PERSONAL_AKMS or (akm is None and profile_verified is True)
    )


def verified_check(connected):
    """Only a confirmed, authenticated session may supply this optional check."""
    link = connected.get("connected_security") or {}
    profile_verified = link.get("personal_profile_verified") is True
    if "personal_profile_verified" in link and (not profile_verified or "passphrase_check" not in link):
        raise ValueError("Unpaired personal profile verification")
    if "passphrase_check" not in link:
        return None
    result = link["passphrase_check"]
    if (not isinstance(result, str) or result not in OBSERVATIONS
            or connected.get("status") != "completed" or connected.get("outcome") != "verified"
            or link.get("bssid_verified") is not True or link.get("authentication") != "accepted_for_sample"
            or link.get("evidence_id") != "connected-link" or link.get("source") != "local_connection"
            or not personal_auth_confirmed(link, profile_verified)):
        raise ValueError("Invalid passphrase policy evidence")
    return result
