"""Structured errors, RFC 9457.

The predecessor to this app interpolated exception text straight into HTML and
into redirect URLs (vault-intake/app.py:303, :507, :537, :558) - a reflected
XSS sink held shut only by binding to loopback.  atelier emits JSON and nothing
else, and every string that came from a subprocess or a third party passes
through sanitize_error() first.
"""

import re

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException

CONTENT_TYPE = "application/problem+json"

# Same shapes the pre-commit hook blocks, plus what shows up in API replies.
_REDACT = re.compile(
    r"(BEGIN [A-Z ]*PRIVATE KEY[\s\S]*?END [A-Z ]*PRIVATE KEY)"
    r"|(ghp_[A-Za-z0-9]{20,})"
    r"|(github_pat_[A-Za-z0-9_]{20,})"
    r"|(glpat-[A-Za-z0-9_-]{20,})"
    r"|(AKIA[0-9A-Z]{16})"
    r"|(xox[baprs]-[A-Za-z0-9-]{10,})"
    r"|(Bearer\s+[A-Za-z0-9._~+/-]{20,})"
    r"|(sk-[A-Za-z0-9]{32,})"
)

MAX_DETAIL = 300


def sanitize_error(text: str, *, limit: int = MAX_DETAIL) -> str:
    """Redact credential shapes and truncate.

    Called on anything that will reach a browser, a log line, or an LLM.  The
    truncation matters as much as the redaction: a Rust backtrace or a stack
    dump in an error field is how a secret leaks out sideways.
    """
    if not text:
        return ""
    return _REDACT.sub("[redacted]", text)[:limit]


class ProblemDetail(BaseModel):
    """RFC 9457 body, plus `code` - the stable key the UI translates from.

    `detail` is developer-facing English and is never shown to a user; the
    frontend renders t("errors." + code) instead.
    """

    type: str = "about:blank"
    title: str
    status: int
    code: str
    detail: str | None = None
    instance: str | None = None
    fields: dict[str, str] | None = None


class AppError(Exception):
    """Anything this app raises on purpose."""

    status = 400
    code = "bad_request"
    title = "Bad Request"

    def __init__(
        self,
        detail: str | None = None,
        *,
        code: str | None = None,
        status: int | None = None,
        fields: dict[str, str] | None = None,
    ) -> None:
        super().__init__(detail or self.code)
        self.detail = detail
        self.fields = fields
        if code:
            self.code = code
        if status:
            self.status = status


class NotFound(AppError):
    status, code, title = 404, "not_found", "Not Found"


class Forbidden(AppError):
    status, code, title = 403, "forbidden", "Forbidden"


class Unauthorized(AppError):
    status, code, title = 401, "unauthorized", "Unauthorized"


class Conflict(AppError):
    status, code, title = 409, "conflict", "Conflict"


class UnlockRequired(AppError):
    """428: the caller must unlock a vault before this can proceed.

    The universal signal.  Any endpoint may raise it, and the frontend's HTTP
    layer turns it into one passphrase dialog and one retry - so a mutation
    becomes unlock-gated without its calling code knowing anything about it.
    """

    status, code, title = 428, "unlock_required", "Precondition Required"

    def __init__(self, instance_id: str, *, purpose: str = "", detail: str | None = None):
        super().__init__(detail or "This action needs an unlocked vault.")
        self.prompt = {"vault_instance_id": instance_id, "purpose": purpose}


def _problem(p: ProblemDetail) -> JSONResponse:
    return JSONResponse(
        status_code=p.status,
        content=p.model_dump(exclude_none=True),
        media_type=CONTENT_TYPE,
    )


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def _app_error(request: Request, exc: AppError) -> JSONResponse:
        body = ProblemDetail(
            title=exc.title,
            status=exc.status,
            code=exc.code,
            detail=sanitize_error(exc.detail or ""),
            instance=str(request.url.path),
            fields=exc.fields,
        ).model_dump(exclude_none=True)
        if isinstance(exc, UnlockRequired):
            body["prompt"] = exc.prompt
        return JSONResponse(status_code=exc.status, content=body, media_type=CONTENT_TYPE)

    @app.exception_handler(StarletteHTTPException)
    async def _http_error(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        return _problem(
            ProblemDetail(
                title=str(exc.detail or "Error"),
                status=exc.status_code,
                code=f"http_{exc.status_code}",
                instance=str(request.url.path),
            )
        )

    @app.exception_handler(RequestValidationError)
    async def _validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        fields = {
            ".".join(str(p) for p in err.get("loc", ())[1:]): err.get("type", "invalid")
            for err in exc.errors()
        }
        return _problem(
            ProblemDetail(
                title="Unprocessable Entity",
                status=422,
                code="validation_failed",
                instance=str(request.url.path),
                fields=fields or None,
            )
        )
