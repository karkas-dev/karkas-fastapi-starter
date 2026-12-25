"""Tests for password hashing and HS256 JWT token helpers."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from security import create_access_token, decode_access_token, hash_password, verify_password


def test_password_and_jwt_roundtrip() -> None:
    hashed = hash_password("s3cr3t!")
    assert verify_password("s3cr3t!", hashed)
    assert not verify_password("wrong", hashed)

    token = create_access_token("dev@karkas.studio")
    payload = decode_access_token(token)
    assert payload["sub"] == "dev@karkas.studio"
