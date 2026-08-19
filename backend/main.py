from fastapi import (
    Depends,
    FastAPI,
)
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from backend.database.database import (
    get_db,
    init_db,
)

from backend.services.data_loader import (
    import_dataset_if_needed,
)

from backend.services.location_service import (
    search_location,
)

from backend.routes import (
    analysis,
    features,
    ml,
    properties,
    recommendations,
)


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

init_db()


# ============================================================
# IMPORT RENTAL DATA
# ============================================================

import_dataset_if_needed()


# ============================================================
# FASTAPI APP
# ============================================================

app = FastAPI(
    title="RentWise AI API",
    description=(
        "AI-powered rental property decision "
        "assistant with recommendations, "
        "market analytics, ML and location intelligence."
    ),
    version="6.2.0",
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# ROUTERS
# ============================================================

app.include_router(
    properties.router
)

app.include_router(
    analysis.router
)

app.include_router(
    recommendations.router
)

app.include_router(
    features.router
)

app.include_router(
    ml.router
)


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():

    return {
        "message":
            "Welcome to RentWise AI",

        "docs":
            "/docs",

        "version":
            "6.2.0",
    }


# ============================================================
# HEALTH
# ============================================================

@app.get("/health")
def health():

    return {
        "status":
            "healthy",

        "database":
            "sqlite",

        "service":
            "rentwise-api",
    }


# ============================================================
# LOCATION SEARCH
# ============================================================

@app.get("/locations/search")
def location_search(
    query: str,
    limit: int = 20,
    db: Session = Depends(get_db),
):

    query = str(
        query
    ).strip()

    if not query:

        return {
            "query": "",
            "count": 0,
            "results": [],
        }

    limit = max(
        1,
        min(limit, 100),
    )

    results = search_location(
        db=db,
        query=query,
        limit=limit,
    )

    return {
        "query":
            query,

        "count":
            len(results),

        "results":
            results,
    }