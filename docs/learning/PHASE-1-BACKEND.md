# Phase 1 backend: learning walkthrough

Historical Phase 1 walkthrough: line numbers below describe the original Phase 1 delivery. Phase 2 extends config.py, main.py, dependency configuration and setup documentation; use [the Phase 2 walkthrough](PHASE-2-BACKEND.md) for those current changes.

This increment is Mudrika's backend foundation. It runs locally, returns typed synthetic data when explicitly enabled, and has tests. It does not sign anyone in, read GitHub, connect to PostgreSQL/Redis, process jobs or call AI. Shivendra's frontend files were not changed.

## First, understand the request flow

1. Uvicorn is the HTTP server: it listens on 127.0.0.1:8000 and imports `codesentinel_api.main:app`. The part before the colon is the module; the part after it is the Python object.
2. Importing main.py calls `create_app()`. That loads and validates settings, creates FastAPI, configures browser-origin rules, and registers routes.
3. A browser or client sends a GET request. FastAPI matches the path and invokes the corresponding Python function. A GET reads data; it does not create a review or post a comment.
4. The function constructs a Pydantic response model. Pydantic validates field types/constraints; FastAPI serializes the result as JSON and describes it in OpenAPI.
5. In demo mode, demo endpoints return fixed synthetic data with a mode header. The frontend can display it, but it must not claim a real review happened.
6. Tests use an in-process client to exercise the same application without opening a TCP port. Separate HTTP smoke checks verified the actual running Uvicorn server.

Python indentation groups statements. Blank lines separate related definitions. A closing `)`, `]` or `}` ends the corresponding call, list or dictionary; these repeated structural lines are included in the ranges below. A decorator beginning with `@` attaches behavior to the function immediately below it. A type annotation after `:` or `->` states the expected input/return type; Pydantic and FastAPI use the model annotations for validation and documentation.

## Dependency and tool configuration

File: [backend/pyproject.toml](../../backend/pyproject.toml).

| Lines | Meaning |
| --- | --- |
| 1 | Opens the standard project metadata table. |
| 2 | Gives the backend its package/project name. |
| 3 | Sets this foundation's version to 0.1.0. |
| 4 | Describes the project for people and tooling. |
| 5 | Supports Python 3.13 only for now, reducing version differences between contributors. |
| 6, 10 | Open/close the runtime dependency list. These packages are needed to run the API. |
| 7 | FastAPI provides routing, response validation integration and API documentation. The range permits compatible updates; uv.lock selects an exact version. |
| 8 | pydantic-settings reads typed configuration from environment variables and a dotenv file. |
| 9 | Uvicorn serves the FastAPI ASGI application over HTTP. |
| 12-13, 17 | Open the dependency-groups table and its development list, then close that list. These tools are for development/testing. |
| 14 | httpx2 supplies the HTTP client expected by the installed Starlette TestClient. The older httpx integration produced a deprecation warning, so this uses the supported transport. |
| 15 | pytest discovers tests, runs assertions and supplies fixtures. |
| 16 | Ruff checks Python code and formats it consistently. |
| 19-20 | Configure uv to run this repository as an application project, without building/installing it as a distributable package. Run commands from backend/ so the module is importable. |
| 22-24 | Configure pytest: discover tests under tests/ and add the backend working directory to its import path. |
| 26-28 | Configure Ruff for Python 3.13 and a 100-character preferred line length. |
| 30-31 | Enable error checks (E), undefined/unused-name checks (F), import ordering (I), modern Python syntax checks (UP), and bug-prone pattern checks (B). |

[backend/.python-version](../../backend/.python-version) contains one line, `3.13`, telling uv which Python minor version to use. It is not another Python installation.

[backend/uv.lock](../../backend/uv.lock) is generated, not hand-written application logic. Its initial version/revision identify the lock format; requires-python restricts supported interpreters. Each repeated package record contains a name, exact version, registry/source, dependency relationships and available distribution artifacts. Artifact URLs locate downloads; hashes check content integrity; sizes and upload timestamps describe the artifacts; wheel filenames identify compatible platforms/interpreters. Platform markers select applicable dependencies. The root project record mirrors the dependency groups from pyproject.toml. The `--locked` flag refuses to silently change this resolution during installation/run. The lockfile is intended to accompany the future reviewed commit.

## Configuration: fail early rather than start incorrectly

File: [backend/codesentinel_api/config.py](../../backend/codesentinel_api/config.py).

| Lines | Meaning |
| --- | --- |
| 1 | Imports Path to locate the backend's configuration file consistently. |
| 2 | Imports Literal to allow a small, named set of environment values. |
| 3 | Imports urlsplit to inspect an origin's scheme, host, port and remaining components. |
| 5 | Imports the decorator used to validate a setting. |
| 6 | Imports the settings base class and its configuration object. |
| 9 | Declares Settings as a typed, validated settings model. |
| 10, 16 | Begin/end the model's configuration object. |
| 11 | Gives all process-environment settings the CODESENTINEL_ prefix to avoid unrelated variables. |
| 12 | Resolves this source file, selects its backend parent directory, and appends .env. It does not depend on the shell's current directory. |
| 13 | Reads dotenv text as UTF-8. |
| 14 | Rejects unknown keys in backend/.env or explicit settings input, making configuration typos visible. Unrelated operating-system environment variables are not rejected. |
| 15 | Hides input values in normal validation-error text. This is defensive; Phase 1 needs no secrets. Never deliberately print settings containing secrets in later phases. |
| 18 | Accepts only development or test; defaults to development. This milestone deliberately does not pretend to support production settings. |
| 19 | Makes demo routes opt-in. Pydantic converts valid dotenv boolean strings such as true/false. |
| 20 | Sets the one browser origin permitted to read responses through CORS. |
| 22-24 | Attach a field validator, make it a class method, and define its string input/return value. `cls` represents the Settings class. |
| 25 | Break the origin into URL components. |
| 26 | Read its port, which also raises an error for malformed/out-of-range port syntax. |
| 27-28 | Start a rejection condition and reject non-HTTP(S) schemes. |
| 29 | Permit only the two supported loopback host spellings. Wildcards and external hosts fail. |
| 30-31 | Reject embedded username/password components. |
| 32 | Reject paths, including a trailing slash: a browser origin is scheme + host + optional port. |
| 33-34 | Reject query strings and fragments. |
| 35 | Require the original value to equal its scheme/origin reconstruction; this also rejects whitespace/control characters stripped by URL parsing. |
| 36-38 | Reject port zero, end the compound condition and raise a readable validation error for invalid origins. |
| 39-40 | Reject a dangling colon with no port number. |
| 41 | Return a valid origin unchanged for exact CORS matching. |

File: [backend/.env.example](../../backend/.env.example).

| Line | Meaning |
| --- | --- |
| 1 | Explains that the template is local-only and contains no credentials. |
| 2 | Selects the development environment. |
| 3 | Keeps synthetic routes disabled until you choose to enable them. |
| 4 | Permits the planned Vite development origin on port 5173. |

Copying the template to backend/.env makes a local, ignored settings file. A process environment variable overrides that file; the file overrides defaults. Nothing in Phase 1 reads the root Compose .env. Do not replace an existing local .env blindly.

## Response schemas: the shape of the JSON

File: [backend/codesentinel_api/schemas.py](../../backend/codesentinel_api/schemas.py).

| Lines | Meaning |
| --- | --- |
| 1 | Imports the datetime type for the review timestamp. |
| 2 | Imports Literal for allowed string values. |
| 4 | Imports Pydantic's model base and constrained-field helper. |
| 7 | Defines the health JSON model. |
| 8 | Gives a successful liveness response the fixed status ok. |
| 9 | Requires its mode to be development or demo. |
| 12 | Defines one repository item. |
| 13 | Stores an opaque internal ID as a string. Clients must not parse meaning from it. |
| 14 | Stores the repository display name, such as example/demo. |
| 17 | Defines the repository-list envelope. |
| 18 | Requires an array of validated repository objects. |
| 19 | Allows an opaque pagination cursor or None, which becomes JSON null. The fixed demo has no further page. |
| 22 | Defines one review's status. |
| 23 | Stores its opaque review ID. |
| 24 | Restricts the state vocabulary to the four draft values; the static demo only returns completed. |
| 25 | Validates a 40-character lowercase hexadecimal commit SHA using a regular expression. |
| 26 | Stores a datetime that serializes to an ISO timestamp. The demo supplies a UTC-aware value. |
| 29 | Defines a single finding. |
| 30 | Gives the finding an opaque ID. |
| 31 | Supports warning for this initial demo only. Broader severity values still need agreement. |
| 32 | Stores the source-file path as text; it is not opened or executed by this API. |
| 33 | Requires an integer line number of at least 1. |
| 34 | Stores the human-readable finding text. |
| 37 | Defines the results envelope. |
| 38 | Identifies which review produced these findings. |
| 39 | Identifies the reviewed commit with the same SHA constraint. |
| 40 | Requires an array of validated findings; a later real completed review may legitimately have an empty array. |

These models validate our outputs and generate API documentation. They do not authorize access or persist anything.

## Demo routes: fixed data, explicitly identified

File: [backend/codesentinel_api/demo.py](../../backend/codesentinel_api/demo.py).

| Lines | Meaning |
| --- | --- |
| 1 | Imports UTC and datetime to build a fixed timezone-aware timestamp. |
| 3 | Imports the route container, dependency helper, HTTP-error type and response object. |
| 5-11 | Open the schema import list; lines 6-10 import Finding, Repository, RepositoryPage, ReviewResults and ReviewStatus respectively; line 11 closes it. |
| 13 | Defines a mode header so clients can identify fake data, plus no-store to discourage caching it. |
| 14 | Defines one fixed synthetic review ID. |
| 15 | Repeats the letter a 40 times to form a valid-shaped but synthetic SHA. It does not identify a real fetched commit. |
| 18-19 | Define a helper accepting FastAPI's response, then copy the demo headers onto it. The return type None means it returns no data body. |
| 22-26 | Create the router, use /api/v1 as its prefix, group its operations under a synthetic-data docs label, and run the header helper as a dependency for every route. |
| 29-30 | Define a PR-ID check and compare the requested ID with the only supported synthetic PR. |
| 31-35 | Raise an HTTP error, set status 404, supply the precise detail message, attach demo headers, and close the exception call. It prevents an arbitrary PR ID receiving fake successful findings. |
| 38 | Register GET /repositories under the router prefix and specify its output model. |
| 39 | Define the repository-list handler and its return type. |
| 40 | Construct one repository and wrap it in a page. The cursor uses its default None. |
| 43-44 | Register the status GET path, capture pr_id from the URL and define the handler. |
| 45 | Validate that the caller requested the synthetic PR. |
| 46-51 | Construct status: line 47 uses the fixed review ID, 48 sets completed, 49 uses the fixed SHA, 50 sets the fixed UTC timestamp and 51 closes the call. It does not advance through job states. |
| 54-55 | Register and define the results GET handler for a URL PR ID. |
| 56 | Check the synthetic PR ID before returning results. |
| 57-59 | Start the results model, use the same fixed review ID and the same fixed commit SHA. |
| 60-61 | Open the findings list and construct its one Finding. |
| 62 | Set the synthetic finding ID. |
| 63 | Set the supported warning severity. |
| 64 | Set the example source path, not a local filesystem operation. |
| 65 | Set its example 1-based line number. |
| 66 | Supply the fixed suggestion text from the shared API example. |
| 67-69 | Close the Finding, findings list and results model. |

The default FastAPI error body uses `detail`; it is not yet a finalized shared error envelope. No write routes, authentication or simulated queue are added.

## Application assembly and browser access

File: [backend/codesentinel_api/main.py](../../backend/codesentinel_api/main.py).

| Lines | Meaning |
| --- | --- |
| 1 | Import the FastAPI application class. |
| 2 | Import CORS middleware, which adds browser-origin response handling. |
| 4 | Import our validated settings model. |
| 5 | Import the demo router under a descriptive local name. Importing it alone does not enable its routes. |
| 6 | Import the health response model. |
| 9 | Define an application factory accepting optional settings; it returns a FastAPI instance. Tests can supply isolated settings. |
| 10 | Use the supplied settings, or load them if none were supplied. Bad settings fail before the server can claim readiness. |
| 11-15 | Build FastAPI: set the documentation title, version and an explicit local/synthetic description, then close the call. |
| 16-17 | Attach CORS middleware to incoming requests/responses. |
| 18 | Permit exactly the configured frontend origin. http://localhost and http://127.0.0.1 are different browser origins. |
| 19 | Disable credentialed browser access for now; later cookie authentication needs an agreed policy. |
| 20 | Permit GET in cross-origin browser preflights. OPTIONS preflights are handled by the middleware itself. |
| 21 | Allow the Accept header; CORS middleware also handles its standard safelisted headers. |
| 22 | Allow browser JavaScript to inspect the custom demo header. |
| 23 | Close middleware configuration. CORS is not server authorization: direct HTTP clients can still request public demo data. |
| 25 | Register the health GET path with a validated response and a documentation group. |
| 26 | Define the nested handler; it captures this app instance's config. |
| 27 | Return status ok with demo/development mode based on the setting. No database or queue check happens here. |
| 29-30 | Register the demo router only when explicitly enabled; otherwise the routes are absent, including from OpenAPI. |
| 32 | Return the configured application to the caller. |
| 35 | Construct the module-level app that Uvicorn imports. |

[backend/codesentinel_api/__init__.py](../../backend/codesentinel_api/__init__.py) has a single module docstring describing the Python package. It contains no startup side effects.

## Tests: how the behavior is checked

File: [backend/tests/conftest.py](../../backend/tests/conftest.py).

| Lines | Meaning |
| --- | --- |
| 1-2 | Import pytest's fixture system and FastAPI's in-process HTTP client, respectively. |
| 4-5 | Import Settings and the application factory. |
| 8-9 | Mark and define a reusable demo_client fixture, which pytest injects into requesting tests. |
| 10 | Construct test settings, skip reading backend/.env, and enable demo explicitly. |
| 11 | Create a client in a context manager so application lifecycle and cleanup are handled. |
| 12 | Yield the client to the test, then resume cleanup after the test returns. |

File: [backend/tests/test_api.py](../../backend/tests/test_api.py).

| Lines | Meaning |
| --- | --- |
| 1-5 | Import pytest, TestClient, Settings and create_app; blank line 3 separates third-party and local imports. |
| 8-10 | Define the default-mode test, explicitly disable demo, and open a test client. |
| 11 | Assert the exact health body and development mode. |
| 12 | Assert demo repository access is absent by default. |
| 13-14 | Read OpenAPI and assert health is its only application path. This also guards against accidentally enabling demo routes in documentation. |
| 17-19 | Define the repository test, make a GET and check success status. |
| 20-23 | Compare the complete body, including repository ID/name and null next_cursor, with the agreed example shape. |
| 24-25 | Check the demo label and no-store cache policy. |
| 28-30 | Define the review-consistency test and request both status and results. |
| 31 | Require successful responses from both routes. |
| 32-33 | Decode each JSON body for assertions. |
| 34 | Check that immediately available fixed findings correspond to completed status. |
| 35 | Require matching review IDs across the two responses. |
| 36 | Require matching synthetic commit SHAs. |
| 37 | Check the fixed UTC timestamp serialization. |
| 38-46 | Compare the exact one-finding list: lines 40-44 assert ID, severity, path, line and message in order; surrounding brackets form the list/dictionary. |
| 47-49 | Require demo headers on both responses and demo mode in health. |
| 52-54 | Parameterize over status/results, define the unknown-PR test and call the selected endpoint with an unsupported ID. |
| 55-57 | Require 404, the precise error detail and the demo header even on that error. |
| 60-61 | Define the CORS test and request data using the configured Origin header. |
| 62 | Require an exact allow-origin response. |
| 63 | Confirm the custom demo header is readable by browser JavaScript. |
| 64 | Confirm cookie credentials have not been enabled. |
| 65-68 | Request using an unrelated external origin, close the request and assert that no allow-origin response authorizes browser access. |
| 71-72 | Parameterize browser preflight tests: GET should pass; POST should be rejected. |
| 73-79 | Send OPTIONS to the repository route; specify the frontend origin and requested method, then close the header dictionary and call. |
| 80 | Check the expected preflight status for each case. |
| 83-84 | Define the read-only test and assert a real POST attempt returns method-not-allowed. |
| 85-87 | Inspect OpenAPI, require four application paths and require that every operation is GET. |

File: [backend/tests/test_config.py](../../backend/tests/test_config.py).

| Lines | Meaning |
| --- | --- |
| 1-4 | Import pytest, Pydantic's validation error and Settings. |
| 7-9 | Define the defaults test, loop through our three setting names and temporarily remove their process overrides without failing when absent. pytest's monkeypatch restores the environment afterward. |
| 10-12 | Load defaults without a dotenv file; assert demo is false and the origin is the planned frontend URL. |
| 15-17 | Define the precedence test and clear existing overrides for its duration. |
| 18 | Choose an isolated temporary dotenv path. |
| 19 | Write one true demo setting in UTF-8; the newline ends that dotenv entry. |
| 20 | Verify that file configuration is loaded. |
| 21-22 | Set a false process override, then verify it takes precedence over the true file entry. |
| 25-27 | Parameterize a negative configuration test over a list of origin strings. |
| 28 | Test wildcard rejection. |
| 29 | Test external-host rejection. |
| 30-31 | Test trailing-slash and nonempty-path rejection respectively. |
| 32-33 | Test query and fragment rejection respectively. |
| 34 | Test embedded-credential rejection; these are synthetic invalid example values. |
| 35 | Test non-HTTP(S) rejection. |
| 36 | Test an out-of-range port. |
| 37 | Test a dangling port separator. |
| 38 | Test port zero. |
| 39 | Test a newline/control character. |
| 40-44 | Close parameterization, define the test and require a ValidationError for each invalid input. |
| 47-49 | Verify a deliberately configured alternative loopback origin/port is accepted and preserved. |
| 52-54 | Supply two invalid settings dictionaries: an unparseable boolean and unsupported production environment. |
| 55-57 | Define the test, expect ValidationError and expand each dictionary with **values into Settings arguments. |

The 26 executed cases include parameterized variants. These are behavior checks, not a claim of production security coverage. PostgreSQL, Redis, browser UI integration and real GitHub/AI behavior are outside this increment.

## Documentation and working-agreement changes

- AGENTS.md now records Mudrika's explicit instruction to ask before opening a PR and the current Phase 1 backend scope. The local feature branch does not imply approval to publish or to implement other phases.
- The root README now points to the runnable backend and accurately calls Phase 1 incomplete until frontend integration is verified. Docker remains infrastructure for later phases rather than a requirement to inspect this increment.
- backend/README.md replaces the placeholder with installation, startup/shutdown, demo enablement, settings, URLs, checks and limitations.
- API-CONTRACT.md keeps the shared contract in draft status and documents only Mudrika's approved local implementation proposal. It explicitly identifies the completed fixed review, headers, current 404 format and pending review by Shivendra.
- The backend phase report records actual validation, demo steps and pending work. It does not mark the integrated phase complete.

For framework background, see the official [FastAPI first steps](https://fastapi.tiangolo.com/tutorial/first-steps/), [CORS guide](https://fastapi.tiangolo.com/tutorial/cors/) and [uv project guide](https://docs.astral.sh/uv/guides/projects/).
