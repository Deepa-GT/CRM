"""Authentication utility tests."""

from app.auth.security import create_access_token, decode_token, hash_password, verify_password


def test_password_hashing():
    password = "TestPassword123"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong", hashed)


def test_jwt_token():
    token = create_access_token({"sub": "1", "email": "test@test.com"})
    payload = decode_token(token)
    assert payload is not None
    assert payload["sub"] == "1"
    assert payload["type"] == "access"
