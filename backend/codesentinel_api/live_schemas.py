from datetime import datetime

from pydantic import BaseModel


class UserSummary(BaseModel):
    id: str
    github_id: int
    login: str


class SessionView(BaseModel):
    user: UserSummary
    expires_at: datetime
    csrf_token: str


class InstallationSummary(BaseModel):
    id: str
    account_login: str


class InstallationPage(BaseModel):
    items: list[InstallationSummary]
    next_cursor: str | None = None


class PullSummary(BaseModel):
    id: str
    number: int
    title: str
    state: str
    head_sha: str


class PullPage(BaseModel):
    items: list[PullSummary]
    next_cursor: str | None = None
