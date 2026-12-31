import json
import re
from dataclasses import dataclass

import httpx2 as httpx
import jwt
from pydantic import BaseModel, Field

from codesentinel_api.github import GitHubPull
from codesentinel_api.models import now
from codesentinel_api.review_schemas import ReviewFinding


class IntegrationError(Exception):
    def __init__(self, code: str, *, retryable=False, uncertain=False):
        self.code, self.retryable, self.uncertain = code, retryable, uncertain


@dataclass(frozen=True)
class Target:
    installation_id: int
    repository_id: int
    full_name: str
    number: int


class ChangedFile(BaseModel):
    filename: str = Field(min_length=1, max_length=1024)
    patch: str | None = None


def added_lines(patch: str) -> set[int]:
    lines, current = set(), None
    for line in patch.splitlines():
        match = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", line)
        if match:
            current = int(match[1])
        elif current is not None and line.startswith("+"):
            lines.add(current)
            current += 1
        elif current is not None and line.startswith(" "):
            current += 1
    return lines


def marker(review_id: str, finding_id: str) -> str:
    return f"<!-- codesentinel:{review_id}:{finding_id} -->"


def comment_body(review_id: str, finding: ReviewFinding, provider_mode: str) -> str:
    text = re.sub(r"([\\`*_{}\[\]()#+.!<>|:/-])", r"\\\1", finding.message)
    label = "Mock reviewer (synthetic finding)" if provider_mode == "mock" else "Local AI reviewer"
    body = f"**CodeSentinel — {label}**\n\n{text}"
    if finding.suggestion:
        body += "\n\nSuggested change:\n\n" + "\n".join(
            "    " + line for line in finding.suggestion.splitlines()
        )
    return body + "\n\n" + marker(review_id, finding.id)


class InstallationAPI:
    def __init__(self, settings, *, transport=None, private_key=None):
        self.settings = settings
        try:
            self.private_key = private_key or settings.github_private_key_file.read_bytes()
        except (OSError, AttributeError):
            raise RuntimeError("The configured App private key could not be loaded.") from None
        self.client = httpx.Client(
            timeout=10, follow_redirects=False, trust_env=False, transport=transport
        )

    def close(self):
        self.client.close()

    def _json(self, method, path, token, *, expected=200, data=None, params=None, mutation=False):
        headers = {
            "Authorization": "Bearer " + token,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2026-03-10",
        }
        try:
            with self.client.stream(
                method, "https://api.github.com" + path, headers=headers, json=data, params=params
            ) as response:
                if response.status_code != expected:
                    raise IntegrationError(
                        "github_request_failed",
                        retryable=response.status_code >= 500 or response.status_code == 429,
                        uncertain=mutation and response.status_code >= 500,
                    )
                content = bytearray()
                for chunk in response.iter_bytes():
                    content.extend(chunk)
                    if len(content) > 1_000_000:
                        raise IntegrationError("github_response_too_large", uncertain=mutation)
                try:
                    result = json.loads(content)
                except ValueError:
                    raise IntegrationError("github_invalid_response", uncertain=mutation) from None
                return result, 'rel="next"' in response.headers.get("link", "")
        except httpx.HTTPError:
            raise IntegrationError(
                "github_unavailable", retryable=True, uncertain=mutation
            ) from None

    def token(self, target: Target, *, write=False):
        try:
            encoded = jwt.encode(
                {"iat": now() - 60, "exp": now() + 540, "iss": str(self.settings.github_app_id)},
                self.private_key,
                algorithm="RS256",
            )
        except (jwt.PyJWTError, ValueError, TypeError):
            raise IntegrationError("github_app_key_invalid") from None
        result, _ = self._json(
            "POST",
            f"/app/installations/{target.installation_id}/access_tokens",
            encoded,
            expected=201,
            data={
                "repository_ids": [target.repository_id],
                "permissions": {"contents": "read", "pull_requests": "write" if write else "read"},
            },
        )
        if (
            not isinstance(result, dict)
            or not isinstance(result.get("token"), str)
            or not result["token"]
        ):
            raise IntegrationError("github_token_invalid")
        return result["token"]

    def pull(self, target: Target, token: str):
        data, _ = self._json("GET", f"/repos/{target.full_name}/pulls/{target.number}", token)
        return GitHubPull.model_validate(data)

    def files(self, target: Target, token: str):
        data, more = self._json(
            "GET",
            f"/repos/{target.full_name}/pulls/{target.number}/files",
            token,
            params={"per_page": self.settings.max_review_files + 1, "page": 1},
        )
        if not isinstance(data, list) or more or len(data) > self.settings.max_review_files:
            raise IntegrationError("review_file_limit")
        files = [ChangedFile.model_validate(item) for item in data]
        for item in data:
            patch = item.get("patch")
            if not isinstance(patch, str) or any(
                not isinstance(item.get(key), int)
                or item[key] != sum(line.startswith(prefix) for line in patch.splitlines())
                for key, prefix in (("additions", "+"), ("deletions", "-"))
            ):
                raise IntegrationError("review_diff_unavailable")
        if any(item.patch is None or "\x00" in item.filename for item in files):
            raise IntegrationError("review_diff_unavailable")
        if sum(len(item.patch) for item in files) > self.settings.max_diff_characters:
            raise IntegrationError("review_diff_limit")
        return files

    def publish(
        self, target: Target, token: str, review_id: str, sha: str, findings, provider_mode
    ):
        data, _ = self._json(
            "POST",
            f"/repos/{target.full_name}/pulls/{target.number}/reviews",
            token,
            expected=201,
            mutation=True,
            data={
                "commit_id": sha,
                "event": "COMMENT",
                "body": "Explicitly approved CodeSentinel findings.",
                "comments": [
                    {
                        "path": item.path,
                        "line": item.line,
                        "side": "RIGHT",
                        "body": comment_body(review_id, item, provider_mode),
                    }
                    for item in findings
                ],
            },
        )
        if not isinstance(data, dict) or not isinstance(data.get("id"), int) or data["id"] <= 0:
            raise IntegrationError("github_publication_unconfirmed", uncertain=True)
        return data["id"]

    def reconcile(self, target: Target, token: str, review_id: str, sha: str, findings):
        found = {}
        for page in range(1, 6):
            data, more = self._json(
                "GET",
                f"/repos/{target.full_name}/pulls/{target.number}/comments",
                token,
                params={"per_page": 100, "page": page, "sort": "created", "direction": "desc"},
            )
            if not isinstance(data, list):
                raise IntegrationError("github_invalid_response")
            for comment in data:
                if (
                    not isinstance(comment, dict)
                    or not isinstance(comment.get("id"), int)
                    or comment["id"] <= 0
                ):
                    continue
                user = comment.get("user") or {}
                app = comment.get("performed_via_github_app")
                if not isinstance(user, dict) or (app and not isinstance(app, dict)):
                    continue
                if (
                    user.get("type") != "Bot"
                    or user.get("login") != self.settings.github_app_slug + "[bot]"
                ):
                    continue
                if app and app.get("id") != self.settings.github_app_id:
                    continue
                for finding in findings:
                    if (
                        isinstance(comment.get("body"), str)
                        and marker(review_id, finding.id) in comment.get("body", "")
                        and comment.get("path") == finding.path
                        and comment.get("original_commit_id", comment.get("commit_id")) == sha
                        and comment.get("original_line", comment.get("line")) == finding.line
                    ):
                        found[finding.id] = comment.get("id")
            if not more:
                break
        return found
