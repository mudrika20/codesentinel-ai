import base64
import hashlib
import secrets

from cryptography.fernet import Fernet

SESSION_COOKIE = "codesentinel_session"
OAUTH_COOKIE = "codesentinel_oauth"


def digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def random_token() -> str:
    return secrets.token_urlsafe(32)


def pkce_challenge(verifier: str) -> str:
    return (
        base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    )


def cipher(settings) -> Fernet:
    return Fernet(settings.token_encryption_key.get_secret_value().encode())


def set_cookie(response, request, name: str, value: str, max_age: int) -> None:
    response.set_cookie(
        name,
        value,
        max_age=max_age,
        httponly=True,
        samesite="lax",
        secure=request.app.state.settings.backend_origin.startswith("https://"),
        path="/",
    )
