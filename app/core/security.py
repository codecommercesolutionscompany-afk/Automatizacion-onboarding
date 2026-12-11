from hmac import compare_digest

from fastapi import Header, HTTPException

from app.core.config import settings


def validate_shared_secret(expected: str | None, supplied: str | None, minimum_bytes: int = 1) -> None:
    """Fail closed when the service is not configured or authentication fails."""
    if not expected or not expected.strip() or len(expected.encode("utf-8")) < minimum_bytes:
        raise HTTPException(status_code=503, detail="Service unavailable")
    if not supplied or not compare_digest(expected.encode("utf-8"), supplied.encode("utf-8")):
        raise HTTPException(status_code=401, detail="Unauthorized")


def require_onboarding_secret(x_onboarding_secret: str | None = Header(default=None, alias="X-Onboarding-Secret")) -> None:
    validate_shared_secret(settings.onboarding_api_secret, x_onboarding_secret, minimum_bytes=32)
