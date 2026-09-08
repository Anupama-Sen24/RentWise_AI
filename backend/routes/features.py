from statistics import median

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)

from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.database.models import (
    Favorite,
    Property,
    ViewingChecklist,
)

from backend.schemas.property_schema import (
    ChecklistInput,
)

from backend.services.ml_service import (
    predict_batch,
)

from backend.services.scoring import (
    price_per_sqft,
    true_monthly_cost,
)


router = APIRouter(
    tags=["Features"],
)


# ============================================================
# FAVORITES
# ============================================================

@router.post(
    "/favorites/{property_id}"
)
def add_favorite(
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

    existing = (
        db.query(Favorite)
        .filter(
            Favorite.property_id == property_id
        )
        .first()
    )

    if not existing:
        db.add(
            Favorite(
                property_id=property_id
            )
        )
        db.commit()

    return {
        "favorite": True,
        "property_id": property_id,
    }


@router.delete(
    "/favorites/{property_id}"
)
def remove_favorite(
    property_id: int,
    db: Session = Depends(get_db),
):

    existing = (
        db.query(Favorite)
        .filter(
            Favorite.property_id == property_id
        )
        .first()
    )

    if existing:

        db.delete(existing)
        db.commit()

    return {
        "favorite": False,
        "property_id": property_id,
    }


@router.get("/favorites")
def list_favorites(
    db: Session = Depends(get_db),
):

    properties = (
        db.query(Property)
        .join(
            Favorite,
            Favorite.property_id == Property.id,
        )
        .all()
    )

    return [
        {
            "id": prop.id,
            "title": prop.title,
            "location": prop.location,
            "rent": prop.rent,
            "true_monthly_cost":
                true_monthly_cost(prop),
        }
        for prop in properties
    ]


# ============================================================
# CHECKLIST
# ============================================================

@router.get(
    "/checklist/{property_id}"
)
def get_checklist(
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

    row = (
        db.query(ViewingChecklist)
        .filter(
            ViewingChecklist.property_id
            == property_id
        )
        .first()
    )

    if not row:

        row = ViewingChecklist(
            property_id=property_id
        )

        db.add(row)
        db.commit()
        db.refresh(row)

    return {
        "property_id": row.property_id,
        "water_supply": row.water_supply,
        "electricity_meter":
            row.electricity_meter,
        "mobile_network":
            row.mobile_network,
        "leakage_checked":
            row.leakage_checked,
        "parking_checked":
            row.parking_checked,
        "security_checked":
            row.security_checked,
        "landlord_verified":
            row.landlord_verified,
        "notes": row.notes,
    }


@router.put(
    "/checklist/{property_id}"
)
def save_checklist(
    property_id: int,
    payload: ChecklistInput,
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

    row = (
        db.query(ViewingChecklist)
        .filter(
            ViewingChecklist.property_id
            == property_id
        )
        .first()
    )

    if not row:

        row = ViewingChecklist(
            property_id=property_id
        )

        db.add(row)

    for key, value in payload.model_dump().items():
        setattr(
            row,
            key,
            value,
        )

    db.commit()

    return {
        "message":
            "Checklist saved successfully",
        "property_id":
            property_id,
    }


# ============================================================
# MARKET ANALYTICS
# ============================================================

@router.get(
    "/market-analytics"
)
def market_analytics(
    city: str | None = None,
    db: Session = Depends(get_db),
):

    query = db.query(Property)

    if city:

        query = query.filter(
            Property.location.ilike(
                f"%{city}%"
            )
        )

    properties = query.all()

    if not properties:

        return {
            "count": 0,
            "message":
                "No properties found.",
        }

    rents = [
        prop.rent
        for prop in properties
        if prop.rent > 0
    ]

    price_values = [
        price_per_sqft(prop)
        for prop in properties
        if prop.area_sqft > 0
    ]

    by_location = {}
    by_bedrooms = {}

    for prop in properties:

        by_location.setdefault(
            prop.location,
            [],
        ).append(prop.rent)

        by_bedrooms.setdefault(
            str(prop.bedrooms),
            [],
        ).append(prop.rent)

    return {
        "count": len(properties),

        "average_rent":
            round(
                sum(rents) / len(rents),
                2,
            ),

        "median_rent":
            round(
                median(rents),
                2,
            ),

        "min_rent":
            min(rents),

        "max_rent":
            max(rents),

        "average_price_per_sqft":
            round(
                sum(price_values)
                / len(price_values),
                2,
            )
            if price_values
            else 0,

        "by_location": {
            key:
                round(
                    sum(values)
                    / len(values),
                    2,
                )
            for key, values
            in by_location.items()
        },

        "by_bedrooms": {
            key:
                round(
                    sum(values)
                    / len(values),
                    2,
                )
            for key, values
            in by_bedrooms.items()
        },
    }


# ============================================================
# BATCH ANOMALY ANALYSIS
# ============================================================

@router.get(
    "/anomaly-analysis"
)
def anomaly_analysis(
    limit: int = 500,
    db: Session = Depends(get_db),
):

    properties = (
        db.query(Property)
        .limit(limit)
        .all()
    )

    if len(properties) < 50:

        return {
            "results": [],
            "message":
                "At least 50 properties "
                "are required for ML analysis.",
        }

    ml_rows = []

    for prop in properties:

        parts = [
            x.strip()
            for x in (
                prop.location or ""
            ).split(",")
            if x.strip()
        ]

        city = (
            parts[-1]
            if parts
            else "Unknown"
        )

        ml_rows.append(
            {
                "id":
                    prop.id,

                "title":
                    prop.title,

                "location":
                    prop.location,

                "area_sqft":
                    prop.area_sqft,

                "bedrooms":
                    prop.bedrooms,

                "bathrooms":
                    prop.bathrooms,

                "balconies":
                    prop.balconies,

                "area_rate":
                    prop.area_rate,

                "property_type":
                    prop.property_type,

                "city":
                    city,

                "furnished":
                    prop.furnished,

                "rent":
                    prop.rent,
            }
        )

    predictions = predict_batch(
        db,
        ml_rows,
    )

    results = []

    for row, prediction in zip(
        ml_rows,
        predictions,
    ):

        results.append(
            {
                "id":
                    row["id"],

                "title":
                    row["title"],

                "location":
                    row["location"],

                "rent":
                    row["rent"],

                "predicted_fair_rent":
                    prediction[
                        "predicted_fair_rent"
                    ],

                "difference_percent":
                    prediction[
                        "difference_percent"
                    ],

                "status":
                    prediction["status"],

                "anomaly_flag":
                    prediction[
                        "anomaly_flag"
                    ],
            }
        )

    results.sort(
        key=lambda item:
            abs(
                item[
                    "difference_percent"
                ]
            ),
        reverse=True,
    )

    return {
        "count": len(results),
        "results": results,
    }


# ============================================================
# COMPARISON
# ============================================================

@router.post("/compare")
def compare_properties(
    property_ids: list[int],
    db: Session = Depends(get_db),
):

    ids = list(
        dict.fromkeys(
            property_ids
        )
    )[:4]

    properties = (
        db.query(Property)
        .filter(
            Property.id.in_(ids)
        )
        .all()
    )

    return {
        "properties": [
            {
                "id":
                    prop.id,

                "title":
                    prop.title,

                "location":
                    prop.location,

                "rent":
                    prop.rent,

                "maintenance":
                    prop.maintenance,

                "transport_cost":
                    prop.transport_cost,

                "true_monthly_cost":
                    true_monthly_cost(prop),

                "yearly_cost":
                    true_monthly_cost(prop) * 12,

                "price_per_sqft":
                    price_per_sqft(prop),

                "bedrooms":
                    prop.bedrooms,

                "area_sqft":
                    prop.area_sqft,

                "distance_km":
                    prop.distance_km,

                "deposit":
                    prop.deposit,

                "furnished":
                    prop.furnished,

                "bathrooms":
                    prop.bathrooms,

                "balconies":
                    prop.balconies,
            }
            for prop in properties
        ]
    }