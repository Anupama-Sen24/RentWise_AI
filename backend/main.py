from __future__ import annotations

import asyncio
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
# BACKGROUND DATA INITIALIZATION
# ============================================================

async def initialize_backend_data():
    """
    Heavy database/dataset initialization runs in a
    background thread so FastAPI can become ready first.
    """

    try:

        print(
            "[RentWise] Background initialization started..."
        )

        # Heavy functions run outside the event loop
        await asyncio.to_thread(
            init_db
        )

        print(
            "[RentWise] Database initialized."
        )

        await asyncio.to_thread(
            import_dataset_if_needed
        )

        print(
            "[RentWise] Dataset initialization complete."
        )

    except Exception as exc:

        print(
            "[RentWise] Background initialization failed:"
        )

        print(
            repr(exc)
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

    Only lightweight DB table creation happens before the
    application becomes ready.

    Heavy CSV/database import runs in the background.
    """

    print(
        "[RentWise] Starting FastAPI..."
    )

    # --------------------------------------------------------
    # Lightweight DB initialization
    # --------------------------------------------------------

    try:

        init_db()

        print(
            "[RentWise] Database tables ready."
        )

    except Exception as exc:

        print(
            "[RentWise] Database initialization failed:"
        )

        print(
            repr(exc)
        )

        raise

    # --------------------------------------------------------
    # Start heavy data initialization in background
    # --------------------------------------------------------

    background_task = asyncio.create_task(
        initialize_backend_data()
    )

    print(
        "[RentWise] FastAPI is ready."
    )

    # --------------------------------------------------------
    # Give control back to Uvicorn immediately
    # --------------------------------------------------------

    yield

    # --------------------------------------------------------
    # Shutdown
    # --------------------------------------------------------

    if not background_task.done():

        background_task.cancel()

        try:

            await background_task

        except asyncio.CancelledError:

            pass

    print(
        "[RentWise] FastAPI shutdown complete."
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
    version="7.2.0",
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
# ROOT ENDPOINT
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
            "7.2.0",
    }


# ============================================================
# HEALTH ENDPOINT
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
            "7.2.0",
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