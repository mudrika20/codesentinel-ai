from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator

SHA = r"^[0-9a-f]{40}$"


class ReviewFinding(BaseModel):
    id: str = Field(min_length=1, max_length=80, pattern=r"^[A-Za-z0-9_-]+$")
    severity: Literal["error", "warning", "info"]
    path: str = Field(min_length=1, max_length=1024)
    line: int = Field(ge=1)
    message: str = Field(min_length=1, max_length=4000)
    suggestion: str | None = Field(default=None, max_length=4000)


class ReviewerOutput(BaseModel):
    summary: str = Field(max_length=2000)
    findings: list[ReviewFinding] = Field(max_length=20)

    @model_validator(mode="after")
    def unique_findings(self):
        if len({item.id for item in self.findings}) != len(self.findings):
            raise ValueError("Finding IDs must be unique.")
        return self


class PublicationOutcome(BaseModel):
    finding_id: str
    status: Literal["published", "already_published", "failed"]
    message: str


class ReviewView(BaseModel):
    id: str
    pr_id: str
    state: Literal["pending", "in_progress", "completed", "failed"]
    reviewed_sha: str = Field(pattern=SHA)
    head_sha: str = Field(pattern=SHA)
    provider_mode: Literal["mock", "live"]
    created_at: datetime
    updated_at: datetime
    summary: str
    failure: str | None
    findings: list[ReviewFinding]
    publication: list[PublicationOutcome]
    can_publish: bool
    next_poll_ms: int = 5000


class ReviewPage(BaseModel):
    items: list[ReviewView]
    next_cursor: str | None = None


class PublishReviewInput(BaseModel):
    expected_head_sha: str = Field(pattern=SHA)
    approved_finding_ids: list[str] = Field(min_length=1, max_length=5)

    @model_validator(mode="after")
    def unique_selection(self):
        if len(set(self.approved_finding_ids)) != len(self.approved_finding_ids):
            raise ValueError("Select each finding once.")
        return self


class PublishReviewResult(BaseModel):
    review_id: str
    reviewed_sha: str
    outcomes: list[PublicationOutcome]
