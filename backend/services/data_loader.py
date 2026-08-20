from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

import pandas as pd

from backend.database.database import SessionLocal
from backend.database.models import Property


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(
    __file__
).resolve().parents[2]

DATA_DIR = (
    BASE_DIR / "data"
)


# ============================================================
# DEPLOYMENT DATASET
# ============================================================

PRIMARY_DATASET = (
    DATA_DIR
    / "India_Rental_Expanded.csv"
)

FALLBACK_DATASET = (
    DATA_DIR
    / "House_Rent_Dataset.csv"
)


# ============================================================
# DISCOVER DATASETS
# ============================================================

def discover_datasets() -> list[Path]:
    """
    Deployment-safe dataset selection.

    Priority:

        1. India_Rental_Expanded.csv
        2. House_Rent_Dataset.csv

    We intentionally DO NOT load every *_rent.csv file
    during Render startup.

    This prevents very large startup imports.
    """

    datasets: list[Path] = []

    # --------------------------------------------------------
    # Primary dataset
    # --------------------------------------------------------

    if PRIMARY_DATASET.exists():

        datasets.append(
            PRIMARY_DATASET
        )

    # --------------------------------------------------------
    # Fallback dataset
    # --------------------------------------------------------

    elif FALLBACK_DATASET.exists():

        datasets.append(
            FALLBACK_DATASET
        )

    # --------------------------------------------------------
    # Diagnostics
    # --------------------------------------------------------

    print(
        "[RentWise] Deployment datasets:"
    )

    for path in datasets:

        print(
            f"  - {path.name}"
        )

    if not datasets:

        print(
            "[RentWise] WARNING: "
            "No deployment dataset found."
        )

    return datasets


# ============================================================
# NORMALIZE COLUMN NAME
# ============================================================

def normalize_column_name(
    value: str,
) -> str:

    return (
        str(value)
        .strip()
        .lower()
        .replace("\ufeff", "")
        .replace(" ", "")
        .replace("_", "")
        .replace("-", "")
        .replace("/", "")
        .replace("(", "")
        .replace(")", "")
        .replace(".", "")
    )


# ============================================================
# FIND COLUMN
# ============================================================

def find_column(
    df: pd.DataFrame,
    candidates: list[str],
) -> Optional[str]:

    normalized = {
        normalize_column_name(column):
            column
        for column in df.columns
    }

    # Exact
    for candidate in candidates:

        key = normalize_column_name(
            candidate
        )

        if key in normalized:

            return normalized[
                key
            ]

    # Partial
    for candidate in candidates:

        key = normalize_column_name(
            candidate
        )

        for normalized_key, original in (
            normalized.items()
        ):

            if (
                key in normalized_key
                or normalized_key in key
            ):

                return original

    return None


# ============================================================
# CITY FROM FILE NAME
# ============================================================

def city_from_filename(
    path: Path,
) -> Optional[str]:

    stem = path.stem

    if not stem.lower().endswith(
        "_rent"
    ):

        return None

    city = stem[
        :-len("_rent")
    ]

    city = (
        city
        .replace("_", " ")
        .replace("-", " ")
        .strip()
    )

    return city or None


# ============================================================
# CLEAN TEXT
# ============================================================

def clean_text(
    value,
    default="Unknown",
):

    if pd.isna(value):

        return default

    value = str(
        value
    ).strip()

    return (
        value
        if value
        else default
    )


# ============================================================
# CLEAN NUMBER
# ============================================================

def clean_number(
    value,
    default=0.0,
):

    if pd.isna(value):

        return default

    try:

        text = (
            str(value)
            .strip()
            .replace(",", "")
            .replace("₹", "")
            .replace("Rs.", "")
            .replace("Rs", "")
            .replace("INR", "")
        )

        match = re.search(
            r"-?\d+(?:\.\d+)?",
            text,
        )

        if not match:

            return default

        return float(
            match.group(0)
        )

    except Exception:

        return default


# ============================================================
# CLEAN INTEGER
# ============================================================

def clean_int(
    value,
    default=1,
):

    if pd.isna(value):

        return default

    try:

        text = str(
            value
        ).strip()

        match = re.search(
            r"\d+(?:\.\d+)?",
            text,
        )

        if not match:

            return default

        return max(
            1,
            int(
                float(
                    match.group(0)
                )
            ),
        )

    except Exception:

        return default


# ============================================================
# CLEAN FURNISHING
# ============================================================

def clean_furnished(
    value,
):

    if pd.isna(value):

        return False

    text = (
        str(value)
        .strip()
        .lower()
    )

    if "unfurnished" in text:

        return False

    if (
        "furnished" in text
        or "semi" in text
        or text in (
            "yes",
            "true",
            "1",
        )
    ):

        return True

    return False


# ============================================================
# NORMALIZE DATASET
# ============================================================

def normalize_dataset(
    df: pd.DataFrame,
    source_path: Path,
) -> pd.DataFrame:

    source_name = source_path.name

    print(
        f"[RentWise] Reading: "
        f"{source_name}"
    )

    df = df.copy()

    df.columns = [
        str(column)
        .strip()
        .replace("\ufeff", "")
        for column in df.columns
    ]

    print(
        "[RentWise] Columns:"
    )

    print(
        list(df.columns)
    )

    # ========================================================
    # FIND COLUMNS
    # ========================================================

    city_col = find_column(
        df,
        [
            "city",
            "city_name",
            "cityname",
        ],
    )

    locality_col = find_column(
        df,
        [
            "locality",
            "area locality",
            "area_locality",
            "arealocality",
            "location",
            "address",
            "society",
        ],
    )

    rent_col = find_column(
        df,
        [
            "rent",
            "monthly rent",
            "monthly_rent",
            "rent price",
            "rent_price",
            "price",
        ],
    )

    area_col = find_column(
        df,
        [
            "area",
            "size",
            "area sqft",
            "area_sqft",
            "areasqft",
            "carpet area",
            "carpet_area",
        ],
    )

    bedroom_col = find_column(
        df,
        [
            "bhk",
            "bed",
            "beds",
            "bedroom",
            "bedrooms",
        ],
    )

    bathroom_col = find_column(
        df,
        [
            "bath",
            "baths",
            "bathroom",
            "bathrooms",
        ],
    )

    balconies_col = find_column(
        df,
        [
            "balcony",
            "balconies",
        ],
    )

    furnishing_col = find_column(
        df,
        [
            "furnishing",
            "furnishing status",
            "furnishing_status",
            "furnished",
        ],
    )

    property_type_col = find_column(
        df,
        [
            "property type",
            "property_type",
            "propertytype",
            "house type",
            "house_type",
            "type",
        ],
    )

    area_rate_col = find_column(
        df,
        [
            "area rate",
            "area_rate",
            "price per sqft",
            "price_per_sqft",
        ],
    )

    filename_city = city_from_filename(
        source_path
    )

    # ========================================================
    # VALIDATION
    # ========================================================

    missing = []

    if rent_col is None:

        missing.append(
            "rent"
        )

    if area_col is None:

        missing.append(
            "area"
        )

    if bedroom_col is None:

        missing.append(
            "bedrooms/BHK"
        )

    if (
        city_col is None
        and filename_city is None
    ):

        missing.append(
            "city"
        )

    if missing:

        raise ValueError(
            (
                f"Dataset '{source_name}' "
                f"missing fields: {missing}"
            )
        )

    # ========================================================
    # NORMALIZED FRAME
    # ========================================================

    result = pd.DataFrame(
        index=df.index
    )

    # --------------------------------------------------------
    # CITY
    # --------------------------------------------------------

    if city_col:

        result["city"] = (
            df[city_col]
            .apply(
                clean_text
            )
        )

    else:

        result["city"] = (
            filename_city
        )

    # --------------------------------------------------------
    # LOCALITY
    # --------------------------------------------------------

    if locality_col:

        result["locality"] = (
            df[locality_col]
            .apply(
                clean_text,
                args=("Unknown",),
            )
        )

    else:

        result["locality"] = (
            result["city"]
        )

    # --------------------------------------------------------
    # RENT
    # --------------------------------------------------------

    result["rent"] = (
        df[rent_col]
        .apply(
            clean_number
        )
    )

    # --------------------------------------------------------
    # AREA
    # --------------------------------------------------------

    result["area_sqft"] = (
        df[area_col]
        .apply(
            clean_number
        )
    )

    # --------------------------------------------------------
    # BEDROOMS
    # --------------------------------------------------------

    result["bedrooms"] = (
        df[bedroom_col]
        .apply(
            clean_int,
            args=(1,),
        )
    )

    # --------------------------------------------------------
    # BATHROOMS
    # --------------------------------------------------------

    if bathroom_col:

        result["bathrooms"] = (
            df[bathroom_col]
            .apply(
                clean_int,
                args=(1,),
            )
        )

    else:

        result["bathrooms"] = 1

    # --------------------------------------------------------
    # BALCONIES
    # --------------------------------------------------------

    if balconies_col:

        result["balconies"] = (
            df[balconies_col]
            .apply(
                clean_int,
                args=(0,),
            )
        )

    else:

        result["balconies"] = 0

    # --------------------------------------------------------
    # FURNISHING
    # --------------------------------------------------------

    if furnishing_col:

        result["furnished"] = (
            df[furnishing_col]
            .apply(
                clean_furnished
            )
        )

    else:

        result["furnished"] = False

    # --------------------------------------------------------
    # PROPERTY TYPE
    # --------------------------------------------------------

    if property_type_col:

        result["property_type"] = (
            df[property_type_col]
            .apply(
                clean_text,
                args=("Apartment",),
            )
        )

    else:

        result["property_type"] = (
            "Apartment"
        )

    # --------------------------------------------------------
    # AREA RATE
    # --------------------------------------------------------

    if area_rate_col:

        result["area_rate"] = (
            df[area_rate_col]
            .apply(
                clean_number
            )
        )

    else:

        safe_area = (
            result["area_sqft"]
            .replace(
                0,
                pd.NA,
            )
        )

        result["area_rate"] = (
            result["rent"]
            / safe_area
        ).fillna(0)

    # ========================================================
    # LOCATION / TITLE
    # ========================================================

    result["location"] = (
        result["locality"].astype(str)
        + ", "
        + result["city"].astype(str)
    )

    result["title"] = (
        result["bedrooms"].astype(str)
        + " BHK "
        + result["property_type"].astype(str)
        + " - "
        + result["locality"].astype(str)
        + ", "
        + result["city"].astype(str)
    )

    # ========================================================
    # OPTIONAL FIELDS
    # ========================================================

    result["maintenance"] = 0.0

    result["electricity"] = 0.0

    result["internet"] = 0.0

    result["transport_cost"] = 0.0

    result["deposit"] = 0.0

    result["distance_km"] = 0.0

    result["amenities"] = ""

    result["latitude"] = None

    result["longitude"] = None

    # ========================================================
    # FILTER INVALID
    # ========================================================

    result = result[
        (result["rent"] > 0)
        &
        (result["area_sqft"] > 0)
        &
        (result["bedrooms"] > 0)
    ].copy()

    # ========================================================
    # DEDUPLICATE
    # ========================================================

    result = (
        result
        .drop_duplicates()
        .reset_index(
            drop=True
        )
    )

    print(
        f"[RentWise] {source_name}: "
        f"{len(result)} valid records"
    )

    return result


# ============================================================
# LOAD ALL DEPLOYMENT DATA
# ============================================================

def load_all_rental_data():

    datasets = (
        discover_datasets()
    )

    if not datasets:

        raise FileNotFoundError(
            (
                "No deployment rental dataset "
                f"found in {DATA_DIR}"
            )
        )

    frames = []

    for dataset_path in datasets:

        try:

            raw_df = pd.read_csv(
                dataset_path,
                low_memory=False,
            )

            normalized = (
                normalize_dataset(
                    raw_df,
                    dataset_path,
                )
            )

            if not normalized.empty:

                frames.append(
                    normalized
                )

        except Exception as exc:

            print(
                (
                    f"[RentWise] Failed to load "
                    f"{dataset_path.name}: "
                    f"{exc}"
                )
            )

    if not frames:

        raise ValueError(
            "No valid rental data could be loaded."
        )

    combined = pd.concat(
        frames,
        ignore_index=True,
    )

    combined = (
        combined
        .drop_duplicates(
            subset=[
                "title",
                "rent",
                "area_sqft",
                "city",
            ]
        )
        .reset_index(
            drop=True
        )
    )

    cities = sorted(
        {
            str(city).strip()
            for city in (
                combined["city"]
                .dropna()
                .tolist()
            )
            if str(city).strip()
        },
        key=lambda value:
            value.lower(),
    )

    print()
    print(
        "[RentWise] FINAL DATASET SUMMARY"
    )

    print(
        f"Total properties: "
        f"{len(combined)}"
    )

    print(
        f"Total cities: "
        f"{len(cities)}"
    )

    print(
        cities
    )

    return combined


# ============================================================
# DATABASE IMPORT
# ============================================================

def import_dataset_if_needed():

    db = SessionLocal()

    try:

        existing_count = (
            db.query(
                Property
            ).count()
        )

        # ----------------------------------------------------
        # Existing database
        # ----------------------------------------------------

        if existing_count > 0:

            print(
                "[RentWise] Database already contains "
                f"{existing_count} properties."
            )

            stored_cities = sorted(
                {
                    str(row[0]).strip()
                    for row in (
                        db.query(
                            Property.city
                        )
                        .filter(
                            Property.city.isnot(None)
                        )
                        .distinct()
                        .all()
                    )
                    if row[0]
                },
                key=lambda value:
                    value.lower(),
            )

            print(
                "[RentWise] Database cities:"
            )

            print(
                stored_cities
            )

            return

        # ----------------------------------------------------
        # Load data
        # ----------------------------------------------------

        combined = (
            load_all_rental_data()
        )

        records = []

        # ----------------------------------------------------
        # Convert to ORM
        # ----------------------------------------------------

        for _, row in (
            combined.iterrows()
        ):

            records.append(
                Property(

                    title=str(
                        row["title"]
                    ),

                    location=str(
                        row["location"]
                    ),

                    city=str(
                        row["city"]
                    ),

                    district=None,

                    state=None,

                    pincode=None,

                    property_type=str(
                        row["property_type"]
                    ),

                    bedrooms=int(
                        row["bedrooms"]
                    ),

                    bathrooms=int(
                        row["bathrooms"]
                    ),

                    balconies=int(
                        row["balconies"]
                    ),

                    area_sqft=float(
                        row["area_sqft"]
                    ),

                    area_rate=float(
                        row["area_rate"]
                    ),

                    furnished=bool(
                        row["furnished"]
                    ),

                    amenities=str(
                        row.get(
                            "amenities",
                            "",
                        )
                    ),

                    rent=float(
                        row["rent"]
                    ),

                    maintenance=0.0,

                    electricity=0.0,

                    internet=0.0,

                    transport_cost=0.0,

                    deposit=0.0,

                    distance_km=0.0,

                    latitude=None,

                    longitude=None,
                )
            )

        # ----------------------------------------------------
        # Bulk insert
        # ----------------------------------------------------

        print(
            "[RentWise] Inserting "
            f"{len(records)} properties..."
        )

        db.bulk_save_objects(
            records
        )

        db.commit()

        print(
            "[RentWise] Dataset import complete."
        )

    except Exception:

        db.rollback()

        raise

    finally:

        db.close()