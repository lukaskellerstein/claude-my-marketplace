"""Errors carry a code; the web UI turns the code into Czech or English."""
from fastapi import HTTPException


class AppError(HTTPException):
    def __init__(self, code: str, http_status: int = 409, /, **params):
        super().__init__(status_code=http_status, detail={"code": code, "params": params})
        self.code = code
        self.params = params


def not_found(what: str = "item") -> AppError:
    return AppError("not_found", 404, what=what)


def forbidden() -> AppError:
    return AppError("forbidden", 403)
