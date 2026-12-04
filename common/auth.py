"""
common/auth.py - signing and verifying the JWTs used by the support desk.

The FastAPI backend signs a token at login. The MCP server verifies the exact
same token on every request, so the caller's identity (id, role, scopes) is
carried end-to-end without a privileged service account.

Claims used by the application:
    sub    - the user id, as a string (JWT spec requires a string)
    name   - display name
    email  - email address
    role   - learner | support | admin
    scope  - space-separated permission list ("faq:read tickets:read")
    iss    - token issuer (our backend)
    aud    - intended audience (our MCP server)
    iat    - issued-at timestamp
    exp    - expiry timestamp
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

import jwt

from common.config import (
    JWT_ALGORITHM,
    JWT_AUDIENCE,
    JWT_EXPIRY_MINUTES,
    JWT_ISSUER,
    JWT_SECRET,
)

# Small clock-skew allowance so a token does not fail if the two processes'
# clocks drift by a second or two.
_JWT_LEEWAY_SECONDS = 10


def create_token(user: dict[str, Any]) -> str:
    """Build and sign a JWT for a user dict (as returned by ``User.to_dict()``).

    ``user["scopes"]`` may be a list or a space-separated string.
    """
    scopes = user.get("scopes", [])
    if isinstance(scopes, str):
        scope_claim = scopes
    else:
        scope_claim = " ".join(scopes)

    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user["id"]),
        "name": user["name"],
        "email": user["email"],
        "role": user["role"],
        "scope": scope_claim,
        "iss": JWT_ISSUER,
        "aud": JWT_AUDIENCE,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=JWT_EXPIRY_MINUTES)).timestamp()),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> dict[str, Any]:
    """Verify a JWT and return its claims.

    Raises ``jwt.PyJWTError`` (or a subclass) when the signature, expiry,
    issuer, audience or a required claim is invalid.
    """
    return jwt.decode(
        token,
        JWT_SECRET,
        algorithms=[JWT_ALGORITHM],
        issuer=JWT_ISSUER,
        audience=JWT_AUDIENCE,
        leeway=_JWT_LEEWAY_SECONDS,
        options={
            "require": ["sub", "name", "email", "role", "scope", "iss", "aud", "iat", "exp"],
        },
    )
