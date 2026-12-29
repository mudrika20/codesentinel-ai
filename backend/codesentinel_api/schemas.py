from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    mode: Literal["development", "demo"]


class Repository(BaseModel):
    id: str
    full_name: str


class RepositoryPage(BaseModel):
    items: list[Repository]
    next_cursor: str | None = None


class ReviewStatus(BaseModel):
    review_id: str
    state: Literal["pending", "in_progress", "completed", "failed"]
    reviewed_sha: str = Field(pattern=r"^[0-9a-f]{40}$")
    updated_at: datetime


class Finding(BaseModel):
    id: str
    severity: Literal["warning"]
    path: str
    line: int = Field(ge=1)
    message: str


class ReviewResults(BaseModel):
    review_id: str
    reviewed_sha: str = Field(pattern=r"^[0-9a-f]{40}$")
    findings: list[Finding]
