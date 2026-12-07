"""REST API endpoints for browsing, filtering, and managing holiday packages."""

import json
from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from backend.database import get_connection
from backend.schemas import PackageCreate, PackageUpdate

router = APIRouter(prefix="/api/packages", tags=["Packages"])


def _serialize_package(row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "destination": row["destination"],
        "region": row["region"],
        "season": row["season"],
        "duration_days": row["duration_days"],
        "base_price_per_person": row["base_price_per_person"],
        "transport_base": row["transport_base"],
        "stay_per_night": row["stay_per_night"],
        "activity_bundle": row["activity_bundle"],
        "description": row["description"],
        "highlights": json.loads(row["highlights_json"] or "[]"),
        "default_itinerary": json.loads(row["default_itinerary_json"] or "[]"),
        "theme_gradient": row["theme_gradient"],
        "is_student_friendly": bool(row["is_student_friendly"]),
        "is_active": bool(row["is_active"]),
        "created_at": row["created_at"],
    }


@router.get("")
def list_packages(
    q: Optional[str] = Query(default=None, description="Search destination, title, or region"),
    season: Optional[str] = Query(default=None, description="Filter by season"),
    max_budget: Optional[float] = Query(default=None, ge=0, description="Max price per person"),
    min_days: Optional[int] = Query(default=None, ge=1),
    max_days: Optional[int] = Query(default=None, ge=1),
    student_only: bool = Query(default=False),
    include_inactive: bool = Query(default=False),
):
    conditions = []
    params = []

    if not include_inactive:
        conditions.append("is_active = 1")
    if q:
        like_q = f"%{q.strip()}%"
        conditions.append("(title LIKE ? OR destination LIKE ? OR region LIKE ? OR description LIKE ?)")
        params.extend([like_q, like_q, like_q, like_q])
    if season and season != "All":
        conditions.append("season = ?")
        params.append(season)
    if max_budget is not None:
        conditions.append("base_price_per_person <= ?")
        params.append(max_budget)
    if min_days is not None:
        conditions.append("duration_days >= ?")
        params.append(min_days)
    if max_days is not None:
        conditions.append("duration_days <= ?")
        params.append(max_days)
    if student_only:
        conditions.append("is_student_friendly = 1")

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    sql = f"SELECT * FROM packages {where_clause} ORDER BY id DESC"

    with get_connection() as conn:
        rows = conn.execute(sql, params).fetchall()
    return {"count": len(rows), "packages": [_serialize_package(r) for r in rows]}


@router.get("/{package_id}")
def get_package(package_id: int):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM packages WHERE id = ?", (package_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Holiday package not found.")
    return _serialize_package(row)


@router.post("", status_code=201)
def create_package(payload: PackageCreate):
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO packages (
                title, destination, region, season, duration_days,
                base_price_per_person, transport_base, stay_per_night, activity_bundle,
                description, highlights_json, default_itinerary_json,
                theme_gradient, is_student_friendly, is_active
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
            """,
            (
                payload.title,
                payload.destination,
                payload.region,
                payload.season,
                payload.duration_days,
                payload.base_price_per_person,
                payload.transport_base,
                payload.stay_per_night,
                payload.activity_bundle,
                payload.description,
                json.dumps(payload.highlights),
                json.dumps([item.model_dump() for item in payload.default_itinerary]),
                payload.theme_gradient,
                1 if payload.is_student_friendly else 0,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM packages WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return _serialize_package(row)


@router.put("/{package_id}")
def update_package(package_id: int, payload: PackageUpdate):
    with get_connection() as conn:
        existing = conn.execute("SELECT * FROM packages WHERE id = ?", (package_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Package not found.")

        updates = payload.model_dump(exclude_unset=True)
        if not updates:
            return _serialize_package(existing)

        column_map = {}
        for key, value in updates.items():
            if key == "highlights":
                column_map["highlights_json"] = json.dumps(value)
            elif key == "default_itinerary":
                column_map["default_itinerary_json"] = json.dumps(value)
            elif key in ("is_student_friendly", "is_active"):
                column_map[key] = 1 if value else 0
            else:
                column_map[key] = value

        set_clause = ", ".join(f"{col} = ?" for col in column_map.keys())
        params = list(column_map.values()) + [package_id]
        conn.execute(f"UPDATE packages SET {set_clause} WHERE id = ?", params)
        conn.commit()
        updated = conn.execute("SELECT * FROM packages WHERE id = ?", (package_id,)).fetchone()
    return _serialize_package(updated)


@router.delete("/{package_id}")
def delete_package(package_id: int):
    with get_connection() as conn:
        existing = conn.execute("SELECT id FROM packages WHERE id = ?", (package_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Package not found.")
        conn.execute("DELETE FROM packages WHERE id = ?", (package_id,))
        conn.commit()
    return {"message": "Package deleted successfully.", "id": package_id}
