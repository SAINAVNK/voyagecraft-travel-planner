"""REST API endpoints for custom day-wise itineraries and live cost estimation."""

from fastapi import APIRouter, HTTPException
from backend.database import get_connection
from backend.pricing import calculate_trip_estimate
from backend.schemas import ItineraryCreate, PricingEstimateRequest

router = APIRouter(tags=["Itineraries & Pricing"])


@router.post("/api/pricing/estimate")
def estimate_trip_cost(payload: PricingEstimateRequest):
    """Calculate live itemized trip cost breakdown."""
    return calculate_trip_estimate(
        duration_days=payload.duration_days,
        travelers_count=payload.travelers_count,
        transport_mode=payload.transport_mode,
        stay_tier=payload.stay_tier,
        season=payload.season,
        activities_cost_per_person=payload.activities_cost_per_person,
        is_student_group=payload.is_student_group,
    )


def _fetch_itinerary_with_items(conn, itinerary_id: int):
    row = conn.execute("SELECT * FROM itineraries WHERE id = ?", (itinerary_id,)).fetchone()
    if not row:
        return None
    items = conn.execute(
        "SELECT * FROM itinerary_items WHERE itinerary_id = ? ORDER BY day_number ASC, id ASC",
        (itinerary_id,),
    ).fetchall()
    activities_sum = sum(float(i["estimated_cost"]) for i in items)
    breakdown = calculate_trip_estimate(
        duration_days=row["num_days"],
        travelers_count=row["travelers_count"],
        transport_mode=row["transport_mode"],
        stay_tier=row["stay_tier"],
        season=row["season"],
        activities_cost_per_person=activities_sum,
        is_student_group=bool(row["is_student_group"]),
    )
    return {
        "id": row["id"],
        "title": row["title"],
        "destination": row["destination"],
        "season": row["season"],
        "num_days": row["num_days"],
        "travelers_count": row["travelers_count"],
        "transport_mode": row["transport_mode"],
        "stay_tier": row["stay_tier"],
        "is_student_group": bool(row["is_student_group"]),
        "estimated_total": row["estimated_total"],
        "created_by_name": row["created_by_name"],
        "created_at": row["created_at"],
        "items": [dict(i) for i in items],
        "cost_breakdown": breakdown,
    }


@router.get("/api/itineraries")
def list_itineraries():
    with get_connection() as conn:
        ids = [r["id"] for r in conn.execute("SELECT id FROM itineraries ORDER BY id DESC").fetchall()]
        result = [_fetch_itinerary_with_items(conn, i) for i in ids]
    return {"count": len(result), "itineraries": result}


@router.get("/api/itineraries/{itinerary_id}")
def get_itinerary(itinerary_id: int):
    with get_connection() as conn:
        data = _fetch_itinerary_with_items(conn, itinerary_id)
    if not data:
        raise HTTPException(status_code=404, detail="Itinerary not found.")
    return data


@router.post("/api/itineraries", status_code=201)
def create_itinerary(payload: ItineraryCreate):
    activities_sum = sum(item.estimated_cost for item in payload.items)
    estimate = calculate_trip_estimate(
        duration_days=payload.num_days,
        travelers_count=payload.travelers_count,
        transport_mode=payload.transport_mode,
        stay_tier=payload.stay_tier,
        season=payload.season,
        activities_cost_per_person=activities_sum,
        is_student_group=payload.is_student_group,
    )

    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO itineraries (
                title, destination, season, num_days, travelers_count,
                transport_mode, stay_tier, is_student_group, estimated_total, created_by_name
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.title,
                payload.destination,
                payload.season,
                payload.num_days,
                payload.travelers_count,
                payload.transport_mode,
                payload.stay_tier,
                1 if payload.is_student_group else 0,
                estimate["grand_total"],
                payload.created_by_name,
            ),
        )
        itinerary_id = cur.lastrowid

        for item in payload.items:
            conn.execute(
                """
                INSERT INTO itinerary_items (
                    itinerary_id, day_number, time_slot, title, category, estimated_cost, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    itinerary_id,
                    item.day_number,
                    item.time_slot,
                    item.title,
                    item.category,
                    item.estimated_cost,
                    item.notes,
                ),
            )
        conn.commit()
        created = _fetch_itinerary_with_items(conn, itinerary_id)
    return created


@router.delete("/api/itineraries/{itinerary_id}")
def delete_itinerary(itinerary_id: int):
    with get_connection() as conn:
        existing = conn.execute("SELECT id FROM itineraries WHERE id = ?", (itinerary_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Itinerary not found.")
        conn.execute("DELETE FROM itineraries WHERE id = ?", (itinerary_id,))
        conn.commit()
    return {"message": "Itinerary deleted.", "id": itinerary_id}
