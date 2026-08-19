from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)

from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.database.models import Property

from backend.services.scoring import (
    affordability_label,
    price_per_sqft,
    true_monthly_cost,
    yearly_cost,
)


router = APIRouter(
    prefix="/analysis",
    tags=["Analysis"],
)


@router.get(
    "/affordability/{property_id}"
)
def affordability(
    property_id: int,
    income: float,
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

    cost = true_monthly_cost(
        prop
    )

    ratio = (
        cost / income * 100
        if income > 0
        else 0
    )

    return {
        "property_id":
            property_id,

        "true_monthly_cost":
            cost,

        "yearly_cost":
            yearly_cost(prop),

        "ratio_percent":
            round(
                ratio,
                2,
            ),

        "status":
            affordability_label(
                cost,
                income,
            ),
    }


@router.get(
    "/property/{property_id}"
)
def property_analysis(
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

    return {
        "id":
            prop.id,

        "title":
            prop.title,

        "true_monthly_cost":
            true_monthly_cost(prop),

        "yearly_cost":
            yearly_cost(prop),

        "price_per_sqft":
            price_per_sqft(prop),

        "rent":
            prop.rent,

        "area_sqft":
            prop.area_sqft,
    }