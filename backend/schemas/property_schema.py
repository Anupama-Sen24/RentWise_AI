from pydantic import BaseModel, Field


class PropertyCreate(BaseModel):
    title: str
    location: str

    city: str | None = None
    district: str | None = None
    state: str | None = None
    pincode: str | None = None

    property_type: str = "Apartment"

    bedrooms: int = Field(
        default=1,
        ge=1,
    )

    bathrooms: int = Field(
        default=1,
        ge=1,
    )

    balconies: int = Field(
        default=0,
        ge=0,
    )

    area_sqft: float = Field(
        gt=0,
    )

    rent: float = Field(
        gt=0,
    )

    maintenance: float = Field(
        default=0,
        ge=0,
    )

    electricity: float = Field(
        default=0,
        ge=0,
    )

    internet: float = Field(
        default=0,
        ge=0,
    )

    transport_cost: float = Field(
        default=0,
        ge=0,
    )

    deposit: float = Field(
        default=0,
        ge=0,
    )

    distance_km: float = Field(
        default=0,
        ge=0,
    )

    furnished: bool = False

    amenities: str = ""

    area_rate: float = Field(
        default=0,
        ge=0,
    )

    latitude: float | None = None
    longitude: float | None = None


class PreferenceInput(BaseModel):
    budget: float = Field(
        gt=0,
    )

    bedrooms: int = Field(
        default=1,
        ge=1,
    )

    preferred_location: str | None = None

    max_distance_km: float = Field(
        default=10,
        ge=0,
    )

    furnished_required: bool = False


class ChecklistInput(BaseModel):
    water_supply: bool = False

    electricity_meter: bool = False

    mobile_network: bool = False

    leakage_checked: bool = False

    parking_checked: bool = False

    security_checked: bool = False

    landlord_verified: bool = False

    notes: str = ""