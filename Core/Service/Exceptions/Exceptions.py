class AppException(Exception):
    """Base class for all exceptions in the application.

    Every subclass sets its own `code` (a machine-readable string) and
    `status_code` (the HTTP status). Both can be overridden per raise.
    """
    code: str = "internal_error"
    status_code: int = 500
    default_message: str = "Internal server error"

    def __init__(
        self,
        message: str | None = None,
        *,
        code: str | None = None,
        status_code: int | None = None,
        details=None,
    ):
        self.message = message or self.default_message
        super().__init__(self.message)
        if code is not None:
            self.code = code
        if status_code is not None:
            self.status_code = status_code
        self.details = details


class ValueMissingException(AppException):
    """Raised when a required value is missing."""
    code = "value_missing"
    status_code = 400
    default_message = "Required value is missing"


class UniqueValueException(AppException):
    """Raised when a unique value constraint is violated."""
    code = "unique_violation"
    status_code = 409
    default_message = "Unique value constraint violated"


class ValueNotFoundException(AppException):
    """Raised when a value is not found."""
    code = "not_found"
    status_code = 404
    default_message = "Value not found"


class UnauthorizedException(AppException):
    """Raised when a request is not authenticated (e.g. wrong username or password)."""
    code = "unauthorized"
    status_code = 401
    default_message = "Invalid credentials"


class ValidationException(AppException):
    """Raised when a request fails validation."""
    code = "validation_error"
    status_code = 422
    default_message = "Validation error"

class TaskLimitExceededException(AppException):
    """Raised when physical limit is reached preventing action."""
    code = "too_many_requests"
    status_code = 429
    default_message = "Exceeded allowed task limit error"


def format_errors(errors) -> list[dict]:
    """Turn pydantic's error list into [{"field", "message"}] for API responses."""
    return [
        {"field": ".".join(str(p) for p in e["loc"]), "message": e["msg"]}
        for e in errors
    ]


def handle_app_exception(exc: AppException) -> dict:
    """Build the JSON error body for an AppException."""
    return {
        "error": {
            "code": exc.code,
            "message": exc.message,
            "details": exc.details,
        }
    }


# Expected client errors the app already handles on purpose (bad input, duplicates,
# missing rows, failed login). They are not logged; every other AppException is.
HANDLED_EXCEPTIONS: tuple[type[AppException], ...] = (
    ValueMissingException,
    UniqueValueException,
    ValueNotFoundException,
    UnauthorizedException,
    ValidationException,
)


def should_log(exc: AppException) -> bool:
    """True for an AppException that is not one of the expected, handled kinds."""
    return not isinstance(exc, HANDLED_EXCEPTIONS)
