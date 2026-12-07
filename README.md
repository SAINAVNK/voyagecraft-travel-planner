# VoyageCraft — Travel Agent & Trip Planner Application

A full-stack **Travel Agent & Trip Planner** web application built following the **CRAFT Framework (Domain #10)** specification. Enables travelers and student tour groups to discover curated holiday packages, construct day-by-day custom itineraries, estimate real-time budgets, submit booking requests, and manage packages via an Agent Dashboard.

---

## Key Features

- **Destination Search & Multi-Criteria Filtering**: Filter curated holiday packages by keyword/destination, season (`Winter`, `Summer`, `Monsoon`, `Spring`, `All-Season`), maximum per-person budget, trip duration, and student-group suitability.
- **Interactive Day-Wise Itinerary Builder**: Load any curated package as a customizable template or plan from scratch—add/remove days, schedule time-slotted activities by category (`Sightseeing`, `Adventure`, `Food`, `Culture`, `Transport`, `Stay`), and save itineraries to SQLite.
- **Dynamic Cost Estimator Engine**: Real-time backend pricing engine calculating Transport + Double-Occupancy Stay + Activities + Seasonality Multiplier (`+12%` Winter peak, `-10%` Monsoon off-peak) − Student/Group Discounts (up to `12%`) + `5%` GST.
- **Booking Request Workflow**: End-to-end booking creation for both curated packages and saved custom itineraries with auto-generated booking reference IDs (`VC-YYYY-XXXX`) and live status tracking (`Pending`, `Confirmed`, `Cancelled`).
- **Agent Package-Management Dashboard**: KPI summary cards (Active Packages, Pending Requests, Confirmed Revenue, Total Travelers), full package publishing & deletion, and one-click booking confirmation/cancellation.

---

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend API** | Python 3.10+, FastAPI, Pydantic v2, Uvicorn |
| **Database** | SQLite3 (auto-initialized & seeded from `docs/schema.sql`) |
| **Frontend** | Semantic HTML5, Modern CSS3 (Responsive Grid/Flexbox), Modular Vanilla ES6 JS |
| **API Docs** | Auto-generated Interactive Swagger UI (`/docs`) & ReDoc (`/redoc`) |

---

## Project Structure

```text
voyagecraft-travel-planner/
├── backend/
│   ├── main.py              # FastAPI app entrypoint & static frontend mounting
│   ├── database.py          # SQLite connection, schema init & sample data seeding
│   ├── pricing.py           # Deterministic trip cost estimator engine
│   ├── schemas.py           # Pydantic request validation models
│   └── routes/
│       ├── packages.py      # Package search, filter & Agent CRUD endpoints
│       ├── itineraries.py   # Custom itinerary CRUD & /api/pricing/estimate
│       └── bookings.py      # Booking workflow & Agent KPI stats endpoints
├── frontend/
│   ├── index.html           # Multi-view SPA shell (Explore, Builder, Bookings, Agent)
│   ├── css/
│   │   └── styles.css       # Responsive Travel-Tech UI stylesheet
│   └── js/
│       ├── api.js           # Centralized fetch wrapper & INR currency formatter
│       ├── app.js           # Tab navigation & module wiring
│       ├── packages.js      # Package explorer & multi-filter logic
│       ├── itinerary.js     # Day-wise itinerary builder & live cost preview
│       ├── bookings.js      # Booking request modal & status tracker
│       └── agent.js         # Agent KPI dashboard, package publishing & approvals
├── docs/
│   └── schema.sql           # Normalized SQLite relational database schema
├── tests/
│   └── test_app.py          # Automated unit tests for pricing & database seeding
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Relational Database Schema

Five normalized tables with foreign-key enforcement (`PRAGMA foreign_keys = ON`):
1. `users` — Demo traveler and travel agent accounts.
2. `packages` — Curated holiday packages with base cost metrics, highlights, and default day-wise templates.
3. `itineraries` — Custom traveler trip plans and travel configuration.
4. `itinerary_items` — Individual day-wise activities linked to `itineraries(id)` with `ON DELETE CASCADE`.
5. `bookings` — Booking requests linked to either `packages(id)` or `itineraries(id)`, storing the frozen itemized cost breakdown and workflow status.

---

## REST API Endpoints

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/api/packages` | List & filter packages (`q`, `season`, `max_budget`, `max_days`, `student_only`) |
| `POST` | `/api/packages` | Publish a new holiday package (Agent) |
| `PUT` | `/api/packages/{id}` | Update package pricing, season, or details (Agent) |
| `DELETE` | `/api/packages/{id}` | Remove a package (Agent) |
| `POST` | `/api/pricing/estimate` | Compute itemized trip budget breakdown |
| `GET` / `POST` | `/api/itineraries` | Retrieve or save custom day-wise itineraries |
| `DELETE` | `/api/itineraries/{id}` | Delete a saved itinerary |
| `GET` / `POST` | `/api/bookings` | List bookings or submit a new booking request |
| `PATCH` | `/api/bookings/{id}/status` | Confirm or cancel a booking request (Agent) |
| `GET` | `/api/agent/stats` | Retrieve Agent dashboard KPIs & revenue totals |

---

## Local Setup & Execution (VS Code / Windows / macOS / Linux)

1. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   uvicorn backend.main:app --reload
   ```

4. **Open in browser**
   - **Web App:** `http://127.0.0.1:8000`
   - **Interactive Swagger API Docs:** `http://127.0.0.1:8000/docs`

5. **Run automated tests**
   ```bash
   python -m unittest discover -s tests -v
   ```

---

## Educational Disclaimer
All destinations, prices, packages, and bookings in this prototype are simulated for academic demonstration purposes. No real payment gateways or external booking APIs are connected.
