import secrets
from datetime import UTC, datetime
from typing import Annotated
from urllib.parse import urlencode

from cryptography.fernet import InvalidToken
from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import RedirectResponse
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from codesentinel_api.database import get_db
from codesentinel_api.errors import ApiError
from codesentinel_api.github import GitHubUser
from codesentinel_api.live_schemas import SessionView, UserSummary
from codesentinel_api.models import OAuthAttempt, User, UserSession, now
from codesentinel_api.security import (
    OAUTH_COOKIE,
    SESSION_COOKIE,
    cipher,
    digest,
    pkce_challenge,
    random_token,
    set_cookie,
)

DB = Annotated[Session, Depends(get_db)]
router = APIRouter(prefix="/api/v1/auth", tags=["GitHub sign-in"])


def require_session(request: Request, db: DB) -> UserSession:
    raw = request.cookies.get(SESSION_COOKIE, "")
    if not raw or len(raw) > 256:
        raise ApiError(401, "session_expired", "Sign in with GitHub.")
    session = db.scalar(select(UserSession).where(UserSession.token_hash == digest(raw)))
    if session is None or session.expires_at <= now():
        raise ApiError(401, "session_expired", "Sign in with GitHub again.")
    return session


Actor = Annotated[UserSession, Depends(require_session)]


def access_token(request: Request, actor: UserSession) -> str:
    try:
        return (
            cipher(request.app.state.settings)
            .decrypt(actor.encrypted_access_token.encode())
            .decode()
        )
    except InvalidToken:
        raise ApiError(401, "session_expired", "Sign in with GitHub again.") from None


@router.get("/github/login")
def login(request: Request, db: DB):
    config = request.app.state.settings
    state, binding, verifier = random_token(), random_token(), random_token()
    previous_binding = request.cookies.get(OAUTH_COOKIE, "")
    db.execute(delete(OAuthAttempt).where(OAuthAttempt.expires_at <= now()))
    db.execute(delete(UserSession).where(UserSession.expires_at <= now()))
    if previous_binding:
        db.execute(
            delete(OAuthAttempt).where(OAuthAttempt.binding_hash == digest(previous_binding))
        )
    db.add(
        OAuthAttempt(
            state_hash=digest(state),
            binding_hash=digest(binding),
            expires_at=now() + 600,
            encrypted_verifier=cipher(config).encrypt(verifier.encode()).decode(),
        )
    )
    db.commit()
    params = {
        "client_id": config.github_client_id,
        "redirect_uri": config.backend_origin + "/api/v1/auth/github/callback",
        "state": state,
        "code_challenge": pkce_challenge(verifier),
        "code_challenge_method": "S256",
    }
    response = RedirectResponse("https://github.com/login/oauth/authorize?" + urlencode(params))
    set_cookie(response, request, OAUTH_COOKIE, binding, 600)
    return response


@router.get("/github/callback")
def callback(request: Request, db: DB, code: str = "", state: str = "", error: str = ""):
    binding = request.cookies.get(OAUTH_COOKIE, "")
    if not state or not binding or len(state) > 256 or len(binding) > 256:
        raise ApiError(400, "invalid_oauth_state", "Restart GitHub sign-in.")
    encrypted_verifier = db.scalar(
        delete(OAuthAttempt)
        .where(
            OAuthAttempt.state_hash == digest(state),
            OAuthAttempt.binding_hash == digest(binding),
            OAuthAttempt.expires_at > now(),
        )
        .returning(OAuthAttempt.encrypted_verifier)
    )
    db.commit()
    if encrypted_verifier is None:
        raise ApiError(400, "invalid_oauth_state", "Restart GitHub sign-in.")
    if error or not code or len(code) > 1024:
        raise ApiError(400, "oauth_denied", "GitHub sign-in was not authorized.")
    config = request.app.state.settings
    try:
        verifier = cipher(config).decrypt(encrypted_verifier.encode()).decode()
    except InvalidToken:
        raise ApiError(400, "invalid_oauth_state", "Restart GitHub sign-in.") from None
    token = request.app.state.github.exchange(code, verifier)
    expires_at = now() + min(config.session_ttl_seconds, token.expires_in)
    profile_data, _ = request.app.state.github.get(token.access_token, "/user")
    profile = GitHubUser.model_validate(profile_data)
    user = db.scalar(select(User).where(User.github_id == profile.id))
    if user is None:
        user = User(github_id=profile.id, login=profile.login)
        db.add(user)
        db.flush()
    user.login = profile.login
    if expires_at <= now():
        raise ApiError(401, "session_expired", "GitHub authorization expired. Sign in again.")
    old_cookie = request.cookies.get(SESSION_COOKIE, "")
    if old_cookie:
        db.execute(delete(UserSession).where(UserSession.token_hash == digest(old_cookie)))
    raw = random_token()
    db.add(
        UserSession(
            token_hash=digest(raw),
            user_id=user.id,
            csrf_token=random_token(),
            encrypted_access_token=cipher(config).encrypt(token.access_token.encode()).decode(),
            expires_at=expires_at,
        )
    )
    db.commit()
    response = RedirectResponse(config.frontend_origin + "/#repositories", status_code=303)
    response.delete_cookie(OAUTH_COOKIE, path="/")
    set_cookie(response, request, SESSION_COOKIE, raw, expires_at - now())
    return response


@router.get("/session", response_model=SessionView)
def session_info(actor: Actor, db: DB):
    user = db.get(User, actor.user_id)
    return SessionView(
        user=UserSummary(id=user.id, github_id=user.github_id, login=user.login),
        expires_at=datetime.fromtimestamp(actor.expires_at, UTC),
        csrf_token=actor.csrf_token,
    )


@router.post("/logout", status_code=204)
def logout(request: Request, actor: Actor, db: DB):
    config = request.app.state.settings
    origin = request.headers.get("origin")
    supplied = request.headers.get("x-csrf-token", "")
    if origin not in {config.frontend_origin, config.backend_origin} or not secrets.compare_digest(
        supplied.encode(), actor.csrf_token.encode()
    ):
        raise ApiError(403, "csrf_failed", "A trusted origin and valid CSRF token are required.")
    db.delete(actor)
    db.commit()
    response = Response(status_code=204)
    response.delete_cookie(SESSION_COOKIE, path="/")
    return response
