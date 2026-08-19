from __future__ import annotations

from pathlib import Path

import pandas as pd
from sqlalchemy.orm import Session

from backend.database.models import Property


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data"


# Official dataset - preferred
OFFICIAL_PINCODE_FILE = (
    DATA_DIR / "India_Pincode_Master_Official.csv"
)

# Existing/old dataset - fallback
LEGACY_PINCODE_FILE = (
    DATA_DIR / "India_Pincode_Master.csv"
)


# ============================================================
# FIND AVAILABLE LOCATION DATASET
# ============================================================

def get_location_file() -> Path | None:

    # 1. Official dataset first
    if OFFICIAL_PINCODE_FILE.exists():
        return OFFICIAL_PINCODE_FILE

    # 2. Existing dataset second
    if LEGACY_PINCODE_FILE.exists():
        return LEGACY_PINCODE_FILE

    return None


# ============================================================
# LOAD LOCATION MASTER
# ============================================================

def load_location_master() -> pd.DataFrame | None:

    file_path = get_location_file()

    if file_path is None:

        print(
            "[RentWise] No India location master found."
        )

        print(
            "[RentWise] Checked:"
        )

        print(
            f"  - {OFFICIAL_PINCODE_FILE}"
        )

        print(
            f"  - {LEGACY_PINCODE_FILE}"
        )

        return None

    try:

        print(
            f"[RentWise] Loading location master: "
            f"{file_path.name}"
        )

        df = pd.read_csv(
            file_path,
            low_memory=False,
        )

        df.columns = [
            str(column).strip()
            for column in df.columns
        ]

        print(
            "[RentWise] Location columns:"
        )

        print(
            list(df.columns)
        )

        return df

    except Exception as exc:

        print(
            "[RentWise] Could not load location master:"
        )

        print(
            exc
        )

        return None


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
        .replace(" ", "")
        .replace("_", "")
        .replace("-", "")
        .replace("/", "")
        .replace("(", "")
        .replace(")", "")
    )


# ============================================================
# DETECT COLUMN
# ============================================================

def detect_column(
    df: pd.DataFrame,
    candidates: list[str],
):

    normalized_columns = {
        normalize_column_name(column):
            column

        for column in df.columns
    }

    for candidate in candidates:

        key = normalize_column_name(
            candidate
        )

        if key in normalized_columns:

            return normalized_columns[
                key
            ]

    return None


# ============================================================
# LOCATION COLUMN MAPPING
# ============================================================

def get_location_columns(
    df: pd.DataFrame,
):

    return {

        "city":
            detect_column(
                df,
                [
                    "city",
                    "city_name",
                    "cityname",
                    "town",
                    "village",
                    "place",
                    "locality",
                ],
            ),

        "district":
            detect_column(
                df,
                [
                    "district",
                    "district_name",
                    "districtname",
                ],
            ),

        "state":
            detect_column(
                df,
                [
                    "state",
                    "state_name",
                    "statename",
                ],
            ),

        "pincode":
            detect_column(
                df,
                [
                    "pincode",
                    "pin",
                    "pin_code",
                    "postalcode",
                    "postal_code",
                ],
            ),

        "office":
            detect_column(
                df,
                [
                    "officename",
                    "office_name",
                    "postoffice",
                    "post_office",
                    "office",
                ],
            ),

        "subdistrict":
            detect_column(
                df,
                [
                    "subdistrict",
                    "sub_district",
                    "taluk",
                    "tehsil",
                ],
            ),
    }


# ============================================================
# CLEAN VALUE
# ============================================================

def clean_value(
    value,
) -> str:

    if pd.isna(value):
        return ""

    return str(
        value
    ).strip()


# ============================================================
# SEARCH LOCATION MASTER
# ============================================================

def search_location_master(
    query: str,
    limit: int = 20,
):

    df = load_location_master()

    if df is None:
        return []

    query = (
        str(query)
        .strip()
        .lower()
    )

    if not query:
        return []

    columns = get_location_columns(
        df
    )

    searchable_columns = [
        column
        for column in columns.values()
        if column
        and column in df.columns
    ]

    if not searchable_columns:

        print(
            "[RentWise] No searchable location columns found."
        )

        return []

    # --------------------------------------------------------
    # SEARCH MASK
    # --------------------------------------------------------

    mask = pd.Series(
        False,
        index=df.index,
    )

    for column in searchable_columns:

        values = (
            df[column]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        mask |= values.str.contains(
            query,
            regex=False,
            na=False,
        )

    matched = (
        df[mask]
        .head(
            max(
                1,
                min(limit, 100),
            )
        )
    )

    # --------------------------------------------------------
    # FORMAT RESULTS
    # --------------------------------------------------------

    results = []

    for _, row in matched.iterrows():

        item = {

            "city": "",

            "district": "",

            "state": "",

            "subdistrict": "",

            "pincode": "",

            "post_office": "",

            "source":
                "location_master",
        }

        if columns["city"]:

            item["city"] = clean_value(
                row[
                    columns["city"]
                ]
            )

        if columns["district"]:

            item["district"] = clean_value(
                row[
                    columns["district"]
                ]
            )

        if columns["state"]:

            item["state"] = clean_value(
                row[
                    columns["state"]
                ]
            )

        if columns["subdistrict"]:

            item["subdistrict"] = clean_value(
                row[
                    columns["subdistrict"]
                ]
            )

        if columns["pincode"]:

            item["pincode"] = clean_value(
                row[
                    columns["pincode"]
                ]
            )

        if columns["office"]:

            item["post_office"] = clean_value(
                row[
                    columns["office"]
                ]
            )

        results.append(
            item
        )

    return results


# ============================================================
# SEARCH RENTAL DATABASE
# ============================================================

def search_rental_locations(
    db: Session,
    query: str,
    limit: int = 20,
):

    query = (
        str(query)
        .strip()
    )

    if not query:
        return []

    pattern = f"%{query}%"

    properties = (
        db.query(Property)
        .filter(
            (
                Property.city.ilike(pattern)
                |
                Property.district.ilike(pattern)
                |
                Property.state.ilike(pattern)
                |
                Property.location.ilike(pattern)
                |
                Property.pincode.ilike(pattern)
            )
        )
        .limit(
            limit * 3
        )
        .all()
    )

    results = []

    seen = set()

    for prop in properties:

        key = (
            prop.city or "",
            prop.district or "",
            prop.state or "",
            prop.pincode or "",
        )

        if key in seen:
            continue

        seen.add(key)

        results.append(
            {
                "city":
                    prop.city or "",

                "district":
                    prop.district or "",

                "state":
                    prop.state or "",

                "subdistrict":
                    "",

                "pincode":
                    prop.pincode or "",

                "post_office":
                    "",

                "source":
                    "rental_database",
            }
        )

        if len(results) >= limit:
            break

    return results


# ============================================================
# COMBINED LOCATION SEARCH
# ============================================================

def search_location(
    db: Session,
    query: str,
    limit: int = 20,
):

    # --------------------------------------------------------
    # First: official/legacy location master
    # --------------------------------------------------------

    master_results = search_location_master(
        query=query,
        limit=limit,
    )

    # --------------------------------------------------------
    # Second: rental database fallback
    # --------------------------------------------------------

    rental_results = search_rental_locations(
        db=db,
        query=query,
        limit=limit,
    )

    # --------------------------------------------------------
    # Merge
    # --------------------------------------------------------

    combined = []

    seen = set()

    for item in (
        master_results
        + rental_results
    ):

        key = (
            item.get(
                "city",
                "",
            ),
            item.get(
                "district",
                "",
            ),
            item.get(
                "state",
                "",
            ),
            item.get(
                "pincode",
                "",
            ),
        )

        if key in seen:
            continue

        seen.add(key)

        combined.append(
            item
        )

        if len(combined) >= limit:
            break

    return combined