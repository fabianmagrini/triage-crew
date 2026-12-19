import pytest

from triage_crew.security import key_matches

KEY = "secret-0123456789abcdef"


@pytest.mark.parametrize(
    ("header", "ok"),
    [
        (f"Bearer {KEY}", True),
        (f"bearer {KEY}", True),
        (KEY, True),  # OpenBot sends the Key field as typed; a bare key is common
        (f"  Bearer   {KEY}  ", True),
        (f"Bearer {KEY}x", False),
        ("Bearer ", False),
        ("", False),
        (None, False),
        ("Basic abc", False),
    ],
)
def test_key_matches(header: str | None, ok: bool) -> None:
    assert key_matches(header, KEY) is ok


def test_an_empty_expected_key_never_matches() -> None:
    assert key_matches("Bearer ", "") is False
    assert key_matches("", "") is False
