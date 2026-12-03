import secrets

from fastapi import Depends, Header, HTTPException, Request
from pymongo.database import Database
from starlette import status

from app.core.rate_limit import InMemoryRateLimiter
from app.database.session import get_db
from app.repositories.contact_repository import ContactRequestRepository
from app.services.contact_service import ContactService
from app.services.email_service import SmtpEmailService
from app.services.turnstile_service import CloudflareTurnstileService, TurnstileService

from app.core.config import get_settings  # 👈 SOLO IMPORT, NO EXEC

contact_rate_limiter = None  # 👈 se inicializa lazy


def _get_rate_limiter():
    global contact_rate_limiter
    if contact_rate_limiter is None:
        settings = get_settings()
        contact_rate_limiter = InMemoryRateLimiter(
            max_requests=settings.contact_rate_limit_requests,
            window_seconds=settings.contact_rate_limit_window_seconds,
        )
    return contact_rate_limiter


def get_contact_service(db: Database = Depends(get_db)) -> ContactService:
    repository = ContactRequestRepository(db=db)
    email_service = SmtpEmailService()
    return ContactService(repository=repository, email_service=email_service)


def get_turnstile_service() -> TurnstileService:
    return CloudflareTurnstileService()


def get_client_ip(request: Request) -> str:
    cf_ip = request.headers.get("CF-Connecting-IP")
    if cf_ip:
        return cf_ip

    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()

    if request.client and request.client.host:
        return request.client.host

    return "unknown"


def enforce_contact_rate_limit(client_ip: str = Depends(get_client_ip)) -> None:
    limiter = _get_rate_limiter()

    if not limiter.is_allowed(client_ip):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests.",
        )

def require_admin_key(x_admin_key: str | None = Header(default=None)) -> None:
    """Solo deja pasar si el encabezado X-Admin-Key coincide con ADMIN_API_KEY."""
    expected = get_settings().admin_api_key
    if not expected:
        # Sin clave configurada, la consulta de leads no existe para nadie.
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not Found")
    if not x_admin_key or not secrets.compare_digest(x_admin_key, expected):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
