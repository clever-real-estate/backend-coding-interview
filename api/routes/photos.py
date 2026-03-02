from datetime import datetime
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel

from auth import require_api_key
from database import get_pool

router = APIRouter(prefix="/photos", tags=["photos"])


# ── Pydantic models ───────────────────────────────────────────────────────────

class PhotoSrc(BaseModel):
    original: str
    large2x: str
    large: str
    medium: str
    small: str
    portrait: str
    landscape: str
    tiny: str


class Photo(BaseModel):
    id: int
    width: int
    height: int
    url: str
    photographer: str
    photographer_url: str
    photographer_id: int
    avg_color: Optional[str]
    src: PhotoSrc
    alt: str
    created_at: datetime
    updated_at: datetime


# ── Helpers ───────────────────────────────────────────────────────────────────

def _row_to_photo(row) -> Photo:
    src = row["src"]  # already a dict via the JSONB codec registered in database.py
    return Photo(
        id=row["id"],
        width=row["width"],
        height=row["height"],
        url=row["url"],
        photographer=row["photographer"],
        photographer_url=row["photographer_url"],
        photographer_id=row["photographer_id"],
        avg_color=row["avg_color"],
        src=PhotoSrc(**src),
        alt=row["alt"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


_SELECT = """
    SELECT id, width, height, url, photographer, photographer_url,
           photographer_id, avg_color, src, alt, created_at, updated_at
    FROM photos
"""

# Whitelist mapping keeps user input out of the SQL string even if Literal
# validation were somehow bypassed.
_SORT_COLUMNS: dict[str, str] = {
    "id":              "id",
    "photographer_id": "photographer_id",
    "created_at":      "created_at",
    "updated_at":      "updated_at",
}


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("", response_model=list[Photo], summary="List / filter photos")
async def list_photos(
    id: Optional[int] = Query(default=None, description="Exact photo ID."),
    photographer: Optional[str] = Query(default=None, description="Exact photographer name, case-insensitive. For partial name matching use `/photos/search`."),
    photographer_id: Optional[int] = Query(default=None, description="Exact photographer ID."),
    before_created_at: Optional[datetime] = Query(default=None, description="Return photos created before this timestamp (ISO-8601, e.g. `2024-01-01T00:00:00Z`)."),
    after_created_at: Optional[datetime] = Query(default=None, description="Return photos created after this timestamp (ISO-8601, e.g. `2024-01-01T00:00:00Z`)."),
    before_updated_at: Optional[datetime] = Query(default=None, description="Return photos updated before this timestamp (ISO-8601)."),
    after_updated_at: Optional[datetime] = Query(default=None, description="Return photos updated after this timestamp (ISO-8601)."),
    limit: int = Query(default=100, ge=1, le=1000, description="Maximum number of results to return (1–1000)."),
    offset: int = Query(default=0, ge=0, description="Number of results to skip for pagination."),
    sort_by: Literal["id", "photographer_id", "created_at", "updated_at"] = Query(default="id", description="Field to sort results by."),
    sort_order: Literal["asc", "desc"] = Query(default="asc", description="Sort direction."),
    _user_id: str = Depends(require_api_key),
):
    """
    Return all photos, with optional exact-match and date-range filters.

    All filter parameters are optional and combinable. For **partial-text search**
    on photographer name or alt text, use `GET /photos/search` instead.
    """
    conditions: list[str] = []
    params: list = []

    def add(condition: str, value) -> None:
        params.append(value)
        conditions.append(condition.replace("?", f"${len(params)}"))

    if id is not None:
        add("id = ?", id)
    if photographer is not None:
        add("photographer_normalized = ?", photographer.strip().lower())
    if photographer_id is not None:
        add("photographer_id = ?", photographer_id)
    if before_created_at is not None:
        add("created_at < ?", before_created_at)
    if after_created_at is not None:
        add("created_at > ?", after_created_at)
    if before_updated_at is not None:
        add("updated_at < ?", before_updated_at)
    if after_updated_at is not None:
        add("updated_at > ?", after_updated_at)

    col = _SORT_COLUMNS[sort_by]
    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
    params += [limit, offset]
    n = len(params)

    query = f"{_SELECT} {where} ORDER BY {col} {sort_order.upper()} LIMIT ${n - 1} OFFSET ${n}"

    pool = get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(query, *params)

    return [_row_to_photo(r) for r in rows]


@router.get("/search", response_model=list[Photo], summary="Partial-text search on photographer or alt text")
async def search_photos(
    photographer: Optional[str] = Query(default=None, description="Partial photographer name — matches anywhere in the name, case-insensitive. Example: `fel` matches `Felix`."),
    alt: Optional[str] = Query(default=None, description="Partial alt text — matches anywhere in the description, case-insensitive. Example: `lake` matches `A small island in the middle of a lake`."),
    limit: int = Query(default=100, ge=1, le=1000, description="Maximum number of results to return (1–1000)."),
    offset: int = Query(default=0, ge=0, description="Number of results to skip for pagination."),
    sort_by: Literal["id", "photographer_id", "created_at", "updated_at"] = Query(default="id", description="Field to sort results by."),
    sort_order: Literal["asc", "desc"] = Query(default="asc", description="Sort direction."),
    _user_id: str = Depends(require_api_key),
):
    """
    Search photos by **partial** photographer name and/or alt text. At least one
    parameter must be supplied. Multiple parameters are combined with AND.

    Matching is **case-insensitive** and **substring-based** — no wildcards needed.
    For example, `photographer=fel` returns photos by `Felix` or `Felicia`.

    For exact filtering (by ID, photographer name, date range), use `GET /photos`.
    """
    if photographer is None and alt is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Provide at least one of: photographer, alt",
        )

    conditions: list[str] = []
    params: list = []

    if photographer is not None:
        params.append(f"%{photographer.strip().lower()}%")
        conditions.append(f"photographer_normalized LIKE ${len(params)}")
    if alt is not None:
        params.append(f"%{alt.strip().lower()}%")
        conditions.append(f"alt_normalized LIKE ${len(params)}")

    col = _SORT_COLUMNS[sort_by]
    where = "WHERE " + " AND ".join(conditions)
    params += [limit, offset]
    n = len(params)

    query = f"{_SELECT} {where} ORDER BY {col} {sort_order.upper()} LIMIT ${n - 1} OFFSET ${n}"

    pool = get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(query, *params)

    return [_row_to_photo(r) for r in rows]


@router.get("/{photo_id}", response_model=Photo, summary="Get a single photo by ID")
async def get_photo(
    photo_id: int,
    _user_id: str = Depends(require_api_key),
):
    """
    Return a single photo by its ID. Returns `404` if the photo does not exist.

    For filtering across multiple photos use `GET /photos`.
    """
    pool = get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            f"{_SELECT} WHERE id = $1",
            photo_id,
        )
    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Photo {photo_id} not found",
        )
    return _row_to_photo(row)
