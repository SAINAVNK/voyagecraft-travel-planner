"""SQLite database connection, initialization, and realistic sample data seeding."""

import hashlib
import json
import sqlite3
from pathlib import Path
from typing import Dict, Any, List

DB_PATH = Path(__file__).resolve().parent.parent / "travel_planner.db"
SCHEMA_PATH = Path(__file__).resolve().parent.parent / "docs" / "schema.sql"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def _hash_password(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def init_db() -> None:
    """Create tables from docs/schema.sql and seed demo data if empty."""
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with get_connection() as conn:
        conn.executescript(schema_sql)
        _seed_users(conn)
        _seed_packages(conn)
        _seed_sample_booking(conn)
        conn.commit()


def _seed_users(conn: sqlite3.Connection) -> None:
    count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if count > 0:
        return
    users = [
        ("Aarav Sharma", "traveler@voyagecraft.edu", "traveler", _hash_password("travel123")),
        ("Meera Nair (Lead Agent)", "agent@voyagecraft.edu", "agent", _hash_password("agent123")),
    ]
    conn.executemany(
        "INSERT INTO users (name, email, role, password_hash) VALUES (?, ?, ?, ?)",
        users,
    )


def _seed_packages(conn: sqlite3.Connection) -> None:
    count = conn.execute("SELECT COUNT(*) FROM packages").fetchone()[0]
    if count > 0:
        return

    seed_packages: List[Dict[str, Any]] = [
        {
            "title": "Goa Coastal Escape & Fort Trail",
            "destination": "Goa",
            "region": "West India",
            "season": "Winter",
            "duration_days": 4,
            "base_price_per_person": 9499,
            "transport_base": 2200,
            "stay_per_night": 2600,
            "activity_bundle": 2100,
            "description": "Sun-drenched beaches, Portuguese heritage forts, water sports at Baga, and sunset cruises tailored for college tour groups and backpackers.",
            "highlights": ["Chapora & Aguada Forts", "Scuba / Parasailing Slot", "Old Goa Heritage Walk", "Mandovi Sunset Cruise"],
            "theme_gradient": "linear-gradient(135deg, #0284c7, #06b6d4)",
            "is_student_friendly": 1,
            "default_itinerary": [
                {"day_number": 1, "time_slot": "10:00 AM", "title": "Arrival & North Goa Beach Check-in", "category": "Stay", "estimated_cost": 0, "notes": "Check into Calangute beach hostel/hotel"},
                {"day_number": 1, "time_slot": "04:30 PM", "title": "Chapora Fort Sunset & Vagator Cliffs", "category": "Sightseeing", "estimated_cost": 300, "notes": "Group photo spot overlooking Arabian Sea"},
                {"day_number": 2, "time_slot": "09:30 AM", "title": "Water Sports Combo at Baga Beach", "category": "Adventure", "estimated_cost": 1200, "notes": "Jet ski, banana boat, and parasailing"},
                {"day_number": 2, "time_slot": "07:00 PM", "title": "Goan Seafood & Shack Dinner", "category": "Food", "estimated_cost": 600, "notes": "Local coastal cuisine experience"},
                {"day_number": 3, "time_slot": "10:00 AM", "title": "Old Goa Churches & Fontainhas Latin Quarter", "category": "Culture", "estimated_cost": 400, "notes": "UNESCO Basilica of Bom Jesus"},
                {"day_number": 4, "time_slot": "11:00 AM", "title": "Anjuna Flea Market & Departure", "category": "Culture", "estimated_cost": 350, "notes": "Souvenirs before evening train/flight"},
            ],
        },
        {
            "title": "Manali & Solang Himalayan Trek",
            "destination": "Manali",
            "region": "Himachal Pradesh",
            "season": "Summer",
            "duration_days": 5,
            "base_price_per_person": 11999,
            "transport_base": 2600,
            "stay_per_night": 2400,
            "activity_bundle": 2900,
            "description": "Escape the heat with alpine valleys, Atal Tunnel drive, Solang Valley paragliding, and riverside bonfires in Old Manali.",
            "highlights": ["Solang Valley Adventure Park", "Atal Tunnel & Sissu Waterfall", "Hadimba Cedar Forest", "Kasol Riverside Cafe Trail"],
            "theme_gradient": "linear-gradient(135deg, #1d4ed8, #38bdf8)",
            "is_student_friendly": 1,
            "default_itinerary": [
                {"day_number": 1, "time_slot": "09:00 AM", "title": "Arrive Manali & Hadimba Temple Walk", "category": "Culture", "estimated_cost": 250, "notes": "Acclimatize and explore Mall Road"},
                {"day_number": 2, "time_slot": "08:30 AM", "title": "Solang Valley Paragliding & Zipline", "category": "Adventure", "estimated_cost": 1800, "notes": "Guided tandem adventure activities"},
                {"day_number": 3, "time_slot": "09:00 AM", "title": "Atal Tunnel & Sissu Lake Excursion", "category": "Sightseeing", "estimated_cost": 850, "notes": "Scenic Lahaul Valley day trip"},
                {"day_number": 4, "time_slot": "11:00 AM", "title": "Jogini Waterfall Guided Hike", "category": "Adventure", "estimated_cost": 400, "notes": "3 km forest trek from Vashisht"},
                {"day_number": 5, "time_slot": "01:00 PM", "title": "Old Manali Cafe Hopping & Bus Return", "category": "Food", "estimated_cost": 650, "notes": "Wood-fired pizza & evening Volvo departure"},
            ],
        },
        {
            "title": "Jaipur Royal Forts & Culture Circuit",
            "destination": "Jaipur",
            "region": "Rajasthan",
            "season": "Winter",
            "duration_days": 3,
            "base_price_per_person": 7499,
            "transport_base": 1800,
            "stay_per_night": 2300,
            "activity_bundle": 1650,
            "description": "Walk through centuries of Rajput architecture across Amer Fort, Hawa Mahal, Jantar Mantar, and traditional Rajasthani folk evenings.",
            "highlights": ["Amer Fort & Sheesh Mahal", "Nahargarh Sunset Panorama", "Jantar Mantar Observatory", "Chokhi Dhani Cultural Dinner"],
            "theme_gradient": "linear-gradient(135deg, #b45309, #f59e0b)",
            "is_student_friendly": 1,
            "default_itinerary": [
                {"day_number": 1, "time_slot": "09:30 AM", "title": "Amer Fort & Panna Meena Ka Kund", "category": "Sightseeing", "estimated_cost": 550, "notes": "Student ID discounted entry"},
                {"day_number": 1, "time_slot": "05:30 PM", "title": "Nahargarh Fort Sunset Viewpoint", "category": "Sightseeing", "estimated_cost": 250, "notes": "Panoramic Pink City skyline"},
                {"day_number": 2, "time_slot": "10:00 AM", "title": "Hawa Mahal, City Palace & Jantar Mantar", "category": "Culture", "estimated_cost": 650, "notes": "Guided astronomical & royal history tour"},
                {"day_number": 2, "time_slot": "07:30 PM", "title": "Traditional Rajasthani Thali & Folk Show", "category": "Food", "estimated_cost": 800, "notes": "Dal Baati Churma & Kalbelia dance"},
                {"day_number": 3, "time_slot": "11:00 AM", "title": "Johari Bazaar & Patrika Gate", "category": "Culture", "estimated_cost": 300, "notes": "Handicrafts and return transit"},
            ],
        },
        {
            "title": "Munnar & Alleppey Monsoon Mist",
            "destination": "Munnar & Alleppey",
            "region": "Kerala",
            "season": "Monsoon",
            "duration_days": 4,
            "base_price_per_person": 10800,
            "transport_base": 2100,
            "stay_per_night": 3100,
            "activity_bundle": 2200,
            "description": "Emerald tea plantations wrapped in monsoon clouds paired with an authentic Kerala backwater shikara cruise and spice garden tour.",
            "highlights": ["Eravikulam National Park", "Kolukkumalai Tea Estate", "Alleppey Backwater Cruise", "Kathakali Performance"],
            "theme_gradient": "linear-gradient(135deg, #047857, #10b981)",
            "is_student_friendly": 1,
            "default_itinerary": [
                {"day_number": 1, "time_slot": "10:30 AM", "title": "Munnar Tea Museum & Echo Point", "category": "Sightseeing", "estimated_cost": 450, "notes": "Fresh tea tasting session"},
                {"day_number": 2, "time_slot": "06:00 AM", "title": "Kolukkumalai Sunrise Jeep Safari", "category": "Adventure", "estimated_cost": 1100, "notes": "World's highest organic tea plantation"},
                {"day_number": 3, "time_slot": "12:00 PM", "title": "Alleppey Backwater Houseboat Day Cruise", "category": "Culture", "estimated_cost": 1400, "notes": "Includes traditional Sadya lunch"},
                {"day_number": 4, "time_slot": "09:30 AM", "title": "Fort Kochi Street Art & Chinese Fishing Nets", "category": "Sightseeing", "estimated_cost": 350, "notes": "Final morning before departure"},
            ],
        },
        {
            "title": "Coorg Coffee Trails & Abbey Falls",
            "destination": "Coorg",
            "region": "Karnataka",
            "season": "Monsoon",
            "duration_days": 3,
            "base_price_per_person": 6800,
            "transport_base": 1500,
            "stay_per_night": 2200,
            "activity_bundle": 1400,
            "description": "Weekend hill getaway across aromatic Arabica coffee estates, misty waterfalls, Dubare Elephant Camp, and Kodava cuisine.",
            "highlights": ["Abbey Falls & Raja's Seat", "Coffee Estate Guided Walk", "Namdroling Golden Temple", "Mandalpatti 4x4 Jeep Drive"],
            "theme_gradient": "linear-gradient(135deg, #15803d, #84cc16)",
            "is_student_friendly": 1,
            "default_itinerary": [
                {"day_number": 1, "time_slot": "11:00 AM", "title": "Abbey Falls & Coffee Plantation Tour", "category": "Sightseeing", "estimated_cost": 450, "notes": "Learn bean-to-cup processing"},
                {"day_number": 2, "time_slot": "08:00 AM", "title": "Mandalpatti Peak 4x4 Jeep Ride", "category": "Adventure", "estimated_cost": 900, "notes": "Cloud-level ridge viewpoint"},
                {"day_number": 3, "time_slot": "10:00 AM", "title": "Golden Temple (Bylakuppe) & Return", "category": "Culture", "estimated_cost": 200, "notes": "Tibetan monastery visit"},
            ],
        },
        {
            "title": "Rishikesh Rafting & Himalayan Camp",
            "destination": "Rishikesh",
            "region": "Uttarakhand",
            "season": "Spring",
            "duration_days": 3,
            "base_price_per_person": 6499,
            "transport_base": 1600,
            "stay_per_night": 1900,
            "activity_bundle": 1950,
            "description": "High-adrenaline Grade III Ganga river rafting, cliff jumping, riverside tent camping, and evening Triveni Ghat Ganga Aarti.",
            "highlights": ["16 km Ganga White-Water Rafting", "Riverside Camp & Bonfire", "Lakshman Jhula & Beatles Ashram", "Triveni Ghat Aarti"],
            "theme_gradient": "linear-gradient(135deg, #4f46e5, #06b6d4)",
            "is_student_friendly": 1,
            "default_itinerary": [
                {"day_number": 1, "time_slot": "01:00 PM", "title": "Shivpuri Riverside Camp Check-in & Hike", "category": "Stay", "estimated_cost": 0, "notes": "Swiss tents with evening bonfire"},
                {"day_number": 2, "time_slot": "09:00 AM", "title": "16 km River Rafting & Cliff Jump", "category": "Adventure", "estimated_cost": 1400, "notes": "Certified guides & safety gear included"},
                {"day_number": 2, "time_slot": "06:00 PM", "title": "Triveni Ghat Ganga Aarti", "category": "Culture", "estimated_cost": 150, "notes": "Evening lamp ceremony"},
                {"day_number": 3, "time_slot": "10:00 AM", "title": "Beatles Ashram & Cafe Brunch", "category": "Food", "estimated_cost": 500, "notes": "Art murals and river view"},
            ],
        },
        {
            "title": "Leh-Ladakh High-Pass Expedition",
            "destination": "Ladakh",
            "region": "North India",
            "season": "Summer",
            "duration_days": 6,
            "base_price_per_person": 19800,
            "transport_base": 6800,
            "stay_per_night": 3400,
            "activity_bundle": 4200,
            "description": "Bucket-list high-altitude circuit through Khardung La, Nubra Valley sand dunes, and turquoise Pangong Tso under star-filled skies.",
            "highlights": ["Khardung La Pass (17,582 ft)", "Nubra Valley Double-Hump Camels", "Pangong Lake Stargazing Camp", "Thiksey & Hemis Monasteries"],
            "theme_gradient": "linear-gradient(135deg, #1e3a8a, #6366f1)",
            "is_student_friendly": 0,
            "default_itinerary": [
                {"day_number": 1, "time_slot": "11:00 AM", "title": "Leh Arrival & Acclimatization Rest", "category": "Stay", "estimated_cost": 0, "notes": "Hydration and light Leh Market walk"},
                {"day_number": 2, "time_slot": "09:30 AM", "title": "Shanti Stupa, Magnetic Hill & Sangam", "category": "Sightseeing", "estimated_cost": 900, "notes": "Indus-Zanskar confluence"},
                {"day_number": 3, "time_slot": "08:00 AM", "title": "Drive via Khardung La to Nubra Valley", "category": "Transport", "estimated_cost": 1500, "notes": "Hunder sand dunes sunset"},
                {"day_number": 4, "time_slot": "08:30 AM", "title": "Shyok Route to Pangong Tso", "category": "Sightseeing", "estimated_cost": 1200, "notes": "Lakeside stargazing cottages"},
                {"day_number": 5, "time_slot": "10:00 AM", "title": "Chang La Return & Thiksey Monastery", "category": "Culture", "estimated_cost": 600, "notes": "Evening farewell dinner in Leh"},
                {"day_number": 6, "time_slot": "08:00 AM", "title": "Leh Airport Transfer", "category": "Transport", "estimated_cost": 400, "notes": "Morning departure flight"},
            ],
        },
        {
            "title": "Andaman Coral Islands & Havelock",
            "destination": "Andaman Islands",
            "region": "Island Territory",
            "season": "All-Season",
            "duration_days": 5,
            "base_price_per_person": 16500,
            "transport_base": 5800,
            "stay_per_night": 3600,
            "activity_bundle": 3400,
            "description": "Crystal-clear turquoise lagoons, Radhanagar Beach sunsets, coral snorkeling at Elephant Beach, and Cellular Jail history.",
            "highlights": ["Radhanagar Beach (Blue Flag)", "Elephant Beach Reef Snorkeling", "Inter-Island Ferry Cruise", "Cellular Jail Sound & Light Show"],
            "theme_gradient": "linear-gradient(135deg, #0f766e, #0ea5e9)",
            "is_student_friendly": 0,
            "default_itinerary": [
                {"day_number": 1, "time_slot": "02:00 PM", "title": "Port Blair & Cellular Jail Light Show", "category": "Culture", "estimated_cost": 500, "notes": "Historic evening showcase"},
                {"day_number": 2, "time_slot": "08:30 AM", "title": "Ferry to Havelock & Radhanagar Beach", "category": "Transport", "estimated_cost": 1400, "notes": "Asia's top-rated beach sunset"},
                {"day_number": 3, "time_slot": "09:00 AM", "title": "Elephant Beach Coral Snorkeling", "category": "Adventure", "estimated_cost": 1500, "notes": "Boat transfer + snorkeling gear"},
                {"day_number": 4, "time_slot": "10:00 AM", "title": "Kalapathar Beach & Neil Island", "category": "Sightseeing", "estimated_cost": 900, "notes": "Natural Coral Bridge"},
                {"day_number": 5, "time_slot": "09:00 AM", "title": "Return Ferry to Port Blair Airport", "category": "Transport", "estimated_cost": 1200, "notes": "Check-out and departure"},
            ],
        },
    ]

    for pkg in seed_packages:
        conn.execute(
            """
            INSERT INTO packages (
                title, destination, region, season, duration_days,
                base_price_per_person, transport_base, stay_per_night, activity_bundle,
                description, highlights_json, default_itinerary_json,
                theme_gradient, is_student_friendly, is_active
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
            """,
            (
                pkg["title"],
                pkg["destination"],
                pkg["region"],
                pkg["season"],
                pkg["duration_days"],
                pkg["base_price_per_person"],
                pkg["transport_base"],
                pkg["stay_per_night"],
                pkg["activity_bundle"],
                pkg["description"],
                json.dumps(pkg["highlights"]),
                json.dumps(pkg["default_itinerary"]),
                pkg["theme_gradient"],
                pkg["is_student_friendly"],
            ),
        )


def _seed_sample_booking(conn: sqlite3.Connection) -> None:
    count = conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
    if count > 0:
        return
    sample_breakdown = {
        "duration_days": 4,
        "nights": 3,
        "travelers_count": 6,
        "rooms_needed": 3,
        "transport_mode": "Train",
        "stay_tier": "Hostel",
        "season": "Winter",
        "season_multiplier": 1.12,
        "transport_total": 13200.0,
        "stay_total": 10800.0,
        "activities_total": 12600.0,
        "base_subtotal": 36600.0,
        "season_adjustment": 4392.0,
        "discount_label": "Student Tour Group (12%)",
        "discount_amount": 4919.04,
        "tax_gst": 1803.65,
        "grand_total": 37876.61,
        "per_person_cost": 6312.77,
        "currency": "INR",
    }
    conn.execute(
        """
        INSERT INTO bookings (
            booking_ref, traveler_name, traveler_email, traveler_phone,
            booking_type, package_id, itinerary_id, trip_title, destination,
            start_date, duration_days, travelers_count, transport_mode,
            stay_tier, is_student_group, cost_breakdown_json, total_amount,
            status, special_requests, agent_notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "VC-2026-1001",
            "CSE 3rd Year Tour Group",
            "traveler@voyagecraft.edu",
            "+91 9876543210",
            "package",
            1,
            None,
            "Goa Coastal Escape & Fort Trail",
            "Goa",
            "2027-01-18",
            4,
            6,
            "Train",
            "Hostel",
            1,
            json.dumps(sample_breakdown),
            37876.61,
            "Pending",
            "Prefer adjoining dorm rooms near Baga Beach and veg meal options.",
            "",
        ),
    )
