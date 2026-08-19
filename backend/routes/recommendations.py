from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.database.models import (
    Favorite,
    Property,
)

from backend.schemas.property_schema import (
    PreferenceInput,
)

from backend.services.ml_service import (
    predict_batch,
)

from backend.services.scoring import (
    price_per_sqft,
    property_score,
    recommendation,
    true_monthly_cost,
    yearly_cost,
)


router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"],
)


# ============================================================
# SAFE CONVERTERS
# ============================================================

def safe_float(
    value,
    default=0.0,
):

    try:
        return float(value)
    except Exception:
        return default


def safe_int(
    value,
    default=0,
):

    try:
        return int(value)
    except Exception:
        return default


def safe_bool(
    value,
    default=False,
):

    try:
        return bool(value)
    except Exception:
        return default


def safe_str(
    value,
    default="",
):

    if value is None:
        return default

    return str(value)


# ============================================================
# RANK
# ============================================================

@router.post("/rank")
def rank_properties(
    payload: PreferenceInput,
    db: Session = Depends(get_db),
):

    # ========================================================
    # BASIC VALUES
    # ========================================================

    budget = safe_float(
        payload.budget
    )

    bedrooms = safe_int(
        payload.bedrooms,
        1,
    )

    city = (
        str(
            payload.preferred_location
        ).strip()
        if payload.preferred_location
        else None
    )

    # ========================================================
    # DATABASE FILTER
    # ========================================================

    query = db.query(
        Property
    )

    # Bedrooms
    query = query.filter(
        Property.bedrooms >= bedrooms
    )

    # Budget
    if budget > 0:

        query = query.filter(
            Property.rent
            <= budget * 1.15
        )

    # City
    if city:

        query = query.filter(
            Property.city.ilike(
                city
            )
        )

    # ========================================================
    # ONLY 300 CANDIDATES
    # ========================================================

    properties = (
        query
        .order_by(
            Property.rent.asc()
        )
        .limit(300)
        .all()
    )

    # ========================================================
    # FALLBACK
    # ========================================================

    if not properties:

        fallback = (
            db.query(
                Property
            )
            .filter(
                Property.bedrooms
                >= bedrooms
            )
        )

        if city:

            fallback = fallback.filter(
                Property.city.ilike(
                    city
                )
            )

        properties = (
            fallback
            .order_by(
                Property.rent.asc()
            )
            .limit(150)
            .all()
        )

    if not properties:

        return {
            "count": 0,
            "results": [],
        }

    # ========================================================
    # FAVORITES
    # ========================================================

    property_ids = [
        prop.id
        for prop in properties
    ]

    favorite_rows = (
        db.query(
            Favorite.property_id
        )
        .filter(
            Favorite.property_id.in_(
                property_ids
            )
        )
        .all()
    )

    favorite_ids = {
        safe_int(
            row[0]
        )
        for row in favorite_rows
    }

    # ========================================================
    # ML INPUT
    # ========================================================

    ml_rows = []

    for prop in properties:

        ml_rows.append(
            {
                "id":
                    safe_int(
                        prop.id
                    ),

                "area_sqft":
                    safe_float(
                        prop.area_sqft
                    ),

                "bedrooms":
                    safe_int(
                        prop.bedrooms,
                        1,
                    ),

                "bathrooms":
                    safe_int(
                        prop.bathrooms,
                        1,
                    ),

                "balconies":
                    safe_int(
                        prop.balconies,
                        0,
                    ),

                "area_rate":
                    safe_float(
                        prop.area_rate
                    ),

                "property_type":
                    safe_str(
                        prop.property_type,
                        "Apartment",
                    ),

                "city":
                    safe_str(
                        prop.city,
                        "Unknown",
                    ),

                "furnished":
                    safe_bool(
                        prop.furnished
                    ),

                "rent":
                    safe_float(
                        prop.rent
                    ),
            }
        )

    # ========================================================
    # BATCH ML
    # ========================================================

    ml_results = predict_batch(
        db,
        ml_rows,
    )

    # ========================================================
    # BUILD RESPONSE
    # ========================================================

    results = []

    for index, prop in enumerate(
        properties
    ):

        ml = {}

        if (
            index < len(
                ml_results
            )
        ):

            ml = ml_results[index]

        monthly_cost = safe_float(
            true_monthly_cost(
                prop
            )
        )

        annual_cost = safe_float(
            yearly_cost(
                prop
            )
        )

        price_sqft = safe_float(
            price_per_sqft(
                prop
            )
        )

        try:

            score = safe_float(
                property_score(
                    prop,
                    payload,
                )
            )

        except Exception:

            score = 0.0

        fair_rent = safe_float(
            ml.get(
                "predicted_fair_rent",
                prop.rent,
            )
        )

        difference = safe_float(
            ml.get(
                "difference_percent",
                0.0,
            )
        )

        deal_status = safe_str(
            ml.get(
                "status",
                "UNKNOWN",
            ),
            "UNKNOWN",
        )

        anomaly_flag = safe_bool(
            ml.get(
                "anomaly_flag",
                False,
            )
        )

        try:

            recommendation_value = (
                recommendation(
                    score,
                    monthly_cost,
                    budget,
                )
            )

        except Exception:

            recommendation_value = (
                "UNKNOWN"
            )

        results.append(
            {
                "id":
                    safe_int(
                        prop.id
                    ),

                "title":
                    safe_str(
                        prop.title,
                        "Rental Property",
                    ),

                "location":
                    safe_str(
                        prop.location,
                        "Unknown",
                    ),

                "city":
                    safe_str(
                        prop.city,
                        "Unknown",
                    ),

                "district":
                    safe_str(
                        prop.district
                    ),

                "state":
                    safe_str(
                        prop.state
                    ),

                "pincode":
                    safe_str(
                        prop.pincode
                    ),

                "property_type":
                    safe_str(
                        prop.property_type,
                        "Apartment",
                    ),

                "bedrooms":
                    safe_int(
                        prop.bedrooms,
                        1,
                    ),

                "bathrooms":
                    safe_int(
                        prop.bathrooms,
                        1,
                    ),

                "balconies":
                    safe_int(
                        prop.balconies,
                        0,
                    ),

                "area_sqft":
                    safe_float(
                        prop.area_sqft
                    ),

                "area_rate":
                    safe_float(
                        prop.area_rate
                    ),

                "rent":
                    safe_float(
                        prop.rent
                    ),

                "maintenance":
                    safe_float(
                        prop.maintenance
                    ),

                "electricity":
                    safe_float(
                        prop.electricity
                    ),

                "internet":
                    safe_float(
                        prop.internet
                    ),

                "transport_cost":
                    safe_float(
                        prop.transport_cost
                    ),

                "deposit":
                    safe_float(
                        prop.deposit
                    ),

                "distance_km":
                    safe_float(
                        prop.distance_km
                    ),

                "furnished":
                    safe_bool(
                        prop.furnished
                    ),

                "amenities":
                    safe_str(
                        prop.amenities
                    ),

                "latitude":
                    (
                        None
                        if prop.latitude is None
                        else safe_float(
                            prop.latitude
                        )
                    ),

                "longitude":
                    (
                        None
                        if prop.longitude is None
                        else safe_float(
                            prop.longitude
                        )
                    ),

                "true_monthly_cost":
                    monthly_cost,

                "yearly_cost":
                    annual_cost,

                "price_per_sqft":
                    price_sqft,

                "score":
                    score,

                "recommendation":
                    safe_str(
                        recommendation_value,
                        "UNKNOWN",
                    ),

                "predicted_fair_rent":
                    fair_rent,

                "difference_percent":
                    difference,

                "deal_status":
                    deal_status,

                "anomaly_flag":
                    anomaly_flag,

                "favorite":
                    bool(
                        prop.id
                        in favorite_ids
                    ),
            }
        )

    # ========================================================
    # SORT
    # ========================================================

    results.sort(
        key=lambda item:
        float(
            item.get(
                "score",
                0,
            )
        ),
        reverse=True,
    )

    # ========================================================
    # TOP 30 ONLY
    # ========================================================

    final_results = results[:30]

    return {
        "count":
            int(
                len(final_results)
            ),

        "results":
            final_results,
    }