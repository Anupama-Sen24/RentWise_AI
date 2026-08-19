from __future__ import annotations

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)

from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.database.models import Property
from backend.schemas.property_schema import PropertyCreate


router = APIRouter(
    prefix="/properties",
    tags=["Properties"],
)


# ============================================================
# HELPER: CITY FROM LOCATION
# ============================================================

def derive_city_from_location(
    location: str | None,
) -> str | None:

    if not location:
        return None

    parts = [
        part.strip()
        for part in str(location).split(",")
        if part.strip()
    ]

    if not parts:
        return None

    return parts[-1]


# ============================================================
# GET CITIES
# ============================================================

@router.get("/cities")
def get_cities(
    db: Session = Depends(get_db),
):
    """
    Returns cities from the actual rental database.

    Works even with older database rows where
    Property.city is NULL by deriving the city from
    Property.location.
    """

    rows = (
        db.query(
            Property.city,
            Property.location,
        )
        .all()
    )

    cities = set()

    for city, location in rows:

        # ----------------------------------------------------
        # First preference: explicit city column
        # ----------------------------------------------------

        if city and str(city).strip():

            cities.add(
                str(city).strip()
            )

            continue

        # ----------------------------------------------------
        # Fallback: derive from location
        # Example:
        # "Manewada, Nagpur" -> "Nagpur"
        # ----------------------------------------------------

        derived = (
            derive_city_from_location(
                location
            )
        )

        if derived:

            cities.add(
                derived
            )

    cities = sorted(
        cities,
        key=lambda x: x.lower(),
    )

    return {
        "count": len(cities),
        "cities": cities,
    }


# ============================================================
# GET PROPERTIES
# ============================================================

@router.get("")
def list_properties(
    limit: int = Query(
        default=150,
        ge=1,
        le=1000,
    ),

    offset: int = Query(
        default=0,
        ge=0,
    ),

    city: str | None = Query(
        default=None,
    ),

    district: str | None = Query(
        default=None,
    ),

    state: str | None = Query(
        default=None,
    ),

    min_rent: float | None = Query(
        default=None,
        ge=0,
    ),

    max_rent: float | None = Query(
        default=None,
        ge=0,
    ),

    bedrooms: int | None = Query(
        default=None,
        ge=1,
    ),

    furnished: bool | None = Query(
        default=None,
    ),

    db: Session = Depends(get_db),
):

    query = db.query(Property)

    # --------------------------------------------------------
    # CITY
    # --------------------------------------------------------

    if city and city.strip():

        city_value = city.strip()

        # Existing city column
        city_matches = query.filter(
            Property.city.ilike(
                city_value
            )
        )

        # Fallback location matching
        location_matches = query.filter(
            Property.location.ilike(
                f"%{city_value}%"
            )
        )

        properties_city = city_matches.all()
        properties_location = (
            location_matches.all()
        )

        combined_ids = {
            prop.id
            for prop in (
                properties_city
                + properties_location
            )
        }

        if combined_ids:

            query = query.filter(
                Property.id.in_(
                    combined_ids
                )
            )

        else:

            query = query.filter(
                Property.id == -1
            )

    # --------------------------------------------------------
    # DISTRICT
    # --------------------------------------------------------

    if district and district.strip():

        query = query.filter(
            Property.district.ilike(
                district.strip()
            )
        )

    # --------------------------------------------------------
    # STATE
    # --------------------------------------------------------

    if state and state.strip():

        query = query.filter(
            Property.state.ilike(
                state.strip()
            )
        )

    # --------------------------------------------------------
    # RENT
    # --------------------------------------------------------

    if min_rent is not None:

        query = query.filter(
            Property.rent >= min_rent
        )

    if max_rent is not None:

        query = query.filter(
            Property.rent <= max_rent
        )

    # --------------------------------------------------------
    # BEDROOMS
    # --------------------------------------------------------

    if bedrooms is not None:

        query = query.filter(
            Property.bedrooms >= bedrooms
        )

    # --------------------------------------------------------
    # FURNISHED
    # --------------------------------------------------------

    if furnished is not None:

        query = query.filter(
            Property.furnished == furnished
        )

    # --------------------------------------------------------
    # COUNT
    # --------------------------------------------------------

    total = query.count()

    # --------------------------------------------------------
    # PAGINATION
    # --------------------------------------------------------

    properties = (
        query
        .order_by(Property.id)
        .offset(offset)
        .limit(limit)
        .all()
    )

    # --------------------------------------------------------
    # RESPONSE
    # --------------------------------------------------------

    response_properties = []

    for prop in properties:

        city_value = (
            prop.city
            if prop.city
            else derive_city_from_location(
                prop.location
            )
        )

        response_properties.append(
            {
                "id": prop.id,

                "title":
                    prop.title,

                # LOCATION
                "location":
                    prop.location,

                "city":
                    city_value,

                "district":
                    prop.district,

                "state":
                    prop.state,

                "pincode":
                    prop.pincode,

                # PROPERTY
                "property_type":
                    prop.property_type,

                "bedrooms":
                    prop.bedrooms,

                "bathrooms":
                    prop.bathrooms,

                "balconies":
                    prop.balconies,

                "area_sqft":
                    prop.area_sqft,

                "area_rate":
                    prop.area_rate,

                "furnished":
                    prop.furnished,

                "amenities":
                    prop.amenities,

                # COST
                "rent":
                    prop.rent,

                "maintenance":
                    prop.maintenance,

                "electricity":
                    prop.electricity,

                "internet":
                    prop.internet,

                "transport_cost":
                    prop.transport_cost,

                "deposit":
                    prop.deposit,

                # COMMUTE
                "distance_km":
                    prop.distance_km,

                # MAP
                "latitude":
                    prop.latitude,

                "longitude":
                    prop.longitude,
            }
        )

    return {
        "count":
            len(response_properties),

        "total":
            total,

        "limit":
            limit,

        "offset":
            offset,

        "properties":
            response_properties,
    }


# ============================================================
# GET SINGLE PROPERTY
# ============================================================

@router.get("/{property_id}")
def get_property(
    property_id: int,
    db: Session = Depends(get_db),
):

    prop = (
        db.query(Property)
        .filter(
            Property.id == property_id
        )
        .first()
    )

    if not prop:

        raise HTTPException(
            status_code=404,
            detail="Property not found",
        )

    city_value = (
        prop.city
        if prop.city
        else derive_city_from_location(
            prop.location
        )
    )

    return {
        "id":
            prop.id,

        "title":
            prop.title,

        "location":
            prop.location,

        "city":
            city_value,

        "district":
            prop.district,

        "state":
            prop.state,

        "pincode":
            prop.pincode,

        "property_type":
            prop.property_type,

        "bedrooms":
            prop.bedrooms,

        "bathrooms":
            prop.bathrooms,

        "balconies":
            prop.balconies,

        "area_sqft":
            prop.area_sqft,

        "area_rate":
            prop.area_rate,

        "furnished":
            prop.furnished,

        "amenities":
            prop.amenities,

        "rent":
            prop.rent,

        "maintenance":
            prop.maintenance,

        "electricity":
            prop.electricity,

        "internet":
            prop.internet,

        "transport_cost":
            prop.transport_cost,

        "deposit":
            prop.deposit,

        "distance_km":
            prop.distance_km,

        "latitude":
            prop.latitude,

        "longitude":
            prop.longitude,
    }


# ============================================================
# CREATE PROPERTY
# ============================================================

@router.post("")
def create_property(
    payload: PropertyCreate,
    db: Session = Depends(get_db),
):

    prop = Property(
        title=payload.title,
        location=payload.location,

        city=payload.city,
        district=payload.district,
        state=payload.state,
        pincode=payload.pincode,

        property_type=payload.property_type,

        bedrooms=payload.bedrooms,

        bathrooms=payload.bathrooms,

        balconies=payload.balconies,

        area_sqft=payload.area_sqft,

        area_rate=payload.area_rate,

        furnished=payload.furnished,

        amenities=payload.amenities,

        rent=payload.rent,

        maintenance=payload.maintenance,

        electricity=payload.electricity,

        internet=payload.internet,

        transport_cost=payload.transport_cost,

        deposit=payload.deposit,

        distance_km=payload.distance_km,

        latitude=payload.latitude,

        longitude=payload.longitude,
    )

    try:

        db.add(prop)

        db.commit()

        db.refresh(prop)

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=(
                "Could not create property."
            ),
        )

    return {
        "message":
            "Property created successfully",

        "property": {
            "id":
                prop.id,

            "title":
                prop.title,

            "location":
                prop.location,

            "city":
                prop.city,

            "district":
                prop.district,

            "state":
                prop.state,

            "pincode":
                prop.pincode,

            "rent":
                prop.rent,
        },
    }


# ============================================================
# DELETE PROPERTY
# ============================================================

@router.delete("/{property_id}")
def delete_property(
    property_id: int,
    db: Session = Depends(get_db),
):

    prop = (
        db.query(Property)
        .filter(
            Property.id == property_id
        )
        .first()
    )

    if not prop:

        raise HTTPException(
            status_code=404,
            detail="Property not found",
        )

    try:

        db.delete(prop)

        db.commit()

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=(
                "Could not delete property."
            ),
        )

    return {
        "message":
            "Property deleted successfully",

        "property_id":
            property_id,
    }