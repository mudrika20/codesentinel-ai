import base64

from codesentinel_api.errors import ApiError

PAGE_SIZE = 30


def read_cursor(cursor: str | None, scope: str) -> int:
    if cursor is None:
        return 1
    try:
        if len(cursor) > 512:
            raise ValueError
        decoded = base64.b64decode(cursor, altchars=b"-_", validate=True).decode()
        prefix, page = decoded.rsplit("|", 1)
        if prefix != scope or not page.isdigit() or not 1 <= int(page) <= 1000:
            raise ValueError
        return int(page)
    except (ValueError, UnicodeError):
        raise ApiError(400, "invalid_cursor", "Restart pagination for this resource.") from None


def next_cursor(page: int, has_next: bool, scope: str) -> str | None:
    if not has_next:
        return None
    if page >= 1000:
        raise ApiError(400, "pagination_limit", "The local browsing page limit was reached.")
    return base64.urlsafe_b64encode(f"{scope}|{page + 1}".encode()).decode()
