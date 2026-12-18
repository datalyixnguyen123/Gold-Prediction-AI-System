
import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWK, PyJWKClient, PyJWKClientConnectionError, PyJWKClientError

from goldai.config import get_settings

logger = logging.getLogger(__name__)
_bearer = HTTPBearer(auto_error=False)

ALLOWED_OIDC_ALGORITHMS = frozenset({"RS256", "ES256"})
JWKS_REFRESH_COOLDOWN_SECONDS = 30.0

@dataclass(frozen=True)
class Actor:
    """Identity extracted from a verified access token."""
    subject: str
    roles: frozenset[str]
    token_id: str | None = None

class RateLimitedJWKClient(PyJWKClient):
    def __init__(self, uri: str, refresh_cooldown: float = JWKS_REFRESH_COOLDOWN_SECONDS, **kwargs: Any) -> None:
        super().__init__(uri, **kwargs)
        self._refresh_cooldown = refresh_cooldown
        self._last_refresh_ts = 0.0
        self._lock = threading.Lock()

    def get_jwk_set(self, refresh: bool = False) -> Any:
        if refresh:
            with self._lock:
                now = time.monotonic()
                if now - self._last_refresh_ts < self._refresh_cooldown:
                    return super().get_jwk_set(refresh=False)
                self._last_refresh_ts = now
        return super().get_jwk_set(refresh=refresh)

    def get_signing_key(self, kid: str) -> PyJWK:
        with self._lock:
            if self._last_refresh_ts == 0.0:
                self._last_refresh_ts = time.monotonic()
        return super().get_signing_key(kid)


def _nested_claim(claims: dict[str, Any], path: str) -> Any:
    if not path or not path.strip():
        return None
    value: Any = claims
    for part in path.split("."):
        if not isinstance(value, dict):
            return None
        value = value.get(part)
    return value


@lru_cache(maxsize=4)
def _jwks_client(url: str) -> RateLimitedJWKClient:
    return RateLimitedJWKClient(
        url,
        refresh_cooldown=JWKS_REFRESH_COOLDOWN_SECONDS,
        cache_keys=False,
        cache_jwk_set=True,
        lifespan=300,
        timeout=5,
    )


def get_current_actor(credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),) -> Actor:
    settings = get_settings()
    if not (settings.oidc_issuer and settings.oidc_audience and settings.oidc_jwks_url):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="external authentication is not configured",
        )

    if credentials is None or credentials.scheme.lower() != "bearer" or not credentials.credentials.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="bearer token required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    algorithms = [
        algorithm.strip()
        for algorithm in settings.oidc_algorithms.split(",")
        if algorithm.strip()
    ]
    if (not algorithms or len(algorithms) != len(set(algorithms)) or not set(algorithms).issubset(ALLOWED_OIDC_ALGORITHMS)):
        logger.error("invalid OIDC signing algorithm configuration!")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="authentication service is misconfigured",
        )

    clock_skew = settings.oidc_clock_skew_seconds
    if (isinstance(clock_skew, bool) or not isinstance(clock_skew, (int, float)) or not 0 <= clock_skew <= 60):
        logger.error("invalid OIDC clock skew configuration!")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="authentication service is misconfigured",
        )

    # Resolve signing key
    try:
        signing_key = _jwks_client(settings.oidc_jwks_url).get_signing_key_from_jwt(credentials.credentials)
    except PyJWKClientConnectionError:
        logger.exception("JWKS connection failed")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="authentication service unavailable",
        )
    except PyJWKClientError:
        logger.debug("token signing key rejected")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception:
        logger.exception("unexpected error resolving signing key")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="authentication service unavailable",
        )

    # Verify JWT signature and standard claims
    try:
        claims = jwt.decode(
            credentials.credentials,
            signing_key.key,
            algorithms=algorithms,
            audience=settings.oidc_audience,
            issuer=settings.oidc_issuer,
            options={"require": ["exp", "iat", "sub", "iss", "aud"]},
            leeway=clock_skew,
        )
    except jwt.PyJWTError as exc:
        logger.debug("token rejected: %s", type(exc).__name__)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    # Reject ID tokens or non-access tokens when token_use is present
    token_use = claims.get("token_use")
    if token_use is not None and token_use != "access":
        logger.debug("token rejected: unexpected token_use!")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Validate authorized party when configured
    if settings.oidc_azp_claim and settings.oidc_expected_azp:
        azp = claims.get(settings.oidc_azp_claim)
        if azp != settings.oidc_expected_azp:
            logger.warning("token rejected: unexpected authorized party!")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="invalid or expired access token",
                headers={"WWW-Authenticate": "Bearer"},
            )

    # Validate standard OIDC subject claim
    subject = claims.get(settings.oidc_subject_claim)
    if not isinstance(subject, str) or not subject.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="token has no valid subject",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extract roles from the configured claim path
    raw_roles = _nested_claim(claims, settings.oidc_roles_claim)
    roles: set[str] = set()
    if isinstance(raw_roles, str):
        role = raw_roles.strip()
        if role:
            roles.add(role)
    elif isinstance(raw_roles, list):
        for item in raw_roles:
            if isinstance(item, str):
                role = item.strip()
                if role:
                    roles.add(role)
            else:
                logger.warning("ignoring non-string role claim entry: %s", type(item).__name__)
    elif raw_roles is not None:
        logger.warning("unexpected role claim shape: %s", type(raw_roles).__name__)

    jti = claims.get("jti")
    if not isinstance(jti, str) or not jti.strip():
        jti = None

    return Actor(subject=subject.strip(), roles=frozenset(roles), token_id=jti)


def require_roles(*required_roles: str) -> Callable[[Actor], Actor]:
    """Dependency that enforces that the actor holds at least one of the required roles. Returns the Actor only — which role is recorded
    against a write is resolved separately, by add_audit()'s target_type."""
    
    normalized_roles = frozenset(role.strip() for role in required_roles if role and role.strip())
    if not normalized_roles:
        raise ValueError("require_roles() requires at least one non-empty role name!")

    def dependency(actor: Actor = Depends(get_current_actor)) -> Actor:
        if not actor.roles.intersection(required_roles):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="insufficient role")
        
        return actor

    return dependency