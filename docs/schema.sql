-- ============================================================================
-- VoyageCraft: Travel Agent & Trip Planner Application
-- Relational Database Schema (SQLite / ANSI SQL Compatible)
-- ============================================================================

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL CHECK (role IN ('traveler', 'agent')),
    password_hash TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS packages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    destination TEXT NOT NULL,
    region TEXT NOT NULL,
    season TEXT NOT NULL CHECK (season IN ('Summer', 'Winter', 'Monsoon', 'Spring', 'All-Season')),
    duration_days INTEGER NOT NULL CHECK (duration_days >= 1),
    base_price_per_person REAL NOT NULL CHECK (base_price_per_person >= 0),
    transport_base REAL NOT NULL DEFAULT 3000,
    stay_per_night REAL NOT NULL DEFAULT 2200,
    activity_bundle REAL NOT NULL DEFAULT 1800,
    description TEXT NOT NULL,
    highlights_json TEXT NOT NULL DEFAULT '[]',
    default_itinerary_json TEXT NOT NULL DEFAULT '[]',
    theme_gradient TEXT NOT NULL DEFAULT 'linear-gradient(135deg, #0f766e, #14b8a6)',
    is_student_friendly INTEGER NOT NULL DEFAULT 1,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS itineraries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    destination TEXT NOT NULL,
    season TEXT NOT NULL DEFAULT 'All-Season',
    num_days INTEGER NOT NULL CHECK (num_days >= 1),
    travelers_count INTEGER NOT NULL DEFAULT 2 CHECK (travelers_count >= 1),
    transport_mode TEXT NOT NULL DEFAULT 'Train',
    stay_tier TEXT NOT NULL DEFAULT '3-Star',
    is_student_group INTEGER NOT NULL DEFAULT 0,
    estimated_total REAL NOT NULL DEFAULT 0,
    created_by_name TEXT NOT NULL DEFAULT 'Guest Traveler',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS itinerary_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    itinerary_id INTEGER NOT NULL,
    day_number INTEGER NOT NULL CHECK (day_number >= 1),
    time_slot TEXT NOT NULL,
    title TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('Sightseeing', 'Food', 'Adventure', 'Transport', 'Stay', 'Culture')),
    estimated_cost REAL NOT NULL DEFAULT 0 CHECK (estimated_cost >= 0),
    notes TEXT DEFAULT '',
    FOREIGN KEY (itinerary_id) REFERENCES itineraries(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_ref TEXT NOT NULL UNIQUE,
    traveler_name TEXT NOT NULL,
    traveler_email TEXT NOT NULL,
    traveler_phone TEXT NOT NULL,
    booking_type TEXT NOT NULL CHECK (booking_type IN ('package', 'custom')),
    package_id INTEGER,
    itinerary_id INTEGER,
    trip_title TEXT NOT NULL,
    destination TEXT NOT NULL,
    start_date TEXT NOT NULL,
    duration_days INTEGER NOT NULL DEFAULT 3,
    travelers_count INTEGER NOT NULL CHECK (travelers_count >= 1),
    transport_mode TEXT NOT NULL,
    stay_tier TEXT NOT NULL,
    is_student_group INTEGER NOT NULL DEFAULT 0,
    cost_breakdown_json TEXT NOT NULL,
    total_amount REAL NOT NULL,
    status TEXT NOT NULL DEFAULT 'Pending' CHECK (status IN ('Pending', 'Confirmed', 'Cancelled')),
    special_requests TEXT DEFAULT '',
    agent_notes TEXT DEFAULT '',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (package_id) REFERENCES packages(id) ON DELETE SET NULL,
    FOREIGN KEY (itinerary_id) REFERENCES itineraries(id) ON DELETE SET NULL
);
