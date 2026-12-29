from fastapi import Request
from fastapi.responses import JSONResponse


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str, retry_after: str | None = None):
        self.status, self.code, self.message = status, code, message
        self.retry_after = retry_after


def api_error_handler(_request: Request, error: ApiError) -> JSONResponse:
    headers = {"Cache-Control": "no-store"}
    if error.retry_after:
        headers["Retry-After"] = error.retry_after
    return JSONResponse(
        {"error": {"code": error.code, "message": error.message}},
        status_code=error.status,
        headers=headers,
    )
