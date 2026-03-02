import hashlib

from fastapi import Header, HTTPException, status

from database import get_pool


def hash_api_key(api_key: str) -> str:
    """SHA-256 hash of the API key. Appropriate for high-entropy random keys."""
    return hashlib.sha256(api_key.encode()).hexdigest()


async def require_api_key(x_api_key: str = Header()) -> str:
    """
    FastAPI dependency that validates the x-api-key header against the DB.
    Returns the authenticated user's UUID on success.
    """
    key_hash = hash_api_key(x_api_key)
    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT id FROM users WHERE api_key_hash = $1 AND active = true",
            key_hash,
        )
    if not row:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )
    return str(row["id"])
