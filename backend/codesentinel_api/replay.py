import argparse
import hashlib
import hmac
import json
from uuid import uuid4

import httpx2 as httpx

from codesentinel_api.config import Settings
from codesentinel_api.github import GitHubRepository, Head


def replay(
    config, *, repository_id, repository, installation_id, number, sha, sender_id, transport=None
):
    if not config.pipeline_enabled or repository_id not in config.review_repository_ids:
        raise ValueError("Enable the pipeline and explicitly allow this test repository first.")
    GitHubRepository(id=repository_id, full_name=repository)
    Head(sha=sha)
    if min(installation_id, number, sender_id) <= 0:
        raise ValueError("Use positive GitHub identities.")
    body = json.dumps(
        {
            "action": "synchronize",
            "number": number,
            "repository": {"id": repository_id, "full_name": repository},
            "installation": {"id": installation_id},
            "sender": {"id": sender_id, "login": "local-replay"},
            "pull_request": {
                "number": number,
                "title": "Local signed replay",
                "state": "open",
                "head": {"sha": sha},
            },
        }
    ).encode()
    signature = hmac.new(
        config.webhook_secret.get_secret_value().encode(), body, hashlib.sha256
    ).hexdigest()
    with httpx.Client(
        timeout=10, trust_env=False, follow_redirects=False, transport=transport
    ) as client:
        response = client.post(
            config.backend_origin + "/api/v1/webhooks/github",
            content=body,
            headers={
                "X-GitHub-Delivery": str(uuid4()),
                "X-GitHub-Event": "pull_request",
                "X-Hub-Signature-256": "sha256=" + signature,
                "Content-Type": "application/json",
            },
        )
    if response.status_code != 202:
        raise RuntimeError(
            "The local API did not accept the replay; inspect its safe status response."
        )
    result = response.json()
    return {"accepted": result.get("accepted"), "review_id": result.get("review_id")}


def main():
    parser = argparse.ArgumentParser(
        description="Replay one signed event to the configured loopback API."
    )
    for name in ("repository-id", "installation-id", "number", "sender-id"):
        parser.add_argument("--" + name, type=int, required=True)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--sha", required=True)
    options = parser.parse_args()
    try:
        print(replay(Settings(), **vars(options)))
    except Exception:
        raise SystemExit(
            "Local replay failed; check configured identities, pipeline and API availability."
        ) from None


if __name__ == "__main__":
    main()
