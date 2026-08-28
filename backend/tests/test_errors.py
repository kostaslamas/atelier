"""sanitize_error is the last thing between a subprocess and a browser."""

import pytest

from app.errors import sanitize_error

CASES = [
    ("token ghp_" + "a" * 36, "ghp_"),
    ("aws AKIA" + "A" * 16, "AKIA"),
    ("slack xoxb-1234567890-abcdef", "xoxb-"),
    ("Authorization: Bearer " + "x" * 40, "Bearer x"),
    ("-----BEGIN RSA PRIVATE KEY-----\nabc\n-----END RSA PRIVATE KEY-----", "PRIVATE KEY"),
]


@pytest.mark.parametrize(("raw", "leak"), CASES)
def test_credential_shapes_are_redacted(raw, leak):
    cleaned = sanitize_error(raw)
    assert leak not in cleaned
    assert "[redacted]" in cleaned


def test_output_is_truncated():
    assert len(sanitize_error("x" * 5000)) == 300


def test_empty_input_is_safe():
    assert sanitize_error("") == ""
