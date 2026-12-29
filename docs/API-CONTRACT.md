# API agreement — draft, not implemented

Agree on this document before frontend/backend coding. Use `/api/v1` as the proposed prefix.

| Proposed route | Purpose |
| --- | --- |
| `GET /repositories` | Repositories accessible to the signed-in user |
| `GET /prs/{id}/status` | Latest review job status for an internal PR ID |
| `GET /prs/{id}/results` | Persisted review findings and summary |

Proposed review states: pending, in_progress, completed, failed. Define pagination, identifiers, timestamps, error envelope, authorization and retry behavior together. Define the explicit approval/publication endpoint before enabling comment writes. OAuth, session, installation and webhook routes remain to be designed.

This file describes intentions only. Do not assume endpoints or shared types exist.
