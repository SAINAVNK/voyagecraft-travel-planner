"""
Dynamic Trip Cost Estimator & Pricing Engine.

Calculates transparent, itemized trip budgets across:
- Transport (mode-based per-traveler fare)
- Accommodation (room-sharing model: 2 travelers per room, tiered nightly rate)
- Activities (sum of day-wise itinerary activities per traveler)
- Seasonality multiplier (Peak / Standard / Off-Peak)
- Student & group discounts
- GST (5% Indian travel service tax)
"""

from math import ceil
from typing import Dict, Any

TRANSPORT_RATES_PER_PERSON: Dict[str, float] = {
    "Bus": 1400.0,
    "Train": 2200.0,
    "Private Van": 3200.0,
    "Flight": 6800.0,
}

STAY_RATES_PER_NIGHT_PER_ROOM: Dict[str, float] = {
    "Hostel": 1200.0,
    "3-Star": 2800.0,
    "4-Star": 5200.0,
    "Luxury": 9500.0,
}

SEASON_MULTIPLIERS: Dict[str, float] = {
    "Winter": 1.12,      # Peak holiday season (+12%)
    "Summer": 1.08,      # Hill station / vacation peak (+8%)
    "Spring": 1.00,      # Standard rate
    "All-Season": 1.00,  # Standard rate
    "Monsoon": 0.90,     # Off-peak discount (-10%)
}

GST_RATE = 0.05  # 5% Goods & Services Tax on tour packages


def calculate_trip_estimate(
    duration_days: int,
    travelers_count: int,
    transport_mode: str = "Train",
    stay_tier: str = "3-Star",
    season: str = "All-Season",
    activities_cost_per_person: float = 0.0,
    is_student_group: bool = False,
    custom_transport_override: float | None = None,
    custom_stay_night_override: float | None = None,
) -> Dict[str, Any]:
    """Compute itemized trip cost breakdown with deterministic rounding."""
    days = max(1, int(duration_days))
    nights = max(1, days - 1) if days > 1 else 1
    travelers = max(1, int(travelers_count))

    # 1. Transport Cost
    transport_unit = (
        float(custom_transport_override)
        if custom_transport_override is not None
        else TRANSPORT_RATES_PER_PERSON.get(transport_mode, 2200.0)
    )
    transport_total = round(transport_unit * travelers, 2)

    # 2. Accommodation Cost (double occupancy: ceil(travelers / 2) rooms)
    rooms_needed = ceil(travelers / 2)
    stay_unit = (
        float(custom_stay_night_override)
        if custom_stay_night_override is not None
        else STAY_RATES_PER_NIGHT_PER_ROOM.get(stay_tier, 2800.0)
    )
    stay_total = round(rooms_needed * nights * stay_unit, 2)

    # 3. Activities Cost
    activities_total = round(max(0.0, float(activities_cost_per_person)) * travelers, 2)

    # 4. Base Subtotal
    base_subtotal = round(transport_total + stay_total + activities_total, 2)

    # 5. Seasonal Adjustment
    multiplier = SEASON_MULTIPLIERS.get(season, 1.0)
    season_adjustment = round(base_subtotal * (multiplier - 1.0), 2)
    adjusted_subtotal = round(base_subtotal + season_adjustment, 2)

    # 6. Student / Group Discount
    # 12% off for student tour groups (4+ travelers), 6% off for smaller student trips,
    # or 5% standard group discount for non-student groups of 6+ travelers.
    discount_rate = 0.0
    discount_label = "None"
    if is_student_group and travelers >= 4:
        discount_rate = 0.12
        discount_label = "Student Tour Group (12%)"
    elif is_student_group:
        discount_rate = 0.06
        discount_label = "Student Discount (6%)"
    elif travelers >= 6:
        discount_rate = 0.05
        discount_label = "Group Saver (5%)"

    discount_amount = round(adjusted_subtotal * discount_rate, 2)
    taxable_amount = round(adjusted_subtotal - discount_amount, 2)

    # 7. Taxes (5% GST)
    tax_gst = round(taxable_amount * GST_RATE, 2)

    # 8. Final Totals
    grand_total = round(taxable_amount + tax_gst, 2)
    per_person_cost = round(grand_total / travelers, 2)

    return {
        "duration_days": days,
        "nights": nights,
        "travelers_count": travelers,
        "rooms_needed": rooms_needed,
        "transport_mode": transport_mode,
        "stay_tier": stay_tier,
        "season": season,
        "season_multiplier": multiplier,
        "transport_total": transport_total,
        "stay_total": stay_total,
        "activities_total": activities_total,
        "base_subtotal": base_subtotal,
        "season_adjustment": season_adjustment,
        "discount_label": discount_label,
        "discount_amount": discount_amount,
        "tax_gst": tax_gst,
        "grand_total": grand_total,
        "per_person_cost": per_person_cost,
        "currency": "INR",
    }
