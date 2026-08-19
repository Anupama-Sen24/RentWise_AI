from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from backend.database.database import (
    get_db,
    init_db,
)

from backend.routes import (
    analysis,
    features,
    ml,
    properties,
    recommendations,
)

from backend.services.data_loader import (
    import_dataset_if_needed,
)

from backend.services.location_service import (
    search_location,
)


# ============================================================
# LIFESPAN
# ============================================================

@asynccontextmanager
async def lifespan(
    app: FastAPI,
):
    """
    FastAPI startup/shutdown lifecycle.

    Database and dataset initialization happen here,
    not while importing backend.main.
    """

    print(
        "[RentWise] Starting backend..."
    )

    try:

        print(
            "[RentWise] Initializing database..."
        )

        init_db()

        print(
            "[RentWise] Importing/checking rental data..."
        )

        import_dataset_if_needed()

        print(
            "[RentWise] Backend initialization complete."
        )

    except Exception as exc:

        print(
            "[RentWise] Startup initialization error:"
        )

        print(
            repr(exc)
        )

        # Do not silently hide startup errors.
        raise

    yield

    print(
        "[RentWise] Backend shutting down."
    )


# ============================================================
# FASTAPI APP
# ============================================================

app = FastAPI(
    title="RentWise AI API",
    description=(
        "AI-powered rental property decision "
        "assistant with recommendations, "
        "market analytics and ML."
    ),
    version="7.1.0",
    lifespan=lifespan,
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

        "health":
            "/health",

        "version":
            "7.1.0",
    }


# ============================================================
# HEALTH
# ============================================================

@app.get("/health")
def health():

    return {
        "status":
            "healthy",

        "service":
            "rentwise-api",

        "database":
            "sqlite",

        "version":
            "7.1.0",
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
            "query":
                "",

            "count":
                0,

            "results":
                [],
        }

    safe_limit = max(
        1,
        min(
            int(limit),
            100,
        ),
    )

    results = search_location(
        db=db,
        query=query,
        limit=safe_limit,
    )

    return {
        "query":
            query,

        "count":
            len(results),

        "results":
            results,
    }
