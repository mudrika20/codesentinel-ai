# Phase 2 source map

Snapshot of current Phase 2 source lines. Read this with PHASE-2-BACKEND.md for the data flow, field meanings and security rationale. Ranges cover complete statements, including repeated argument/column lines and closing punctuation. Parent statements overlap nested statements intentionally. Blank lines separate blocks; decorators register the function immediately below them. These references will change with future edits.

## backend/codesentinel_api/__main__.py

[Open source](../../backend/codesentinel_api/__main__.py)

| Lines | Statement | Explanation |
| --- | --- | --- |
| 1 | `import uvicorn` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 3-4 | `if __name__ == "__main__":` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 4 | `uvicorn.run("codesentinel_api.main:app", host="127.0.0.1", port=8000, access_log=False)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |

## backend/codesentinel_api/auth.py

[Open source](../../backend/codesentinel_api/auth.py)

| Lines | Statement | Explanation |
| --- | --- | --- |
| 1 | `import secrets` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 2 | `from datetime import UTC, datetime` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 3 | `from typing import Annotated` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 4 | `from urllib.parse import urlencode` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 6 | `from cryptography.fernet import InvalidToken` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 7 | `from fastapi import APIRouter, Depends, Request, Response` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 8 | `from fastapi.responses import RedirectResponse` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 9 | `from sqlalchemy import delete, select` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 10 | `from sqlalchemy.orm import Session` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 12 | `from codesentinel_api.database import get_db` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 13 | `from codesentinel_api.errors import ApiError` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 14 | `from codesentinel_api.github import GitHubUser` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 15 | `from codesentinel_api.live_schemas import SessionView, UserSummary` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 16 | `from codesentinel_api.models import OAuthAttempt, User, UserSession, now` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 17-25 | `from codesentinel_api.security import (` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 27 | `DB = Annotated[Session, Depends(get_db)]` | Assign DB from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 28 | `router = APIRouter(prefix="/api/v1/auth", tags=["GitHub sign-in"])` | Assign router from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 31-38 | `def require_session(request: Request, db: DB) -> UserSession:` | Find the hash of the browser cookie and reject missing or expired sessions. |
| 32 | `raw = request.cookies.get(SESSION_COOKIE, "")` | Assign raw from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 33-34 | `if not raw or len(raw) > 256:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 34 | `raise ApiError(401, "session_expired", "Sign in with GitHub.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 35 | `session = db.scalar(select(UserSession).where(UserSession.token_hash == digest(raw)))` | Assign session from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 36-37 | `if session is None or session.expires_at <= now():` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 37 | `raise ApiError(401, "session_expired", "Sign in with GitHub again.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 38 | `return session` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 41 | `Actor = Annotated[UserSession, Depends(require_session)]` | Assign Actor from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 44-52 | `def access_token(request: Request, actor: UserSession) -> str:` | Decrypt only the authenticated session token on the backend; reject unreadable ciphertext. |
| 45-52 | `try:` | Protect this operation with the explicit except/finally branches shown; failure handling and cleanup are not a successful fallback. |
| 46-50 | `return (` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 52 | `raise ApiError(401, "session_expired", "Sign in with GitHub again.") from None` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 56-84 | `def login(request: Request, db: DB):` | Persist a one-use browser-bound PKCE attempt before redirecting to GitHub. |
| 57 | `config = request.app.state.settings` | Assign config from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 58 | `state, binding, verifier = random_token(), random_token(), random_token()` | Assign (state, binding, verifier) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 59 | `previous_binding = request.cookies.get(OAUTH_COOKIE, "")` | Assign previous_binding from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 60 | `db.execute(delete(OAuthAttempt).where(OAuthAttempt.expires_at <= now()))` | Apply the parameterized delete/update operation shown; permissions and scope are established before this operation. |
| 61 | `db.execute(delete(UserSession).where(UserSession.expires_at <= now()))` | Apply the parameterized delete/update operation shown; permissions and scope are established before this operation. |
| 62-65 | `if previous_binding:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 63-65 | `db.execute(` | Apply the parameterized delete/update operation shown; permissions and scope are established before this operation. |
| 66-73 | `db.add(` | Schedule the displayed record for insertion in this database unit of work. |
| 74 | `db.commit()` | Persist the current database transaction. Pending writes before this line become durable in the configured database. |
| 75-81 | `params = {` | Assign params from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 82 | `response = RedirectResponse("https://github.com/login/oauth/authorize?" + urlencode(params))` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 83 | `set_cookie(response, request, OAUTH_COOKIE, binding, 600)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 84 | `return response` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 88-140 | `def callback(request: Request, db: DB, code: str = "", state: str = "", error: str = ""):` | Atomically consume a valid attempt, exchange the code, update identity and rotate the browser session. |
| 89 | `binding = request.cookies.get(OAUTH_COOKIE, "")` | Assign binding from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 90-91 | `if not state or not binding or len(state) > 256 or len(binding) > 256:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 91 | `raise ApiError(400, "invalid_oauth_state", "Restart GitHub sign-in.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 92-100 | `encrypted_verifier = db.scalar(` | Recoverable encrypted PKCE verifier; never included in the authorize redirect. The source declares its type/default/constraint. |
| 101 | `db.commit()` | Persist the current database transaction. Pending writes before this line become durable in the configured database. |
| 102-103 | `if encrypted_verifier is None:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 103 | `raise ApiError(400, "invalid_oauth_state", "Restart GitHub sign-in.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 104-105 | `if error or not code or len(code) > 1024:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 105 | `raise ApiError(400, "oauth_denied", "GitHub sign-in was not authorized.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 106 | `config = request.app.state.settings` | Assign config from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 107-110 | `try:` | Protect this operation with the explicit except/finally branches shown; failure handling and cleanup are not a successful fallback. |
| 108 | `verifier = cipher(config).decrypt(encrypted_verifier.encode()).decode()` | Assign verifier from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 110 | `raise ApiError(400, "invalid_oauth_state", "Restart GitHub sign-in.") from None` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 111 | `token = request.app.state.github.exchange(code, verifier)` | Assign token from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 112 | `expires_at = now() + min(config.session_ttl_seconds, token.expires_in)` | UTC epoch expiry; checks refuse values at or before the current time. The source declares its type/default/constraint. |
| 113 | `profile_data, _ = request.app.state.github.get(token.access_token, "/user")` | Assign (profile_data, _) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 114 | `profile = GitHubUser.model_validate(profile_data)` | Assign profile from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 115 | `user = db.scalar(select(User).where(User.github_id == profile.id))` | Assign user from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 116-119 | `if user is None:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 117 | `user = User(github_id=profile.id, login=profile.login)` | Assign user from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 118 | `db.add(user)` | Schedule the displayed record for insertion in this database unit of work. |
| 119 | `db.flush()` | Send pending writes within the transaction so generated IDs are available, without committing yet. |
| 120 | `user.login = profile.login` | Assign user.login from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 121-122 | `if expires_at <= now():` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 122 | `raise ApiError(401, "session_expired", "GitHub authorization expired. Sign in again.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 123 | `old_cookie = request.cookies.get(SESSION_COOKIE, "")` | Assign old_cookie from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 124-125 | `if old_cookie:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 125 | `db.execute(delete(UserSession).where(UserSession.token_hash == digest(old_cookie)))` | Apply the parameterized delete/update operation shown; permissions and scope are established before this operation. |
| 126 | `raw = random_token()` | Assign raw from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 127-135 | `db.add(` | Schedule the displayed record for insertion in this database unit of work. |
| 136 | `db.commit()` | Persist the current database transaction. Pending writes before this line become durable in the configured database. |
| 137 | `response = RedirectResponse(config.frontend_origin + "/#repositories", status_code=303)` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 138 | `response.delete_cookie(OAUTH_COOKIE, path="/")` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 139 | `set_cookie(response, request, SESSION_COOKIE, raw, expires_at - now())` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 140 | `return response` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 144-150 | `def session_info(actor: Actor, db: DB):` | Return identity, expiry and a separate CSRF token without provider credentials. |
| 145 | `user = db.get(User, actor.user_id)` | Assign user from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 146-150 | `return SessionView(` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 154-166 | `def logout(request: Request, actor: Actor, db: DB):` | Require trusted Origin and constant-time CSRF match, delete session and expire its cookie. |
| 155 | `config = request.app.state.settings` | Assign config from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 156 | `origin = request.headers.get("origin")` | Assign origin from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 157 | `supplied = request.headers.get("x-csrf-token", "")` | Assign supplied from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 158-161 | `if origin not in {config.frontend_origin, config.backend_origin} or not secrets.compare_digest(` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 161 | `raise ApiError(403, "csrf_failed", "A trusted origin and valid CSRF token are required.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 162 | `db.delete(actor)` | Apply the parameterized delete/update operation shown; permissions and scope are established before this operation. |
| 163 | `db.commit()` | Persist the current database transaction. Pending writes before this line become durable in the configured database. |
| 164 | `response = Response(status_code=204)` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 165 | `response.delete_cookie(SESSION_COOKIE, path="/")` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 166 | `return response` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |

## backend/codesentinel_api/browsing.py

[Open source](../../backend/codesentinel_api/browsing.py)

| Lines | Statement | Explanation |
| --- | --- | --- |
| 1 | `from fastapi import APIRouter, Request` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 2 | `from sqlalchemy import select` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 4 | `from codesentinel_api.auth import DB, Actor, access_token` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 5 | `from codesentinel_api.errors import ApiError` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 6 | `from codesentinel_api.github import GitHubPull, InstallationList, RepositoryList` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 7-12 | `from codesentinel_api.live_schemas import (` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 13-19 | `from codesentinel_api.models import (` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 20 | `from codesentinel_api.pagination import PAGE_SIZE, next_cursor, read_cursor` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 21 | `from codesentinel_api.schemas import Repository, RepositoryPage` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 23 | `router = APIRouter(prefix="/api/v1", tags=["Authorized GitHub browsing"])` | Assign router from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 26-40 | `def read_github(request: Request, db: DB, actor, path: str, page: int):` | Fetch as this user; revoke the local session when GitHub rejects authorization. |
| 27 | `params = {"page": page, "per_page": PAGE_SIZE}` | Assign params from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 28-29 | `if path.endswith("/pulls"):` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 29 | `params.update(state="open", sort="updated", direction="desc")` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 30-40 | `try:` | Protect this operation with the explicit except/finally branches shown; failure handling and cleanup are not a successful fallback. |
| 31-35 | `return request.app.state.github.get(` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 37-39 | `if error.status == 401:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 38 | `db.delete(actor)` | Apply the parameterized delete/update operation shown; permissions and scope are established before this operation. |
| 39 | `db.commit()` | Persist the current database transaction. Pending writes before this line become durable in the configured database. |
| 40 | `raise` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 44-61 | `def installations(request: Request, actor: Actor, db: DB, cursor: str &#124; None = None):` | List only authorized unsuspended installations of the configured App and persist discovery grants. |
| 45 | `page = read_cursor(cursor, "installations")` | Assign page from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 46 | `data, more = read_github(request, db, actor, "/user/installations", page)` | Assign (data, more) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 47 | `items = []` | Assign items from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 48-59 | `for item in InstallationList.model_validate(data).installations:` | Process each item from the displayed collection; the nested statements show validation and transformation for that item. |
| 49-50 | `if item.app_id != request.app.state.settings.github_app_id or item.suspended_at:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 50 | `continue` | Execute the displayed Python statement within its enclosing operation; bracket/indentation structure follows standard Python rules. |
| 51 | `record = db.scalar(select(Installation).where(Installation.github_id == item.id))` | Assign record from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 52-55 | `if record is None:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 53 | `record = Installation(github_id=item.id, account_login=item.account.login)` | Assign record from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 54 | `db.add(record)` | Schedule the displayed record for insertion in this database unit of work. |
| 55 | `db.flush()` | Send pending writes within the transaction so generated IDs are available, without committing yet. |
| 56 | `record.account_login = item.account.login` | Assign record.account_login from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 57-58 | `if db.get(InstallationAccess, (actor.user_id, record.id)) is None:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 58 | `db.add(InstallationAccess(user_id=actor.user_id, installation_id=record.id))` | Schedule the displayed record for insertion in this database unit of work. |
| 59 | `items.append(InstallationSummary(id=record.id, account_login=record.account_login))` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 60 | `db.commit()` | Persist the current database transaction. Pending writes before this line become durable in the configured database. |
| 61 | `return InstallationPage(items=items, next_cursor=next_cursor(page, more, "installations"))` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 65-105 | `def repositories(` | Require this user installation grant, fetch currently permitted repositories and persist discovery. |
| 72 | `grant = db.get(InstallationAccess, (actor.user_id, installation_id))` | Assign grant from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 73-76 | `if grant is None:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 74-76 | `raise ApiError(` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 77 | `installation = db.get(Installation, installation_id)` | Assign installation from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 78 | `page = read_cursor(cursor, installation_id)` | Assign page from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 79-85 | `data, more = read_github(` | Assign (data, more) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 86 | `items = []` | Assign items from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 87-103 | `for item in RepositoryList.model_validate(data).repositories:` | Process each item from the displayed collection; the nested statements show validation and transformation for that item. |
| 88 | `record = db.scalar(select(RepositoryRecord).where(RepositoryRecord.github_id == item.id))` | Assign record from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 89-94 | `if record is None:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 90-92 | `record = RepositoryRecord(` | Assign record from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 93 | `db.add(record)` | Schedule the displayed record for insertion in this database unit of work. |
| 94 | `db.flush()` | Send pending writes within the transaction so generated IDs are available, without committing yet. |
| 95 | `record.full_name, record.installation_id = item.full_name, installation.id` | Assign (record.full_name, record.installation_id) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 96 | `access = db.get(RepositoryAccess, (actor.user_id, record.id))` | Assign access from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 97-101 | `if access is None:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 98-100 | `access = RepositoryAccess(` | Assign access from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 101 | `db.add(access)` | Schedule the displayed record for insertion in this database unit of work. |
| 102 | `access.discovery_page = page` | Assign access.discovery_page from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 103 | `items.append(Repository(id=record.id, full_name=record.full_name))` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 104 | `db.commit()` | Persist the current database transaction. Pending writes before this line become durable in the configured database. |
| 105 | `return RepositoryPage(items=items, next_cursor=next_cursor(page, more, installation_id))` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 109-167 | `def pulls(request: Request, actor: Actor, db: DB, repository_id: str, cursor: str &#124; None = None):` | Require repository discovery, recheck current membership and then persist permitted PR summaries. |
| 110 | `access = db.get(RepositoryAccess, (actor.user_id, repository_id))` | Assign access from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 111-112 | `if access is None:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 112 | `raise ApiError(403, "repository_access_denied", "Discover an authorized repository first.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 113 | `repository = db.get(RepositoryRecord, repository_id)` | Assign repository from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 114 | `installation = db.get(Installation, repository.installation_id)` | Assign installation from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 115-121 | `membership_data, _ = read_github(` | Assign (membership_data, _) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 122-129 | `current = next(` | Assign current from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 130-131 | `if current is None:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 131 | `raise ApiError(403, "repository_access_changed", "Refresh your repository list.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 132 | `repository.full_name = current.full_name` | Assign repository.full_name from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 133 | `page = read_cursor(cursor, repository_id)` | Assign page from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 134 | `data, more = read_github(request, db, actor, f"/repos/{current.full_name}/pulls", page)` | Assign (data, more) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 135-136 | `if not isinstance(data, list):` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 136 | `raise ApiError(502, "github_invalid_response", "GitHub returned invalid PR data.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 137 | `items = []` | Assign items from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 138-165 | `for raw in data:` | Process each item from the displayed collection; the nested statements show validation and transformation for that item. |
| 139 | `item = GitHubPull.model_validate(raw)` | Assign item from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 140-145 | `record = db.scalar(` | Assign record from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 146-155 | `if record is None:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 147-153 | `record = PullRequestRecord(` | Assign record from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 154 | `db.add(record)` | Schedule the displayed record for insertion in this database unit of work. |
| 155 | `db.flush()` | Send pending writes within the transaction so generated IDs are available, without committing yet. |
| 156 | `record.title, record.state, record.head_sha = item.title, item.state, item.head.sha` | Assign (record.title, record.state, record.head_sha) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 157-165 | `items.append(` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 166 | `db.commit()` | Persist the current database transaction. Pending writes before this line become durable in the configured database. |
| 167 | `return PullPage(items=items, next_cursor=next_cursor(page, more, repository_id))` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |

## backend/codesentinel_api/config.py

[Open source](../../backend/codesentinel_api/config.py)

| Lines | Statement | Explanation |
| --- | --- | --- |
| 1 | `from pathlib import Path` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 2 | `from typing import Literal` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 3 | `from urllib.parse import urlsplit` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 5 | `from cryptography.fernet import Fernet` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 6 | `from pydantic import Field, SecretStr, field_validator, model_validator` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 7 | `from pydantic_settings import BaseSettings, SettingsConfigDict` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 10-82 | `class Settings(BaseSettings):` | Define Settings: the named configuration, validated response, client or resource abstraction. |
| 11-17 | `model_config = SettingsConfigDict(` | Assign model_config from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 19 | `environment: Literal["development", "test"] = "development"` | Assign environment from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 20 | `demo_enabled: bool = False` | Assign demo_enabled from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 21 | `frontend_origin: str = "http://localhost:5173"` | Assign frontend_origin from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 22 | `live_enabled: bool = False` | Explicit opt-in for Phase 2 routes, off by default. The source declares its type/default/constraint. |
| 23 | `database_url: SecretStr &#124; None = Field(default=None, min_length=1)` | Masked connection setting; PostgreSQL is required outside test mode. The source declares its type/default/constraint. |
| 24 | `github_app_id: int &#124; None = Field(default=None, gt=0)` | Numeric App identity used to filter installations. The source declares its type/default/constraint. |
| 25 | `github_client_id: str &#124; None = Field(default=None, min_length=1)` | Public App client identity for OAuth, distinct from numeric App ID. The source declares its type/default/constraint. |
| 26 | `github_client_secret: SecretStr &#124; None = Field(default=None, min_length=1)` | Masked App client secret; never returned to browser responses. The source declares its type/default/constraint. |
| 27 | `token_encryption_key: SecretStr &#124; None = Field(default=None, min_length=1)` | Masked Fernet key that must be preserved while stored sessions exist. The source declares its type/default/constraint. |
| 28 | `backend_origin: str = "http://localhost:8000"` | Fixed local callback/cookie origin, not an arbitrary return URL. The source declares its type/default/constraint. |
| 29 | `session_ttl_seconds: int = Field(default=28800, ge=300, le=28800)` | Bounded local session lifetime, at most eight hours. The source declares its type/default/constraint. |
| 32-61 | `def validate_live_configuration(self):` | Require complete, mutually exclusive live settings, PostgreSQL outside tests, valid encryption and matching cookie origins. |
| 33 | `self.validate_local_origin(self.backend_origin)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 34-39 | `if self.database_url is not None:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 35 | `url = self.database_url.get_secret_value()` | Assign url from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 36-39 | `if not url.startswith("postgresql+psycopg://") and not (` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 39 | `raise ValueError("Use PostgreSQL with psycopg; SQLite is allowed only in tests.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 40-60 | `if self.live_enabled:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 41-42 | `if self.demo_enabled:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 42 | `raise ValueError("Live and synthetic demo modes cannot run together.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 43-49 | `required = (` | Assign required from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 50-53 | `if not all(required):` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 51-53 | `raise ValueError(` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 54 | `frontend, backend = urlsplit(self.frontend_origin), urlsplit(self.backend_origin)` | Assign (frontend, backend) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 55-56 | `if frontend.hostname != backend.hostname or frontend.scheme != backend.scheme:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 56 | `raise ValueError("Use the same scheme and loopback hostname for browser cookies.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 57-60 | `try:` | Protect this operation with the explicit except/finally branches shown; failure handling and cleanup are not a successful fallback. |
| 58 | `Fernet(self.token_encryption_key.get_secret_value().encode())` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 60 | `raise ValueError("TOKEN_ENCRYPTION_KEY must be a valid Fernet key.") from None` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 61 | `return self` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 65-82 | `def validate_local_origin(cls, value: str) -> str:` | Reject external or malformed origins; preserve the existing loopback-only development policy. |
| 66 | `origin = urlsplit(value)` | Assign origin from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 67 | `port = origin.port` | Assign port from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 68-79 | `if (` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 79 | `raise ValueError("Use an exact localhost or 127.0.0.1 HTTP origin without a path.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 80-81 | `if origin.netloc.endswith(":"):` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 81 | `raise ValueError("An origin with a colon must include a valid port.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 82 | `return value` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |

## backend/codesentinel_api/database.py

[Open source](../../backend/codesentinel_api/database.py)

| Lines | Statement | Explanation |
| --- | --- | --- |
| 1 | `from collections.abc import Iterator` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 3 | `from fastapi import Request` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 4 | `from sqlalchemy import create_engine, event` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 5 | `from sqlalchemy.orm import Session, sessionmaker` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 6 | `from sqlalchemy.pool import StaticPool` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 9-21 | `class Database:` | Define Database: the named configuration, validated response, client or resource abstraction. |
| 10-21 | `def __init__(self, url: str):` | Define this scoped helper; its indented statements below implement the named operation. |
| 11 | `options = {"pool_pre_ping": True, "hide_parameters": True}` | Assign options from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 12-13 | `if url.startswith("sqlite"):` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 13 | `options.update(connect_args={"check_same_thread": False}, poolclass=StaticPool)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 14 | `self.engine = create_engine(url, **options)` | Assign self.engine from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 15-19 | `if url.startswith("sqlite"):` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 18-19 | `def enable_foreign_keys(connection, _record):` | Enable relational integrity for SQLite test connections. |
| 19 | `connection.execute("PRAGMA foreign_keys=ON")` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 21 | `self.sessions = sessionmaker(self.engine, expire_on_commit=False)` | Assign self.sessions from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 24-26 | `def get_db(request: Request) -> Iterator[Session]:` | Provide and clean up one database unit of work per request. |
| 25-26 | `with request.app.state.database.sessions() as session:` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 26 | `yield session` | Provide the resource to the surrounding request/test/lifespan, resuming afterward for cleanup. |

## backend/codesentinel_api/errors.py

[Open source](../../backend/codesentinel_api/errors.py)

| Lines | Statement | Explanation |
| --- | --- | --- |
| 1 | `from fastapi import Request` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 2 | `from fastapi.responses import JSONResponse` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 5-8 | `class ApiError(Exception):` | Define ApiError: the named configuration, validated response, client or resource abstraction. |
| 6-8 | `def __init__(self, status: int, code: str, message: str, retry_after: str &#124; None = None):` | Define this scoped helper; its indented statements below implement the named operation. |
| 7 | `self.status, self.code, self.message = status, code, message` | Assign (self.status, self.code, self.message) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 8 | `self.retry_after = retry_after` | Assign self.retry_after from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 11-19 | `def api_error_handler(_request: Request, error: ApiError) -> JSONResponse:` | Return a sanitized domain error with no-store and optional bounded retry hint. |
| 12 | `headers = {"Cache-Control": "no-store"}` | Assign headers from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 13-14 | `if error.retry_after:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 14 | `headers["Retry-After"] = error.retry_after` | Assign headers['Retry-After'] from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 15-19 | `return JSONResponse(` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |

## backend/codesentinel_api/github.py

[Open source](../../backend/codesentinel_api/github.py)

| Lines | Statement | Explanation |
| --- | --- | --- |
| 1 | `import httpx2 as httpx` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 2 | `from pydantic import BaseModel, Field, ValidationError` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 4 | `from codesentinel_api.errors import ApiError` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 7-10 | `class OAuthToken(BaseModel):` | Define OAuthToken: the named configuration, validated response, client or resource abstraction. |
| 8 | `access_token: str = Field(min_length=1)` | Assign access_token from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 9 | `token_type: str` | Assign token_type from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 10 | `expires_in: int = Field(default=28800, gt=0)` | Assign expires_in from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 13-15 | `class GitHubUser(BaseModel):` | Define GitHubUser: the named configuration, validated response, client or resource abstraction. |
| 14 | `id: int = Field(gt=0)` | Assign id from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 15 | `login: str` | Assign login from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 18-22 | `class GitHubInstallation(BaseModel):` | Define GitHubInstallation: the named configuration, validated response, client or resource abstraction. |
| 19 | `id: int = Field(gt=0)` | Assign id from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 20 | `app_id: int` | Assign app_id from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 21 | `account: GitHubUser` | Assign account from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 22 | `suspended_at: str &#124; None = None` | Assign suspended_at from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 25-26 | `class InstallationList(BaseModel):` | Define InstallationList: the named configuration, validated response, client or resource abstraction. |
| 26 | `installations: list[GitHubInstallation]` | Assign installations from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 29-31 | `class GitHubRepository(BaseModel):` | Define GitHubRepository: the named configuration, validated response, client or resource abstraction. |
| 30 | `id: int = Field(gt=0)` | Assign id from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 31 | `full_name: str = Field(pattern=r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")` | Validated repository owner/name; no arbitrary upstream base URL is accepted. The source declares its type/default/constraint. |
| 34-35 | `class RepositoryList(BaseModel):` | Define RepositoryList: the named configuration, validated response, client or resource abstraction. |
| 35 | `repositories: list[GitHubRepository]` | Assign repositories from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 38-39 | `class Head(BaseModel):` | Define Head: the named configuration, validated response, client or resource abstraction. |
| 39 | `sha: str = Field(pattern=r"^[0-9a-f]{40}$")` | Assign sha from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 42-46 | `class GitHubPull(BaseModel):` | Define GitHubPull: the named configuration, validated response, client or resource abstraction. |
| 43 | `number: int = Field(gt=0)` | PR number, unique together with its owning repository. The source declares its type/default/constraint. |
| 44 | `title: str` | Assign title from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 45 | `state: str = Field(pattern=r"^(open&#124;closed)$")` | Assign state from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 46 | `head: Head` | Assign head from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 49-117 | `class GitHubClient:` | Define GitHubClient: the named configuration, validated response, client or resource abstraction. |
| 50-52 | `def __init__(self, settings, transport=None):` | Define this scoped helper; its indented statements below implement the named operation. |
| 51 | `self.settings = settings` | Assign self.settings from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 52 | `self.client = httpx.Client(timeout=10, follow_redirects=False, transport=transport)` | Assign self.client from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 54-55 | `def close(self):` | Release the underlying HTTP client resources. |
| 55 | `self.client.close()` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 57-76 | `def _request(self, method: str, url: str, **kwargs):` | Make a bounded fixed-host provider request and map HTTP/network failures safely. |
| 58-61 | `try:` | Protect this operation with the explicit except/finally branches shown; failure handling and cleanup are not a successful fallback. |
| 59 | `response = self.client.request(method, url, **kwargs)` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 61 | `raise ApiError(502, "github_unavailable", "GitHub could not be reached.") from None` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 62-63 | `if response.status_code == 401:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 63 | `raise ApiError(401, "github_authorization_expired", "Sign in with GitHub again.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 64-71 | `if response.status_code in {403, 429} and (` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 69 | `hint = response.headers.get("retry-after", "60")` | Assign hint from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 70 | `hint = hint if hint.isdigit() and len(hint) <= 6 else "60"` | Assign hint from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 71 | `raise ApiError(429, "github_rate_limited", "GitHub request limit reached.", hint)` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 72-73 | `if response.status_code in {403, 404}:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 73 | `raise ApiError(403, "github_access_denied", "GitHub access is not available.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 74-75 | `if response.status_code != 200:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 75 | `raise ApiError(502, "github_error", "GitHub returned an unexpected response.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 76 | `return response` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 78-99 | `def exchange(self, code: str, verifier: str) -> OAuthToken:` | Exchange an OAuth code and PKCE verifier server-side; validate the returned bearer token. |
| 79-90 | `response = self._request(` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 91-99 | `try:` | Protect this operation with the explicit except/finally branches shown; failure handling and cleanup are not a successful fallback. |
| 92 | `result = OAuthToken.model_validate(response.json())` | Assign result from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 93-94 | `if result.token_type.lower() != "bearer":` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 94 | `raise ValueError` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 95 | `return result` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 97-99 | `raise ApiError(` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 101-117 | `def get(self, token: str, path: str, params=None):` | Read JSON using the App user token and report only whether another page exists. |
| 102-111 | `response = self._request(` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 112-117 | `try:` | Protect this operation with the explicit except/finally branches shown; failure handling and cleanup are not a successful fallback. |
| 113 | `return response.json(), 'rel="next"' in response.headers.get("link", "")` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 115-117 | `raise ApiError(` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |

## backend/codesentinel_api/live_schemas.py

[Open source](../../backend/codesentinel_api/live_schemas.py)

| Lines | Statement | Explanation |
| --- | --- | --- |
| 1 | `from datetime import datetime` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 3 | `from pydantic import BaseModel` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 6-9 | `class UserSummary(BaseModel):` | Define UserSummary: the named configuration, validated response, client or resource abstraction. |
| 7 | `id: str` | Assign id from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 8 | `github_id: int` | Stable numeric upstream identity, distinct from the local opaque UUID. The source declares its type/default/constraint. |
| 9 | `login: str` | Assign login from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 12-15 | `class SessionView(BaseModel):` | Define SessionView: the named configuration, validated response, client or resource abstraction. |
| 13 | `user: UserSummary` | Assign user from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 14 | `expires_at: datetime` | UTC epoch expiry; checks refuse values at or before the current time. The source declares its type/default/constraint. |
| 15 | `csrf_token: str` | Independent anti-CSRF value used for authenticated logout. The source declares its type/default/constraint. |
| 18-20 | `class InstallationSummary(BaseModel):` | Define InstallationSummary: the named configuration, validated response, client or resource abstraction. |
| 19 | `id: str` | Assign id from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 20 | `account_login: str` | Assign account_login from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 23-25 | `class InstallationPage(BaseModel):` | Define InstallationPage: the named configuration, validated response, client or resource abstraction. |
| 24 | `items: list[InstallationSummary]` | Assign items from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 25 | `next_cursor: str &#124; None = None` | Assign next_cursor from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 28-33 | `class PullSummary(BaseModel):` | Define PullSummary: the named configuration, validated response, client or resource abstraction. |
| 29 | `id: str` | Assign id from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 30 | `number: int` | PR number, unique together with its owning repository. The source declares its type/default/constraint. |
| 31 | `title: str` | Assign title from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 32 | `state: str` | Assign state from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 33 | `head_sha: str` | Commit identity from the authorized PR summary. The source declares its type/default/constraint. |
| 36-38 | `class PullPage(BaseModel):` | Define PullPage: the named configuration, validated response, client or resource abstraction. |
| 37 | `items: list[PullSummary]` | Assign items from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 38 | `next_cursor: str &#124; None = None` | Assign next_cursor from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |

## backend/codesentinel_api/main.py

[Open source](../../backend/codesentinel_api/main.py)

| Lines | Statement | Explanation |
| --- | --- | --- |
| 1 | `from contextlib import asynccontextmanager` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 3 | `from fastapi import FastAPI, Request` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 4 | `from fastapi.middleware.cors import CORSMiddleware` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 5 | `from fastapi.responses import JSONResponse` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 6 | `from pydantic import ValidationError` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 7 | `from sqlalchemy.exc import SQLAlchemyError` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 9 | `from codesentinel_api.auth import router as auth_router` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 10 | `from codesentinel_api.browsing import router as browsing_router` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 11 | `from codesentinel_api.config import Settings` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 12 | `from codesentinel_api.database import Database` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 13 | `from codesentinel_api.demo import router as demo_router` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 14 | `from codesentinel_api.errors import ApiError, api_error_handler` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 15 | `from codesentinel_api.github import GitHubClient` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 16 | `from codesentinel_api.schemas import HealthResponse` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 17 | `from codesentinel_api.security import OAUTH_COOKIE, SESSION_COOKIE` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 20-109 | `def create_app(settings: Settings &#124; None = None, *, database=None, github=None) -> FastAPI:` | Build the local application with isolated demo/live routes and injectable test resources. |
| 21 | `config = settings if settings is not None else Settings()` | Assign config from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 24-37 | `async def lifespan(application):` | Open live resources when needed and clean up owned resources in finally. |
| 25-29 | `if config.live_enabled:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 26-28 | `application.state.database = database or Database(` | Assign application.state.database from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 29 | `application.state.github = github or GitHubClient(config)` | Assign application.state.github from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 30-37 | `try:` | Protect this operation with the explicit except/finally branches shown; failure handling and cleanup are not a successful fallback. |
| 31 | `yield` | Provide the resource to the surrounding request/test/lifespan, resuming afterward for cleanup. |
| 33-37 | `if config.live_enabled:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 34-35 | `if database is None:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 35 | `application.state.database.engine.dispose()` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 36-37 | `if github is None:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 37 | `application.state.github.close()` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 39-44 | `application = FastAPI(` | Assign application from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 45 | `application.state.settings = config` | Assign application.state.settings from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 48-54 | `def handle_api_error(request: Request, error: ApiError):` | Map safe errors and clear invalid browser/OAuth cookies. |
| 49 | `response = api_error_handler(request, error)` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 50-51 | `if error.status == 401:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 51 | `response.delete_cookie(SESSION_COOKIE, path="/")` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 52-53 | `if error.code.startswith("oauth_") or error.code == "invalid_oauth_state":` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 53 | `response.delete_cookie(OAUTH_COOKIE, path="/")` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 54 | `return response` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 57-67 | `def handle_database_error(_request: Request, _error: SQLAlchemyError):` | Return a generic 503 without database credentials or SQL parameters. |
| 58-67 | `return JSONResponse(` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 70-80 | `def handle_upstream_validation(_request: Request, _error: ValidationError):` | Return a generic 502 rather than disclosing malformed provider data. |
| 71-80 | `return JSONResponse(` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 83-88 | `async def prevent_live_caching(request: Request, call_next):` | Mark live responses no-store/no-referrer to reduce sensitive response retention. |
| 84 | `response = await call_next(request)` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 85-87 | `if config.live_enabled:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 86 | `response.headers["Cache-Control"] = "no-store"` | Assign response.headers['Cache-Control'] from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 87 | `response.headers["Referrer-Policy"] = "no-referrer"` | Assign response.headers['Referrer-Policy'] from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 88 | `return response` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 90-97 | `application.add_middleware(` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 100-101 | `def health() -> HealthResponse:` | Report process liveness without claiming database/queue readiness. |
| 101 | `return HealthResponse(mode="demo" if config.demo_enabled else "development")` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 103-104 | `if config.demo_enabled:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 104 | `application.include_router(demo_router)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 105-107 | `if config.live_enabled:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 106 | `application.include_router(auth_router)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 107 | `application.include_router(browsing_router)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 109 | `return application` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 112 | `app = create_app()` | Assign app from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |

## backend/codesentinel_api/models.py

[Open source](../../backend/codesentinel_api/models.py)

| Lines | Statement | Explanation |
| --- | --- | --- |
| 1 | `import time` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 2 | `from uuid import uuid4` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 4 | `from sqlalchemy import BigInteger, ForeignKey, String, Text, UniqueConstraint` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 5 | `from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 8-9 | `def new_id() -> str:` | Generate an opaque internal UUID when a record is inserted. |
| 9 | `return str(uuid4())` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 12-13 | `def now() -> int:` | Read UTC epoch seconds for unambiguous expiry comparisons. |
| 13 | `return int(time.time())` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 16-17 | `class Base(DeclarativeBase):` | Define Base: a persisted table with columns detailed in the field guide. |
| 17 | `pass` | Use inherited behavior without adding statements in this class/body. |
| 20-24 | `class User(Base):` | Define User: a persisted table with columns detailed in the field guide. |
| 21 | `__tablename__ = "users"` | Assign __tablename__ from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 22 | `id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)` | Assign id from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 23 | `github_id: Mapped[int] = mapped_column(BigInteger, unique=True)` | Stable numeric upstream identity, distinct from the local opaque UUID. The source declares its type/default/constraint. |
| 24 | `login: Mapped[str] = mapped_column(String(100))` | Assign login from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 27-32 | `class OAuthAttempt(Base):` | Define OAuthAttempt: a persisted table with columns detailed in the field guide. |
| 28 | `__tablename__ = "oauth_attempts"` | Assign __tablename__ from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 29 | `state_hash: Mapped[str] = mapped_column(String(64), primary_key=True)` | Digest used to identify and consume one OAuth attempt. The source declares its type/default/constraint. |
| 30 | `binding_hash: Mapped[str] = mapped_column(String(64))` | Digest of the cookie that binds an attempt to its initiating browser. The source declares its type/default/constraint. |
| 31 | `encrypted_verifier: Mapped[str] = mapped_column(Text)` | Recoverable encrypted PKCE verifier; never included in the authorize redirect. The source declares its type/default/constraint. |
| 32 | `expires_at: Mapped[int] = mapped_column(BigInteger, index=True)` | UTC epoch expiry; checks refuse values at or before the current time. The source declares its type/default/constraint. |
| 35-42 | `class UserSession(Base):` | Define UserSession: a persisted table with columns detailed in the field guide. |
| 36 | `__tablename__ = "user_sessions"` | Assign __tablename__ from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 37 | `id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)` | Assign id from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 38 | `token_hash: Mapped[str] = mapped_column(String(64), unique=True)` | Digest of the opaque browser session cookie; the raw cookie is not persisted. The source declares its type/default/constraint. |
| 39 | `user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)` | Foreign-key ownership binding to the exact user. The source declares its type/default/constraint. |
| 40 | `encrypted_access_token: Mapped[str] = mapped_column(Text)` | Encrypted provider credential retained only on the backend. The source declares its type/default/constraint. |
| 41 | `csrf_token: Mapped[str] = mapped_column(String(100))` | Independent anti-CSRF value used for authenticated logout. The source declares its type/default/constraint. |
| 42 | `expires_at: Mapped[int] = mapped_column(BigInteger, index=True)` | UTC epoch expiry; checks refuse values at or before the current time. The source declares its type/default/constraint. |
| 45-49 | `class Installation(Base):` | Define Installation: a persisted table with columns detailed in the field guide. |
| 46 | `__tablename__ = "installations"` | Assign __tablename__ from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 47 | `id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)` | Assign id from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 48 | `github_id: Mapped[int] = mapped_column(BigInteger, unique=True)` | Stable numeric upstream identity, distinct from the local opaque UUID. The source declares its type/default/constraint. |
| 49 | `account_login: Mapped[str] = mapped_column(String(100))` | Assign account_login from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 52-59 | `class InstallationAccess(Base):` | Define InstallationAccess: a persisted table with columns detailed in the field guide. |
| 53 | `__tablename__ = "installation_access"` | Assign __tablename__ from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 54-56 | `user_id: Mapped[str] = mapped_column(` | Foreign-key ownership binding to the exact user. The source declares its type/default/constraint. |
| 57-59 | `installation_id: Mapped[str] = mapped_column(` | Foreign key or request selector for the discovered installation. The source declares its type/default/constraint. |
| 62-67 | `class RepositoryRecord(Base):` | Define RepositoryRecord: a persisted table with columns detailed in the field guide. |
| 63 | `__tablename__ = "repositories"` | Assign __tablename__ from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 64 | `id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)` | Assign id from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 65 | `github_id: Mapped[int] = mapped_column(BigInteger, unique=True)` | Stable numeric upstream identity, distinct from the local opaque UUID. The source declares its type/default/constraint. |
| 66 | `installation_id: Mapped[str] = mapped_column(ForeignKey("installations.id"))` | Foreign key or request selector for the discovered installation. The source declares its type/default/constraint. |
| 67 | `full_name: Mapped[str] = mapped_column(String(256))` | Validated repository owner/name; no arbitrary upstream base URL is accepted. The source declares its type/default/constraint. |
| 70-78 | `class RepositoryAccess(Base):` | Define RepositoryAccess: a persisted table with columns detailed in the field guide. |
| 71 | `__tablename__ = "repository_access"` | Assign __tablename__ from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 72-74 | `user_id: Mapped[str] = mapped_column(` | Foreign-key ownership binding to the exact user. The source declares its type/default/constraint. |
| 75-77 | `repository_id: Mapped[str] = mapped_column(` | Foreign key or request selector for the discovered repository. The source declares its type/default/constraint. |
| 78 | `discovery_page: Mapped[int]` | Current user discovery page used for a fail-closed membership recheck. The source declares its type/default/constraint. |
| 81-89 | `class PullRequestRecord(Base):` | Define PullRequestRecord: a persisted table with columns detailed in the field guide. |
| 82 | `__tablename__ = "pull_requests"` | Assign __tablename__ from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 83 | `__table_args__ = (UniqueConstraint("repository_id", "number"),)` | Assign __table_args__ from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 84 | `id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)` | Assign id from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 85 | `repository_id: Mapped[str] = mapped_column(ForeignKey("repositories.id"))` | Foreign key or request selector for the discovered repository. The source declares its type/default/constraint. |
| 86 | `number: Mapped[int]` | PR number, unique together with its owning repository. The source declares its type/default/constraint. |
| 87 | `title: Mapped[str] = mapped_column(Text)` | Assign title from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 88 | `state: Mapped[str] = mapped_column(String(20))` | Assign state from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 89 | `head_sha: Mapped[str] = mapped_column(String(64))` | Commit identity from the authorized PR summary. The source declares its type/default/constraint. |

## backend/codesentinel_api/pagination.py

[Open source](../../backend/codesentinel_api/pagination.py)

| Lines | Statement | Explanation |
| --- | --- | --- |
| 1 | `import base64` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 3 | `from codesentinel_api.errors import ApiError` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 5 | `PAGE_SIZE = 30` | Assign PAGE_SIZE from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 8-20 | `def read_cursor(cursor: str &#124; None, scope: str) -> int:` | Decode and validate resource scope and bounded page number; this is not authorization. |
| 9-10 | `if cursor is None:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 10 | `return 1` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 11-20 | `try:` | Protect this operation with the explicit except/finally branches shown; failure handling and cleanup are not a successful fallback. |
| 12-13 | `if len(cursor) > 512:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 13 | `raise ValueError` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 14 | `decoded = base64.b64decode(cursor, altchars=b"-_", validate=True).decode()` | Assign decoded from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 15 | `prefix, page = decoded.rsplit("&#124;", 1)` | Assign (prefix, page) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 16-17 | `if prefix != scope or not page.isdigit() or not 1 <= int(page) <= 1000:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 17 | `raise ValueError` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 18 | `return int(page)` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 20 | `raise ApiError(400, "invalid_cursor", "Restart pagination for this resource.") from None` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 23-28 | `def next_cursor(page: int, has_next: bool, scope: str) -> str &#124; None:` | Emit an opaque next-page cursor or stop at the page limit. |
| 24-25 | `if not has_next:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 25 | `return None` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 26-27 | `if page >= 1000:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 27 | `raise ApiError(400, "pagination_limit", "The local browsing page limit was reached.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 28 | `return base64.urlsafe_b64encode(f"{scope}&#124;{page + 1}".encode()).decode()` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |

## backend/codesentinel_api/security.py

[Open source](../../backend/codesentinel_api/security.py)

| Lines | Statement | Explanation |
| --- | --- | --- |
| 1 | `import base64` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 2 | `import hashlib` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 3 | `import secrets` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 5 | `from cryptography.fernet import Fernet` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 7 | `SESSION_COOKIE = "codesentinel_session"` | Assign SESSION_COOKIE from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 8 | `OAUTH_COOKIE = "codesentinel_oauth"` | Assign OAUTH_COOKIE from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 11-12 | `def digest(value: str) -> str:` | Hash an unpredictable token so its raw browser value is not stored. |
| 12 | `return hashlib.sha256(value.encode()).hexdigest()` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 15-16 | `def random_token() -> str:` | Generate an independent unpredictable value using the standard secrets library. |
| 16 | `return secrets.token_urlsafe(32)` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 19-22 | `def pkce_challenge(verifier: str) -> str:` | Build the standard S256 PKCE challenge for the verifier. |
| 20-22 | `return (` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 25-26 | `def cipher(settings) -> Fernet:` | Construct the established Fernet implementation using the masked local key. |
| 26 | `return Fernet(settings.token_encryption_key.get_secret_value().encode())` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 29-38 | `def set_cookie(response, request, name: str, value: str, max_age: int) -> None:` | Set a host-only, HTTP-only, SameSite cookie with HTTPS Secure behavior. |
| 30-38 | `response.set_cookie(` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |

## backend/migrations/env.py

[Open source](../../backend/migrations/env.py)

| Lines | Statement | Explanation |
| --- | --- | --- |
| 1 | `from alembic import context` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 2 | `from sqlalchemy import create_engine, pool` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 4 | `from codesentinel_api.config import Settings` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 5 | `from codesentinel_api.models import Base` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 7 | `config = context.config` | Assign config from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 8 | `target_metadata = Base.metadata` | Assign target_metadata from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 11-14 | `def migrate(connection):` | Run versioned migration operations inside Alembic transaction management. |
| 12 | `context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 13-14 | `with context.begin_transaction():` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 14 | `context.run_migrations()` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 17 | `provided = config.attributes.get("connection")` | Assign provided from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 18-33 | `if provided is not None:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 19 | `migrate(provided)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 21 | `settings = Settings()` | Assign settings from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 22-23 | `if settings.database_url is None:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 23 | `raise RuntimeError("Set CODESENTINEL_DATABASE_URL before running migrations.")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 24 | `url = settings.database_url.get_secret_value()` | Assign url from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 25-33 | `if context.is_offline_mode():` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 26 | `context.configure(url=url, target_metadata=target_metadata, literal_binds=True)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 27-28 | `with context.begin_transaction():` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 28 | `context.run_migrations()` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 30 | `engine = create_engine(url, poolclass=pool.NullPool, hide_parameters=True)` | Assign engine from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 31-32 | `with engine.connect() as connection:` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 32 | `migrate(connection)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 33 | `engine.dispose()` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |

## backend/migrations/versions/0001_phase_2_identity_and_repository_.py

[Open source](../../backend/migrations/versions/0001_phase_2_identity_and_repository_.py)

| Lines | Statement | Explanation |
| --- | --- | --- |
| 1 | `"""Phase 2 identity and repository persistence"""` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 3 | `import sqlalchemy as sa` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 4 | `from alembic import op` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 6 | `revision = "0001"` | Assign revision from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 7 | `down_revision = None` | Assign down_revision from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 8 | `branch_labels = None` | Assign branch_labels from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 9 | `depends_on = None` | Assign depends_on from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 12-101 | `def upgrade():` | Create the explicit eight-table Phase 2 schema, relationships and indexes. |
| 14-21 | `op.create_table(` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 22-29 | `op.create_table(` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 30-32 | `op.create_index(` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 33-40 | `op.create_table(` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 41-48 | `op.create_table(` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 49-61 | `op.create_table(` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 62-73 | `op.create_table(` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 74-76 | `op.create_index(` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 77 | `op.create_index(op.f("ix_user_sessions_user_id"), "user_sessions", ["user_id"], unique=False)` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 78-92 | `op.create_table(` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 93-101 | `op.create_table(` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 105-117 | `def downgrade():` | Remove the Phase 2 schema in dependency-safe reverse order. |
| 107 | `op.drop_table("repository_access")` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 108 | `op.drop_table("pull_requests")` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 109 | `op.drop_index(op.f("ix_user_sessions_user_id"), table_name="user_sessions")` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 110 | `op.drop_index(op.f("ix_user_sessions_expires_at"), table_name="user_sessions")` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 111 | `op.drop_table("user_sessions")` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 112 | `op.drop_table("repositories")` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 113 | `op.drop_table("installation_access")` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 114 | `op.drop_table("users")` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 115 | `op.drop_index(op.f("ix_oauth_attempts_expires_at"), table_name="oauth_attempts")` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 116 | `op.drop_table("oauth_attempts")` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |
| 117 | `op.drop_table("installations")` | Apply this explicit Alembic table/index operation. Repeated column definitions follow the field and constraint meanings in the walkthrough. |

## backend/tests/test_phase2.py

[Open source](../../backend/tests/test_phase2.py)

| Lines | Statement | Explanation |
| --- | --- | --- |
| 1 | `from urllib.parse import parse_qs, urlencode, urlsplit` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 3 | `import httpx2 as httpx` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 4 | `import pytest` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 5 | `from alembic import command` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 6 | `from alembic.config import Config` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 7 | `from cryptography.fernet import Fernet` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 8 | `from fastapi.testclient import TestClient` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 9 | `from sqlalchemy import select` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 11 | `from codesentinel_api.config import Settings` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 12 | `from codesentinel_api.database import Database` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 13 | `from codesentinel_api.github import GitHubClient` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 14 | `from codesentinel_api.main import create_app` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 15 | `from codesentinel_api.models import OAuthAttempt, RepositoryRecord, UserSession, now` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 16 | `from codesentinel_api.security import SESSION_COOKIE, digest, pkce_challenge` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 20-101 | `def live():` | Build an isolated migrated test database and simulated GitHub HTTP transport. |
| 21-31 | `settings = Settings(` | Assign settings from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 32 | `db = Database("sqlite://")` | Assign db from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 33 | `config = Config("alembic.ini")` | Assign config from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 34-36 | `with db.engine.begin() as connection:` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 35 | `config.attributes["connection"] = connection` | Assign config.attributes['connection'] from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 36 | `command.upgrade(config, "head")` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 37-44 | `state = {` | Assign state from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 46-93 | `def upstream(request):` | Serve synthetic provider fixtures; no real network credentials are involved. |
| 47 | `state["calls"].append(request)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 48-49 | `if state["status"] != 200:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 49 | `return httpx.Response(state["status"], headers=state.get("headers", {}))` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 50-51 | `if state["malformed"]:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 51 | `return httpx.Response(200, json={"unexpected": "data"})` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 52 | `path = request.url.path` | Assign path from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 53 | `headers = {"link": '<https://api.github.com/ignored>; rel="next"'} if state["more"] else {}` | Assign headers from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 54-62 | `if path == "/login/oauth/access_token":` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 55-62 | `return httpx.Response(` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 63-64 | `if path == "/user":` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 64 | `return httpx.Response(200, json={"id": state["profile_id"], "login": "fixture-user"})` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 65-81 | `if path == "/user/installations":` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 66-81 | `return httpx.Response(` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 82-84 | `if path == "/user/installations/55/repositories":` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 83 | `items = [{"id": 100, "full_name": "fixture-org/repo"}] if state["repositories"] else []` | Assign items from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 84 | `return httpx.Response(200, headers=headers, json={"repositories": items})` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 85-92 | `if path == "/repos/fixture-org/repo/pulls":` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 86-92 | `return httpx.Response(` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 93 | `raise AssertionError("Unexpected provider path")` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 95 | `github = GitHubClient(settings, transport=httpx.MockTransport(upstream))` | Assign github from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 96-99 | `with TestClient(` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 99 | `yield client, db, state, settings` | Provide the resource to the surrounding request/test/lifespan, resuming afterward for cleanup. |
| 100 | `github.close()` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 101 | `db.engine.dispose()` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 104-114 | `def sign_in(client):` | Exercise real local OAuth routes with a simulated provider response. |
| 105 | `response = client.get("/api/v1/auth/github/login", follow_redirects=False)` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 106 | `assert response.status_code == 307` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 107 | `query = parse_qs(urlsplit(response.headers["location"]).query)` | Assign query from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 108-112 | `callback = client.get(` | Assign callback from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 113 | `assert callback.status_code == 303` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 114 | `return query, callback` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 117-124 | `def discover(client):` | Exercise user-scoped installation and repository discovery in tests. |
| 118 | `installations = client.get("/api/v1/installations")` | Assign installations from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 119 | `assert installations.status_code == 200` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 120 | `assert len(installations.json()["items"]) == 1` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 121 | `installation = installations.json()["items"][0]["id"]` | Assign installation from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 122 | `repositories = client.get("/api/v1/repositories", params={"installation_id": installation})` | Assign repositories from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 123 | `assert repositories.status_code == 200` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 124 | `return installation, repositories.json()["items"][0]["id"]` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 127-154 | `def test_login_session_encryption_and_rotation(live):` | Test: login session encryption and rotation. Parameterized variants are independent assertions of this behavior. |
| 128 | `client, db, state, settings = live` | Assign (client, db, state, settings) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 129 | `assert client.get("/api/v1/auth/session").status_code == 401` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 130 | `query, response = sign_in(client)` | Assign (query, response) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 131 | `assert query["code_challenge_method"] == ["S256"]` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 132 | `exchange = state["calls"][0]` | Assign exchange from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 133 | `form = parse_qs(exchange.content.decode())` | Assign form from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 134 | `assert pkce_challenge(form["code_verifier"][0]) == query["code_challenge"][0]` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 135 | `assert response.headers["location"] == settings.frontend_origin + "/#repositories"` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 136 | `assert "HttpOnly" in response.headers.get("set-cookie")` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 137 | `assert "SameSite=lax" in response.headers.get("set-cookie")` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 138 | `view = client.get("/api/v1/auth/session")` | Assign view from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 139 | `assert view.status_code == 200` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 140 | `assert view.json()["user"]["github_id"] == 1` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 141 | `assert "access_token" not in view.text` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 142 | `raw_cookie = client.cookies.get(SESSION_COOKIE)` | Assign raw_cookie from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 143-147 | `with db.sessions() as session:` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 144 | `stored = session.scalar(select(UserSession))` | Assign stored from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 145 | `assert stored.token_hash == digest(raw_cookie)` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 146 | `assert "ghu_synthetic_test_only" not in stored.encrypted_access_token` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 147 | `assert stored.expires_at <= now() + 3600` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 148 | `sign_in(client)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 149 | `assert client.cookies.get(SESSION_COOKIE) != raw_cookie` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 150-154 | `with db.sessions() as session:` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 151-154 | `assert (` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 157-176 | `def test_state_binding_replay_and_expiry(live):` | Test: state binding replay and expiry. Parameterized variants are independent assertions of this behavior. |
| 158 | `client, db, _state, _settings = live` | Assign (client, db, _state, _settings) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 159 | `query, _ = sign_in(client)` | Assign (query, _) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 160-162 | `replay = client.get(` | Assign replay from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 163 | `assert replay.status_code == 400` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 164 | `login = client.get("/api/v1/auth/github/login", follow_redirects=False)` | Assign login from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 165 | `state = parse_qs(urlsplit(login.headers["location"]).query)["state"][0]` | Assign state from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 166 | `response = client.get("/api/v1/auth/github/callback", params={"state": "wrong", "code": "x"})` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 167 | `assert response.status_code == 400` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 168 | `login = client.get("/api/v1/auth/github/login", follow_redirects=False)` | Assign login from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 169 | `state = parse_qs(urlsplit(login.headers["location"]).query)["state"][0]` | Assign state from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 170-173 | `with db.sessions() as session:` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 171 | `attempt = session.get(OAuthAttempt, digest(state))` | Assign attempt from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 172 | `attempt.expires_at = now() - 1` | Assign attempt.expires_at from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 173 | `session.commit()` | Persist the current database transaction. Pending writes before this line become durable in the configured database. |
| 174 | `expired = client.get("/api/v1/auth/github/callback", params={"state": state, "code": "x"})` | Assign expired from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 175 | `assert expired.status_code == 400` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 176 | `assert _state["calls"][-1].url.path == "/user"` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 179-204 | `def test_logout_requires_origin_and_csrf_and_revokes_session(live):` | Test: logout requires origin and csrf and revokes session. Parameterized variants are independent assertions of this behavior. |
| 180 | `client, _db, _state, settings = live` | Assign (client, _db, _state, settings) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 181 | `sign_in(client)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 182 | `token = client.get("/api/v1/auth/session").json()["csrf_token"]` | Assign token from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 183 | `assert client.post("/api/v1/auth/logout").status_code == 403` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 184-189 | `assert (` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 190-196 | `assert (` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 197-203 | `assert (` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 204 | `assert client.get("/api/v1/auth/session").status_code == 401` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 207-215 | `def test_session_expiry(live):` | Test: session expiry. Parameterized variants are independent assertions of this behavior. |
| 208 | `client, db, _state, _settings = live` | Assign (client, db, _state, _settings) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 209 | `sign_in(client)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 210-213 | `with db.sessions() as session:` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 211 | `stored = session.scalar(select(UserSession))` | Assign stored from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 212 | `stored.expires_at = now() - 1` | Assign stored.expires_at from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 213 | `session.commit()` | Persist the current database transaction. Pending writes before this line become durable in the configured database. |
| 214 | `assert client.get("/api/v1/auth/session").status_code == 401` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 215 | `assert client.get("/api/v1/installations").status_code == 401` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 218-231 | `def test_authorized_browsing_persists_and_revoked_membership_is_denied(live):` | Test: authorized browsing persists and revoked membership is denied. Parameterized variants are independent assertions of this behavior. |
| 219 | `client, db, state, _settings = live` | Assign (client, db, state, _settings) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 220 | `sign_in(client)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 221 | `_installation, repository = discover(client)` | Assign (_installation, repository) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 222 | `assert "state" not in state["calls"][-1].url.params` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 223 | `response = client.get(f"/api/v1/repositories/{repository}/pulls")` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 224 | `assert response.status_code == 200` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 225 | `assert response.json()["items"][0]["number"] == 4` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 226 | `assert response.json()["items"][0]["head_sha"] == "a" * 40` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 227 | `assert state["calls"][-1].url.params["state"] == "open"` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 228-229 | `with db.sessions() as session:` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 229 | `assert session.get(RepositoryRecord, repository).github_id == 100` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 230 | `state["repositories"] = False` | Assign state['repositories'] from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 231 | `assert client.get(f"/api/v1/repositories/{repository}/pulls").status_code == 403` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 234-246 | `def test_cross_user_ids_do_not_grant_access(live):` | Test: cross user ids do not grant access. Parameterized variants are independent assertions of this behavior. |
| 235 | `client, _db, state, _settings = live` | Assign (client, _db, state, _settings) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 236 | `sign_in(client)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 237 | `installation, repository = discover(client)` | Assign (installation, repository) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 238 | `state["profile_id"] = 2` | Assign state['profile_id'] from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 239 | `sign_in(client)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 240 | `count = len(state["calls"])` | Assign count from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 241-244 | `assert (` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 245 | `assert client.get(f"/api/v1/repositories/{repository}/pulls").status_code == 403` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 246 | `assert len(state["calls"]) == count` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 249-266 | `def test_resource_scoped_pagination_and_no_arbitrary_link_following(live):` | Test: resource scoped pagination and no arbitrary link following. Parameterized variants are independent assertions of this behavior. |
| 250 | `client, _db, state, _settings = live` | Assign (client, _db, state, _settings) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 251 | `sign_in(client)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 252 | `state["more"] = True` | Assign state['more'] from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 253 | `first = client.get("/api/v1/installations").json()` | Assign first from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 254 | `cursor = first["next_cursor"]` | Assign cursor from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 255 | `assert cursor` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 256 | `assert client.get("/api/v1/installations?" + urlencode({"cursor": cursor})).status_code == 200` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 257 | `assert str(state["calls"][-1].url.params.get("page")) == "2"` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 258 | `installation = first["items"][0]["id"]` | Assign installation from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 259-264 | `assert (` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 265 | `assert client.get("/api/v1/installations", params={"cursor": "bad"}).status_code == 400` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 266 | `assert all(call.url.host in {"github.com", "api.github.com"} for call in state["calls"])` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 270-279 | `def test_upstream_failures_are_sanitized(live, status, expected):` | Test: upstream failures are sanitized. Parameterized variants are independent assertions of this behavior. |
| 271 | `client, _db, state, _settings = live` | Assign (client, _db, state, _settings) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 272 | `sign_in(client)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 273 | `state["status"] = status` | Assign state['status'] from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 274 | `response = client.get("/api/v1/installations")` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 275 | `assert response.status_code == expected` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 276 | `assert "error" in response.json()` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 277 | `assert "ghu_" not in response.text` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 278-279 | `if status == 401:` | Check the displayed condition; only execute this indented branch when true. Negative security/configuration checks refuse unsafe requests rather than substituting success. |
| 279 | `assert client.get("/api/v1/auth/session").status_code == 401` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 282-292 | `def test_rate_limits_and_invalid_upstream_data(live):` | Test: rate limits and invalid upstream data. Parameterized variants are independent assertions of this behavior. |
| 283 | `client, _db, state, _settings = live` | Assign (client, _db, state, _settings) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 284 | `sign_in(client)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 285 | `state.update(status=403, headers={"x-ratelimit-remaining": "0", "retry-after": "45"})` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 286 | `response = client.get("/api/v1/installations")` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 287 | `assert response.status_code == 429` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 288 | `assert response.headers["Retry-After"] == "45"` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 289 | `state.update(status=200, malformed=True)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 290 | `response = client.get("/api/v1/installations")` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 291 | `assert response.status_code == 502` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 292 | `assert response.json()["error"]["code"] == "github_invalid_response"` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 295-304 | `def test_live_cors_cookies_and_nostore(live):` | Test: live cors cookies and nostore. Parameterized variants are independent assertions of this behavior. |
| 296 | `client, _db, _state, settings = live` | Assign (client, _db, _state, settings) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 297 | `sign_in(client)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 298 | `response = client.get("/api/v1/auth/session", headers={"Origin": settings.frontend_origin})` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 299 | `assert response.headers["Access-Control-Allow-Credentials"] == "true"` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 300 | `assert response.headers["Access-Control-Allow-Origin"] == settings.frontend_origin` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 301 | `assert response.headers["Cache-Control"] == "no-store"` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 302 | `assert response.headers["Referrer-Policy"] == "no-referrer"` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 303 | `blocked = client.get("/api/v1/auth/session", headers={"Origin": "https://evil.example"})` | Assign blocked from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 304 | `assert "Access-Control-Allow-Origin" not in blocked.headers` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 307-313 | `def test_migration_roundtrip(live):` | Test: migration roundtrip. Parameterized variants are independent assertions of this behavior. |
| 308 | `_client, db, _state, _settings = live` | Assign (_client, db, _state, _settings) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 309 | `config = Config("alembic.ini")` | Assign config from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 310-313 | `with db.engine.begin() as connection:` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 311 | `config.attributes["connection"] = connection` | Assign config.attributes['connection'] from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 312 | `command.downgrade(config, "base")` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 313 | `command.upgrade(config, "head")` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 316-325 | `def test_callback_without_browser_binding_never_exchanges_code(live):` | Test: callback without browser binding never exchanges code. Parameterized variants are independent assertions of this behavior. |
| 317 | `client, _db, state, _settings = live` | Assign (client, _db, state, _settings) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 318 | `response = client.get("/api/v1/auth/github/login", follow_redirects=False)` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 319 | `query = parse_qs(urlsplit(response.headers["location"]).query)` | Assign query from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 320 | `client.cookies.clear()` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 321-323 | `callback = client.get(` | Assign callback from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 324 | `assert callback.status_code == 400` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 325 | `assert not state["calls"]` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 328-339 | `def test_denied_oauth_consumes_the_attempt_without_creating_session(live):` | Test: denied oauth consumes the attempt without creating session. Parameterized variants are independent assertions of this behavior. |
| 329 | `client, db, state, _settings = live` | Assign (client, db, state, _settings) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 330 | `response = client.get("/api/v1/auth/github/login", follow_redirects=False)` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 331 | `value = parse_qs(urlsplit(response.headers["location"]).query)["state"][0]` | Assign value from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 332-334 | `denied = client.get(` | Assign denied from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 335 | `assert denied.status_code == 400` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 336-338 | `with db.sessions() as session:` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 337 | `assert session.get(OAuthAttempt, digest(value)) is None` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 338 | `assert session.scalar(select(UserSession)) is None` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 339 | `assert not state["calls"]` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 342-349 | `def test_empty_repositories_are_success_not_permission_failure(live):` | Test: empty repositories are success not permission failure. Parameterized variants are independent assertions of this behavior. |
| 343 | `client, _db, state, _settings = live` | Assign (client, _db, state, _settings) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 344 | `sign_in(client)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 345 | `installation = client.get("/api/v1/installations").json()["items"][0]["id"]` | Assign installation from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 346 | `state["repositories"] = False` | Assign state['repositories'] from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 347 | `response = client.get("/api/v1/repositories", params={"installation_id": installation})` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 348 | `assert response.status_code == 200` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 349 | `assert response.json() == {"items": [], "next_cursor": None}` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 352-364 | `def test_network_failures_are_safe_and_do_not_invent_data(live):` | Test: network failures are safe and do not invent data. Parameterized variants are independent assertions of this behavior. |
| 353 | `client, _db, _state, settings = live` | Assign (client, _db, _state, settings) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 354 | `sign_in(client)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 356-357 | `def timeout(request):` | Define this scoped helper; its indented statements below implement the named operation. |
| 357 | `raise httpx.ConnectTimeout("synthetic network outage", request=request)` | Stop the normal path with the explicit error shown. User-facing domain errors are mapped to sanitized responses. |
| 359 | `replacement = GitHubClient(settings, transport=httpx.MockTransport(timeout))` | Assign replacement from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 360 | `client.app.state.github = replacement` | Assign client.app.state.github from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 361 | `response = client.get("/api/v1/installations")` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 362 | `assert response.status_code == 502` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 363 | `assert response.json()["error"]["code"] == "github_unavailable"` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 364 | `replacement.close()` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 367-374 | `def test_session_survives_application_recreation(live):` | Test: session survives application recreation. Parameterized variants are independent assertions of this behavior. |
| 368 | `client, db, _state, settings = live` | Assign (client, db, _state, settings) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 369 | `sign_in(client)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 370 | `cookie = client.cookies.get(SESSION_COOKIE)` | Assign cookie from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 371 | `app = create_app(settings, database=db, github=client.app.state.github)` | Assign app from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 372-374 | `with TestClient(app, base_url="http://localhost:8000") as restarted:` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 373 | `restarted.cookies.set(SESSION_COOKIE, cookie)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 374 | `assert restarted.get("/api/v1/auth/session").status_code == 200` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 377-385 | `def test_metadata_matches_migrated_schema(live):` | Test: metadata matches migrated schema. Parameterized variants are independent assertions of this behavior. |
| 378 | `from alembic.autogenerate import compare_metadata` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 379 | `from alembic.migration import MigrationContext` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 381 | `from codesentinel_api.models import Base` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 383 | `_client, db, _state, _settings = live` | Assign (_client, db, _state, _settings) from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 384-385 | `with db.engine.connect() as connection:` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 385 | `assert compare_metadata(MigrationContext.configure(connection), Base.metadata) == []` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 388-405 | `def test_persistence_after_closing_and_reopening_database(tmp_path):` | Test: persistence after closing and reopening database. Parameterized variants are independent assertions of this behavior. |
| 389 | `from codesentinel_api.models import User` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 391 | `url = "sqlite:///" + (tmp_path / "persistence.sqlite").as_posix()` | Assign url from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 392 | `config = Config("alembic.ini")` | Assign config from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 393 | `original = Database(url)` | Assign original from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 394-396 | `with original.engine.begin() as connection:` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 395 | `config.attributes["connection"] = connection` | Assign config.attributes['connection'] from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 396 | `command.upgrade(config, "head")` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 397-399 | `with original.sessions() as session:` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 398 | `session.add(User(github_id=321, login="persisted-fixture"))` | Schedule the displayed record for insertion in this database unit of work. |
| 399 | `session.commit()` | Persist the current database transaction. Pending writes before this line become durable in the configured database. |
| 400 | `original.engine.dispose()` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 401 | `reopened = Database(url)` | Assign reopened from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 402-404 | `with reopened.sessions() as session:` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 403 | `user = session.scalar(select(User).where(User.github_id == 321))` | Assign user from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 404 | `assert user.login == "persisted-fixture"` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 405 | `reopened.engine.dispose()` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |

## backend/tests/test_phase2_config.py

[Open source](../../backend/tests/test_phase2_config.py)

| Lines | Statement | Explanation |
| --- | --- | --- |
| 1 | `import pytest` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 2 | `from cryptography.fernet import Fernet` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 3 | `from pydantic import ValidationError` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 5 | `from codesentinel_api.config import Settings` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 6 | `from codesentinel_api.errors import ApiError` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 7 | `from codesentinel_api.pagination import next_cursor, read_cursor` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 10-21 | `def live_values():` | Construct synthetic required settings for negative validation tests. |
| 11-21 | `return dict(` | Return this value to the caller. Route responses use the declared public schema; error handlers return only the safe status/envelope. |
| 43-47 | `def test_live_config_refuses_unsafe_or_incomplete_values(change):` | Test: live config refuses unsafe or incomplete values. Parameterized variants are independent assertions of this behavior. |
| 44 | `values = live_values()` | Assign values from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 45 | `values.update(change)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 46-47 | `with pytest.raises(ValidationError):` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 47 | `Settings(**values)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 50-52 | `def test_sqlite_is_rejected_outside_tests():` | Test: sqlite is rejected outside tests. Parameterized variants are independent assertions of this behavior. |
| 51-52 | `with pytest.raises(ValidationError):` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 52 | `Settings(_env_file=None, environment="development", database_url="sqlite://")` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 55-58 | `def test_secret_settings_do_not_show_values_in_repr():` | Test: secret settings do not show values in repr. Parameterized variants are independent assertions of this behavior. |
| 56 | `config = Settings(**live_values())` | Assign config from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 57 | `assert "fixture-secret" not in repr(config)` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 58 | `assert config.token_encryption_key.get_secret_value() not in repr(config)` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 61-68 | `def test_cursor_validation_and_page_cap():` | Test: cursor validation and page cap. Parameterized variants are independent assertions of this behavior. |
| 62 | `assert read_cursor(next_cursor(1, True, "fixture"), "fixture") == 2` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 63 | `assert next_cursor(2, False, "fixture") is None` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 64-66 | `for value in ["x" * 513, "%%%%", "4piD"]:` | Process each item from the displayed collection; the nested statements show validation and transformation for that item. |
| 65-66 | `with pytest.raises(ApiError):` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 66 | `read_cursor(value, "fixture")` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 67-68 | `with pytest.raises(ApiError):` | Enter the displayed resource/transaction context and ensure its context cleanup on exit. Nested statements show the work performed. |
| 68 | `next_cursor(1000, True, "fixture")` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 71-91 | `def test_https_live_cookies_are_secure():` | Test: https live cookies are secure. Parameterized variants are independent assertions of this behavior. |
| 72 | `from types import SimpleNamespace` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 74 | `from fastapi import Request, Response` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 76 | `from codesentinel_api.security import set_cookie` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 78 | `response = Response()` | Assign response from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 79-88 | `request = Request(` | Assign request from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 89 | `set_cookie(response, request, "fixture", "synthetic", 60)` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 90 | `assert "Secure" in response.headers["set-cookie"]` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 91 | `assert "HttpOnly" in response.headers["set-cookie"]` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
| 94-102 | `def test_documented_entrypoint_disables_access_logs(monkeypatch):` | Test: documented entrypoint disables access logs. Parameterized variants are independent assertions of this behavior. |
| 95 | `import runpy` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 97 | `import uvicorn` | Import the named definitions for the responsibilities described in the walkthrough; this line does not call those functions. |
| 99 | `calls = []` | Assign calls from the expression shown. The enclosing function/table responsibility explains how this intermediate value is used; masked settings remain masked until explicitly read server-side. |
| 100 | `monkeypatch.setattr(uvicorn, "run", lambda *args, **kwargs: calls.append((args, kwargs)))` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 101 | `runpy.run_module("codesentinel_api", run_name="__main__")` | Execute the displayed call or module documentation expression as part of the enclosing operation; nested arguments contain its exact values. |
| 102 | `assert calls[0][1]["access_log"] is False` | Require the displayed predicate to be true; otherwise this test fails. Fixture values are synthetic and do not prove a live GitHub/PostgreSQL integration. |
