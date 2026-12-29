import httpx2 as httpx
from pydantic import BaseModel, Field, ValidationError

from codesentinel_api.errors import ApiError


class OAuthToken(BaseModel):
    access_token: str = Field(min_length=1)
    token_type: str
    expires_in: int = Field(default=28800, gt=0)


class GitHubUser(BaseModel):
    id: int = Field(gt=0)
    login: str


class GitHubInstallation(BaseModel):
    id: int = Field(gt=0)
    app_id: int
    account: GitHubUser
    suspended_at: str | None = None


class InstallationList(BaseModel):
    installations: list[GitHubInstallation]


class GitHubRepository(BaseModel):
    id: int = Field(gt=0)
    full_name: str = Field(pattern=r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


class RepositoryList(BaseModel):
    repositories: list[GitHubRepository]


class Head(BaseModel):
    sha: str = Field(pattern=r"^[0-9a-f]{40}$")


class GitHubPull(BaseModel):
    number: int = Field(gt=0)
    title: str
    state: str = Field(pattern=r"^(open|closed)$")
    head: Head


class GitHubClient:
    def __init__(self, settings, transport=None):
        self.settings = settings
        self.client = httpx.Client(timeout=10, follow_redirects=False, transport=transport)

    def close(self):
        self.client.close()

    def _request(self, method: str, url: str, **kwargs):
        try:
            response = self.client.request(method, url, **kwargs)
        except httpx.HTTPError:
            raise ApiError(502, "github_unavailable", "GitHub could not be reached.") from None
        if response.status_code == 401:
            raise ApiError(401, "github_authorization_expired", "Sign in with GitHub again.")
        if response.status_code in {403, 429} and (
            response.status_code == 429
            or response.headers.get("x-ratelimit-remaining") == "0"
            or "retry-after" in response.headers
        ):
            hint = response.headers.get("retry-after", "60")
            hint = hint if hint.isdigit() and len(hint) <= 6 else "60"
            raise ApiError(429, "github_rate_limited", "GitHub request limit reached.", hint)
        if response.status_code in {403, 404}:
            raise ApiError(403, "github_access_denied", "GitHub access is not available.")
        if response.status_code != 200:
            raise ApiError(502, "github_error", "GitHub returned an unexpected response.")
        return response

    def exchange(self, code: str, verifier: str) -> OAuthToken:
        response = self._request(
            "POST",
            "https://github.com/login/oauth/access_token",
            headers={"Accept": "application/json"},
            data={
                "client_id": self.settings.github_client_id,
                "client_secret": self.settings.github_client_secret.get_secret_value(),
                "code": code,
                "code_verifier": verifier,
                "redirect_uri": self.settings.backend_origin + "/api/v1/auth/github/callback",
            },
        )
        try:
            result = OAuthToken.model_validate(response.json())
            if result.token_type.lower() != "bearer":
                raise ValueError
            return result
        except (ValidationError, ValueError):
            raise ApiError(
                400, "oauth_exchange_failed", "GitHub sign-in could not be completed."
            ) from None

    def get(self, token: str, path: str, params=None):
        response = self._request(
            "GET",
            "https://api.github.com" + path,
            params=params,
            headers={
                "Authorization": "Bearer " + token,
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2026-03-10",
            },
        )
        try:
            return response.json(), 'rel="next"' in response.headers.get("link", "")
        except ValueError:
            raise ApiError(
                502, "github_invalid_response", "GitHub returned invalid data."
            ) from None
