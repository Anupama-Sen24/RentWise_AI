from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.services.ml_service import (
    model_summary,
    predict_deal,
    predict_fair_rent,
    train_model,
)


router = APIRouter(
    prefix="/ml",
    tags=["Machine Learning"],
)


@router.get("/status")
def ml_status(
    db: Session = Depends(get_db),
):

    return model_summary(db)


@router.post("/train")
def train_ml_model(
    db: Session = Depends(get_db),
):

    train_model(db)

    return model_summary(db)


@router.post("/fair-rent")
def fair_rent(
    payload: dict,
    db: Session = Depends(get_db),
):

    return {
        "predicted_fair_rent":
            predict_fair_rent(
                db,
                payload,
            )
    }


@router.post("/deal-analysis")
def deal_analysis(
    payload: dict,
    db: Session = Depends(get_db),
):

    return predict_deal(
        db,
        payload,
    )