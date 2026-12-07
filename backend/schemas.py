"""Pydantic request/response schemas for API validation."""

from typing import List, Optional, Literal
from pydantic import BaseModel, Field


SeasonType = Literal["Summer", "Winter", "Monsoon", "Spring", "All-Season"]
CategoryType = Literal["Sightseeing", "Food", "Adventure", "Transport", "Stay", "Culture"]
BookingStatusType = Literal["Pending", "Confirmed", "Cancelled"]


class ItineraryItemInput(BaseModel):
    day_number: int = Field(..., ge=1, le=30)
    time_slot: str = Field(..., min_length=2, max_length=40)
    title: str = Field(..., min_length=2, max_length=120)
    category: CategoryType = "Sightseeing"
    estimated_cost: float = Field(default=0.0, ge=0)
    notes: str = Field(default="", max_length=300)


class PackageCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=120)
    destination: str = Field(..., min_length=2, max_length=80)
    region: str = Field(..., min_length=2, max_length=80)
    season: SeasonType = "All-Season"
    duration_days: int = Field(..., ge=1, le=30)
    base_price_per_person: float = Field(..., ge=500)
    transport_base: float = Field(default=2500, ge=0)
    stay_per_night: float = Field(default=2400, ge=0)
    activity_bundle: float = Field(default=1500, ge=0)
    description: str = Field(..., min_length=10, max_length=600)
    highlights: List[str] = Field(default_factory=list)
    default_itinerary: List[ItineraryItemInput] = Field(default_factory=list)
    theme_gradient: str = Field(default="linear-gradient(135deg, #0f766e, #14b8a6)")
    is_student_friendly: bool = True


class PackageUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=120)
    destination: Optional[str] = None
    region: Optional[str] = None
    season: Optional[SeasonType] = None
    duration_days: Optional[int] = Field(default=None, ge=1, le=30)
    base_price_per_person: Optional[float] = Field(default=None, ge=500)
    transport_base: Optional[float] = Field(default=None, ge=0)
    stay_per_night: Optional[float] = Field(default=None, ge=0)
    activity_bundle: Optional[float] = Field(default=None, ge=0)
    description: Optional[str] = None
    highlights: Optional[List[str]] = None
    default_itinerary: Optional[List[ItineraryItemInput]] = None
    theme_gradient: Optional[str] = None
    is_student_friendly: Optional[bool] = None
    is_active: Optional[bool] = None


class PricingEstimateRequest(BaseModel):
    duration_days: int = Field(..., ge=1, le=30)
    travelers_count: int = Field(..., ge=1, le=100)
    transport_mode: str = Field(default="Train")
    stay_tier: str = Field(default="3-Star")
    season: SeasonType = "All-Season"
    activities_cost_per_person: float = Field(default=0.0, ge=0)
    is_student_group: bool = False


class ItineraryCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=120)
    destination: str = Field(..., min_length=2, max_length=80)
    season: SeasonType = "All-Season"
    num_days: int = Field(..., ge=1, le=30)
    travelers_count: int = Field(default=2, ge=1, le=100)
    transport_mode: str = Field(default="Train")
    stay_tier: str = Field(default="3-Star")
    is_student_group: bool = False
    created_by_name: str = Field(default="Student Traveler", max_length=80)
    items: List[ItineraryItemInput] = Field(default_factory=list)


class BookingCreate(BaseModel):
    traveler_name: str = Field(..., min_length=2, max_length=80)
    traveler_email: str = Field(..., min_length=5, max_length=120)
    traveler_phone: str = Field(..., min_length=7, max_length=20)
    booking_type: Literal["package", "custom"]
    package_id: Optional[int] = None
    itinerary_id: Optional[int] = None
    trip_title: Optional[str] = None
    destination: Optional[str] = None
    start_date: str = Field(..., min_length=8, max_length=20)
    duration_days: int = Field(default=3, ge=1, le=30)
    travelers_count: int = Field(default=2, ge=1, le=100)
    transport_mode: str = Field(default="Train")
    stay_tier: str = Field(default="3-Star")
    season: SeasonType = "All-Season"
    activities_cost_per_person: float = Field(default=0.0, ge=0)
    is_student_group: bool = False
    special_requests: str = Field(default="", max_length=400)


class BookingStatusUpdate(BaseModel):
    status: BookingStatusType
    agent_notes: str = Field(default="", max_length=400)


class DemoLoginRequest(BaseModel):
    email: str
    password: str
