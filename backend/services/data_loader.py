from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

import pandas as pd

from backend.database.database import SessionLocal
from backend.database.models import Property


# ============================================================
# PATH CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data"


# ============================================================
# DATASET DISCOVERY
# ============================================================

def discover_datasets() -> list[Path]:
    """
    Discover all rental datasets that RentWise should import.

    Supported:
        House_Rent_Dataset.csv
        India_Rental_Expanded.csv
        Ahmedabad_rent.csv
        Bangalore_rent.csv
        Chennai_rent.csv
        Delhi_rent.csv
        Hyderabad_rent.csv
        Kolkata_rent.csv
        Mumbai_rent.csv
        Pune_rent.csv
        Durgapur_rent.csv
        Asansol_rent.csv
        etc.

    Important:
        Metro_Cities_Rent.csv is intentionally ignored because
        city-wise files and the expanded dataset are preferred.
    """

    datasets: list[Path] = []

    # --------------------------------------------------------
    # Main dataset
    # --------------------------------------------------------

    main_file = (
        DATA_DIR / "House_Rent_Dataset.csv"
    )

    if main_file.exists():
        datasets.append(main_file)

    # --------------------------------------------------------
    # Expanded India-wide rental dataset
    # --------------------------------------------------------

    expanded_file = (
        DATA_DIR / "India_Rental_Expanded.csv"
    )

    if expanded_file.exists():
        datasets.append(expanded_file)

    # --------------------------------------------------------
    # City-wise rental datasets
    # --------------------------------------------------------

    city_files = sorted(
        DATA_DIR.glob("*_rent.csv"),
        key=lambda path: path.name.lower(),
    )

    for file in city_files:

        if file not in datasets:
            datasets.append(file)

    # --------------------------------------------------------
    # Print discovered files
    # --------------------------------------------------------

    print()
    print("=" * 70)
    print("[RentWise] Discovered rental datasets:")

    for file in datasets:
        print(f"  - {file.name}")

    print("=" * 70)

    return datasets


# ============================================================
# COLUMN NAME NORMALIZATION
# ============================================================

def normalize_column_name(
    value: str,
) -> str:
    """
    Convert different column formats to one normalized form.

    Example:
        'Furnishing Status'
        'furnishing_status'
        'FurnishingStatus'

    all become similar.
    """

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
    """
    Find a matching column from candidate aliases.
    """

    normalized_columns = {
        normalize_column_name(column):
        column
        for column in df.columns
    }

    # --------------------------------------------------------
    # Exact normalized match
    # --------------------------------------------------------

    for candidate in candidates:

        key = normalize_column_name(
            candidate
        )

        if key in normalized_columns:

            return normalized_columns[key]

    # --------------------------------------------------------
    # Partial match fallback
    # --------------------------------------------------------

    for candidate in candidates:

        candidate_key = normalize_column_name(
            candidate
        )

        for normalized_key, original_column in (
            normalized_columns.items()
        ):

            if (
                candidate_key in normalized_key
                or normalized_key in candidate_key
            ):

                return original_column

    return None


# ============================================================
# CITY FROM FILENAME
# ============================================================

def city_from_filename(
    file_path: Path,
) -> Optional[str]:
    """
    Examples:

        Ahmedabad_rent.csv
            -> Ahmedabad

        New_Delhi_rent.csv
            -> New Delhi

        Durgapur_rent.csv
            -> Durgapur

        Asansol_rent.csv
            -> Asansol
    """

    stem = file_path.stem

    if stem.lower().endswith("_rent"):

        city = stem[
            :-len("_rent")
        ]

        city = (
            city
            .replace("_", " ")
            .replace("-", " ")
            .strip()
        )

        if city:
            return city

    return None


# ============================================================
# CLEAN TEXT
# ============================================================

def clean_text(
    value,
    default: str = "Unknown",
) -> str:

    if pd.isna(value):
        return default

    text = str(value).strip()

    if not text:
        return default

    return text


# ============================================================
# CLEAN NUMBER
# ============================================================

def clean_number(
    value,
    default: float = 0.0,
) -> float:

    if pd.isna(value):
        return default

    try:

        text = str(value).strip()

        text = (
            text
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
    default: int = 1,
) -> int:

    if pd.isna(value):
        return default

    try:

        text = str(value).strip()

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
# CLEAN FURNISHED
# ============================================================

def clean_furnished(
    value,
) -> bool:

    if pd.isna(value):
        return False

    text = (
        str(value)
        .strip()
        .lower()
    )

    if "unfurnished" in text:
        return False

    if "semi" in text:
        return True

    if "furnished" in text:
        return True

    return False


# ============================================================
# NORMALIZE ONE DATASET
# ============================================================

def normalize_dataset(
    df: pd.DataFrame,
    source_path: Path,
) -> pd.DataFrame:

    source_name = source_path.name

    print()
    print("=" * 70)
    print(
        f"[RentWise] Reading: {source_name}"
    )

    # --------------------------------------------------------
    # Clean dataframe
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # Find columns
    # --------------------------------------------------------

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
            "neighborhood",
            "neighbourhood",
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
            "rental price",
            "rental_price",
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
            "carpetarea",
            "super area",
            "super_area",
            "total area",
            "total_area",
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
            "no of bedrooms",
            "number of bedrooms",
        ],
    )

    bathroom_col = find_column(
        df,
        [
            "bath",
            "baths",
            "bathroom",
            "bathrooms",
            "no of bathrooms",
        ],
    )

    balconies_col = find_column(
        df,
        [
            "balcony",
            "balconies",
            "no of balconies",
        ],
    )

    furnishing_col = find_column(
        df,
        [
            "furnishing",
            "furnishing status",
            "furnishing_status",
            "furnishingstatus",
            "furnished",
            "furnished status",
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
            "housetype",
            "type",
        ],
    )

    area_rate_col = find_column(
        df,
        [
            "area rate",
            "area_rate",
            "arearate",
            "price per sqft",
            "price_per_sqft",
            "pricepersqft",
            "rate per sqft",
            "rate_per_sqft",
        ],
    )

    # --------------------------------------------------------
    # City from filename
    # --------------------------------------------------------

    filename_city = city_from_filename(
        source_path
    )

    # --------------------------------------------------------
    # Diagnostics
    # --------------------------------------------------------

    print(
        "[RentWise] Detected columns:"
    )

    print(
        f"  city       = {city_col}"
    )

    print(
        f"  locality   = {locality_col}"
    )

    print(
        f"  rent       = {rent_col}"
    )

    print(
        f"  area       = {area_col}"
    )

    print(
        f"  bedrooms   = {bedroom_col}"
    )

    print(
        f"  bathrooms  = {bathroom_col}"
    )

    print(
        f"  furnishing = {furnishing_col}"
    )

    print(
        f"  city_file  = {filename_city}"
    )

    # --------------------------------------------------------
    # Required fields
    # --------------------------------------------------------

    missing = []

    if rent_col is None:
        missing.append("rent")

    if area_col is None:
        missing.append("area")

    if bedroom_col is None:
        missing.append("bedrooms/BHK")

    if (
        city_col is None
        and filename_city is None
    ):
        missing.append("city")

    if missing:

        raise ValueError(
            "Dataset "
            f"'{source_name}' missing required "
            f"fields: {missing}"
        )

    # ========================================================
    # CREATE NORMALIZED DATAFRAME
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
            .apply(clean_text)
        )

    else:

        # Critical fallback:
        # Ahmedabad_rent.csv -> Ahmedabad
        result["city"] = filename_city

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
        .apply(clean_number)
    )

    # --------------------------------------------------------
    # AREA
    # --------------------------------------------------------

    result["area_sqft"] = (
        df[area_col]
        .apply(clean_number)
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
            .apply(clean_number)
        )

    else:

        denominator = (
            result["area_sqft"]
            .replace(
                0,
                pd.NA,
            )
        )

        result["area_rate"] = (
            result["rent"]
            / denominator
        ).fillna(0)

    # ========================================================
    # LOCATION
    # ========================================================

    result["location"] = (
        result["locality"]
        + ", "
        + result["city"]
    )

    # ========================================================
    # TITLE
    # ========================================================

    result["title"] = (
        result["bedrooms"]
        .astype(str)
        + " BHK "
        + result["property_type"]
        + " - "
        + result["locality"]
        + ", "
        + result["city"]
    )

    # ========================================================
    # DEFAULT FIELDS
    # ========================================================

    result["maintenance"] = 0.0

    result["electricity"] = 0.0

    result["internet"] = 0.0

    result["transport_cost"] = 0.0

    result["deposit"] = 0.0

    result["distance_km"] = 0.0

    result["amenities"] = ""

    # We intentionally DO NOT invent map coordinates.
    result["latitude"] = None
    result["longitude"] = None

    # ========================================================
    # BASIC VALIDATION
    # ========================================================

    result = result[
        (result["rent"] > 0)
        &
        (result["area_sqft"] > 0)
        &
        (result["bedrooms"] > 0)
    ].copy()

    # --------------------------------------------------------
    # Remove extreme area values
    # --------------------------------------------------------

    if len(result) > 20:

        area_low = (
            result["area_sqft"]
            .quantile(0.01)
        )

        area_high = (
            result["area_sqft"]
            .quantile(0.99)
        )

        result = result[
            (result["area_sqft"] >= area_low)
            &
            (result["area_sqft"] <= area_high)
        ]

    # --------------------------------------------------------
    # Remove extreme rents
    # --------------------------------------------------------

    if len(result) > 20:

        rent_low = (
            result["rent"]
            .quantile(0.01)
        )

        rent_high = (
            result["rent"]
            .quantile(0.99)
        )

        result = result[
            (result["rent"] >= rent_low)
            &
            (result["rent"] <= rent_high)
        ]

    # ========================================================
    # FINAL CLEAN
    # ========================================================

    result = (
        result
        .replace(
            [float("inf"), float("-inf")],
            pd.NA,
        )
        .dropna(
            subset=[
                "rent",
                "area_sqft",
                "bedrooms",
                "city",
            ]
        )
        .drop_duplicates()
        .reset_index(drop=True)
    )

    print(
        f"[RentWise] {source_name}: "
        f"{len(result)} valid records"
    )

    return result


# ============================================================
# LOAD ALL RENTAL DATASETS
# ============================================================

def load_all_rental_data() -> pd.DataFrame:

    datasets = discover_datasets()

    if not datasets:

        raise FileNotFoundError(
            "No rental CSV files found in data/."
        )

    frames: list[pd.DataFrame] = []

    for dataset_path in datasets:

        try:

            # ------------------------------------------------
            # Read
            # ------------------------------------------------

            raw_df = pd.read_csv(
                dataset_path,
                low_memory=False,
            )

            # ------------------------------------------------
            # Normalize
            # ------------------------------------------------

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

            print()

            print(
                f"[RentWise] Skipping "
                f"{dataset_path.name}: {exc}"
            )

            continue

    if not frames:

        raise ValueError(
            "No rental datasets could be loaded."
        )

    # ========================================================
    # COMBINE
    # ========================================================

    combined = pd.concat(
        frames,
        ignore_index=True,
    )

    # ========================================================
    # DEDUPLICATION
    # ========================================================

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
        .reset_index(drop=True)
    )

    # ========================================================
    # FINAL CITY SUMMARY
    # ========================================================

    cities = sorted(
        combined["city"]
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
        .tolist(),
        key=lambda x:
            x.lower(),
    )

    print()
    print("=" * 70)
    print(
        "[RentWise] FINAL DATASET SUMMARY"
    )
    print(
        f"Total properties: {len(combined)}"
    )
    print(
        f"Total cities: {len(cities)}"
    )
    print(
        "Cities:"
    )
    print(
        cities
    )
    print("=" * 70)

    return combined


# ============================================================
# IMPORT DATASET INTO SQLITE
# ============================================================

def import_dataset_if_needed():

    db = SessionLocal()

    try:

        # ----------------------------------------------------
        # Existing database check
        # ----------------------------------------------------

        existing_count = (
            db.query(Property)
            .count()
        )

        if existing_count > 0:

            print(
                "[RentWise] Database already contains "
                f"{existing_count} properties."
            )

            # Show stored cities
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
                    and str(row[0]).strip()
                },
                key=lambda x:
                    x.lower(),
            )

            print(
                "[RentWise] Database cities:"
            )

            print(
                stored_cities
            )

            return

        # ----------------------------------------------------
        # Load datasets
        # ----------------------------------------------------

        combined = (
            load_all_rental_data()
        )

        records = []

        # ----------------------------------------------------
        # Convert dataframe to ORM records
        # ----------------------------------------------------

        for _, row in combined.iterrows():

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

                    maintenance=float(
                        row.get(
                            "maintenance",
                            0,
                        )
                    ),

                    electricity=float(
                        row.get(
                            "electricity",
                            0,
                        )
                    ),

                    internet=float(
                        row.get(
                            "internet",
                            0,
                        )
                    ),

                    transport_cost=float(
                        row.get(
                            "transport_cost",
                            0,
                        )
                    ),

                    deposit=float(
                        row.get(
                            "deposit",
                            0,
                        )
                    ),

                    distance_km=float(
                        row.get(
                            "distance_km",
                            0,
                        )
                    ),

                    latitude=None,

                    longitude=None,
                )
            )

        # ----------------------------------------------------
        # Bulk insert
        # ----------------------------------------------------

        db.bulk_save_objects(
            records
        )

        db.commit()

        print()
        print(
            "[RentWise] Successfully imported "
            f"{len(records)} properties."
        )

    except Exception:

        db.rollback()

        raise

    finally:

        db.close()