"""The Bot Key check that guards every Bot endpoint.

OpenBot sends whatever is in a Bot's **Key** field as the `Authorization` header. People enter
either `Bearer <key>` or the bare key, so both are accepted. The comparison is constant-time.

Only a request that passes this check reaches the agent. That matters because the agent runs with
`manage_system_prompt="client"`: the caller's system messages become instructions, so an
unauthenticated caller must never get that far.
"""

from __future__ import annotations

import hmac

from fastapi import HTTPException, Request, status


def key_matches(authorization: str | None, expected: str) -> bool:
    if not authorization or not expected:
        return False
    offered = authorization.strip()
    scheme, _, rest = offered.partition(" ")
    if scheme.lower() == "bearer" and rest:
        offered = rest.strip()
    return hmac.compare_digest(offered.encode(), expected.encode())


def require_key(request: Request, expected: str) -> None:
    """Raise 401 unless the request carries the Bot Key."""
    if not key_matches(request.headers.get("authorization"), expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing key",
            headers={"WWW-Authenticate": "Bearer"},
        )
