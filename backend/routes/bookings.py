"""REST API endpoints for booking request workflows and agent management dashboard."""

import json
import random
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from backend.database import get_connection
from backend.pricing import calculate_trip_estimate
from backend.schemas import BookingCreate, BookingStatusUpdate

router = APIRouter(tags=["Bookings & Agent Dashboard"])


def _serialize_booking(row) -> dict:
    return {
        "id": row["id"],
        "booking_ref": row["booking_ref"],
        "traveler_name": row["traveler_name"],
        "traveler_email": row["traveler_email"],
        "traveler_phone": row["traveler_phone"],
        "booking_type": row["booking_type"],
        "package_id": row["package_id"],
        "itinerary_id": row["itinerary_id"],
        "trip_title": row["trip_title"],
        "destination": row["destination"],
        "start_date": row["start_date"],
        "duration_days": row["duration_days"],
        "travelers_count": row["travelers_count"],
        "transport_mode": row["transport_mode"],
        "stay_tier": row["stay_tier"],
        "is_student_group": bool(row["is_student_group"]),
        "cost_breakdown": json.loads(row["cost_breakdown_json"] or "{}"),
        "total_amount": row["total_amount"],
        "status": row["status"],
        "special_requests": row["special_requests"],
        "agent_notes": row["agent_notes"],
        "created_at": row["created_at"],
    }


def _generate_booking_ref() -> str:
    year = datetime.now().year
    rand_num = random.randint(1000, 9999)
    return f"VC-{year}-{rand_num}"


@router.get("/api/bookings")
def list_bookings(
    status: Optional[str] = Query(default=None),
    email: Optional[str] = Query(default=None),
):
    conditions = []
    params = []
    if status and status != "All":
        conditions.append("status = ?")
        params.append(status)
    if email:
        conditions.append("LOWER(traveler_email) = LOWER(?)")
        params.append(email.strip())

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    with get_connection() as conn:
        rows = conn.execute(
            f"SELECT * FROM bookings {where_clause} ORDER BY id DESC", params
        ).fetchall()
    return {"count": len(rows), "bookings": [_serialize_booking(r) for r in rows]}


@router.post("/api/bookings", status_code=201)
def create_booking(payload: BookingCreate):
    with get_connection() as conn:
        trip_title = payload.trip_title or "Custom Planned Trip"
        destination = payload.destination or "Custom Destination"
        duration_days = payload.duration_days
        season = payload.season
        activities_cost = payload.activities_cost_per_person

        if payload.booking_type == "package" and payload.package_id:
            pkg = conn.execute("SELECT * FROM packages WHERE id = ?", (payload.package_id,)).fetchone()
            if not pkg:
                raise HTTPException(status_code=404, detail="Selected package does not exist.")
            trip_title = pkg["title"]
            destination = pkg["destination"]
            duration_days = pkg["duration_days"]
            season = pkg["season"]
            activities_cost = pkg["activity_bundle"]
        elif payload.booking_type == "custom" and payload.itinerary_id:
            itin = conn.execute("SELECT * FROM itineraries WHERE id = ?", (payload.itinerary_id,)).fetchone()
            if not itin:
                raise HTTPException(status_code=404, detail="Selected itinerary does not exist.")
            trip_title = itin["title"]
            destination = itin["destination"]
            duration_days = itin["num_days"]
            season = itin["season"]
            items = conn.execute(
                "SELECT estimated_cost FROM itinerary_items WHERE itinerary_id = ?",
                (payload.itinerary_id,),
            ).fetchall()
            activities_cost = sum(float(i["estimated_cost"]) for i in items)

        breakdown = calculate_trip_estimate(
            duration_days=duration_days,
            travelers_count=payload.travelers_count,
            transport_mode=payload.transport_mode,
            stay_tier=payload.stay_tier,
            season=season,
            activities_cost_per_person=activities_cost,
            is_student_group=payload.is_student_group,
        )

        ref = _generate_booking_ref()
        cur = conn.execute(
            """
            INSERT INTO bookings (
                booking_ref, traveler_name, traveler_email, traveler_phone,
                booking_type, package_id, itinerary_id, trip_title, destination,
                start_date, duration_days, travelers_count, transport_mode,
                stay_tier, is_student_group, cost_breakdown_json, total_amount,
                status, special_requests, agent_notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending', ?, '')
            """,
            (
                ref,
                payload.traveler_name,
                payload.traveler_email,
                payload.traveler_phone,
                payload.booking_type,
                payload.package_id,
                payload.itinerary_id,
                trip_title,
                destination,
                payload.start_date,
                duration_days,
                payload.travelers_count,
                payload.transport_mode,
                payload.stay_tier,
                1 if payload.is_student_group else 0,
                json.dumps(breakdown),
                breakdown["grand_total"],
                payload.special_requests,
            ),
        )
        conn.commit()
        created = conn.execute("SELECT * FROM bookings WHERE id = ?", (cur.lastrowid,)).fetchone()
    return _serialize_booking(created)


@router.patch("/api/bookings/{booking_id}/status")
def update_booking_status(booking_id: int, payload: BookingStatusUpdate):
    with get_connection() as conn:
        existing = conn.execute("SELECT id FROM bookings WHERE id = ?", (booking_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Booking not found.")
        conn.execute(
            "UPDATE bookings SET status = ?, agent_notes = ? WHERE id = ?",
            (payload.status, payload.agent_notes, booking_id),
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()
    return _serialize_booking(updated)


@router.get("/api/agent/stats")
def get_agent_stats():
    with get_connection() as conn:
        total_packages = conn.execute("SELECT COUNT(*) FROM packages WHERE is_active = 1").fetchone()[0]
        total_itineraries = conn.execute("SELECT COUNT(*) FROM itineraries").fetchone()[0]
        pending_bookings = conn.execute("SELECT COUNT(*) FROM bookings WHERE status = 'Pending'").fetchone()[0]
        confirmed_bookings = conn.execute("SELECT COUNT(*) FROM bookings WHERE status = 'Confirmed'").fetchone()[0]
        confirmed_revenue = conn.execute(
            "SELECT COALESCE(SUM(total_amount), 0) FROM bookings WHERE status = 'Confirmed'"
        ).fetchone()[0]
        total_travelers = conn.execute(
            "SELECT COALESCE(SUM(travelers_count), 0) FROM bookings WHERE status != 'Cancelled'"
        ).fetchone()[0]

    return {
        "total_packages": total_packages,
        "total_itineraries": total_itineraries,
        "pending_bookings": pending_bookings,
        "confirmed_bookings": confirmed_bookings,
        "confirmed_revenue": round(float(confirmed_revenue), 2),
        "total_travelers": int(total_travelers),
    }
