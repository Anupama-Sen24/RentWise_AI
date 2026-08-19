from pathlib import Path

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker


BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

DATABASE_URL = f"sqlite:///{DATA_DIR / 'rentwise.db'}"


engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False,
    },
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)

Base = declarative_base()


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def migrate_sqlite_schema():
    additions = {
        "properties": {
            "title": "VARCHAR DEFAULT 'Rental Property'",
            "location": "VARCHAR DEFAULT 'Unknown'",
            "property_type": "VARCHAR DEFAULT 'Apartment'",
            "bedrooms": "INTEGER DEFAULT 1",
            "area_sqft": "FLOAT DEFAULT 0",
            "rent": "FLOAT DEFAULT 0",
            "maintenance": "FLOAT DEFAULT 0",
            "electricity": "FLOAT DEFAULT 0",
            "internet": "FLOAT DEFAULT 0",
            "transport_cost": "FLOAT DEFAULT 0",
            "deposit": "FLOAT DEFAULT 0",
            "distance_km": "FLOAT DEFAULT 0",
            "furnished": "BOOLEAN DEFAULT 0",
            "bathrooms": "INTEGER DEFAULT 1",
            "balconies": "INTEGER DEFAULT 0",
            "amenities": "VARCHAR DEFAULT ''",
            "area_rate": "FLOAT DEFAULT 0",
            "latitude": "FLOAT",
            "longitude": "FLOAT",
        },
        "favorites": {
            "property_id": "INTEGER",
        },
        "viewing_checklists": {
            "property_id": "INTEGER",
            "water_supply": "BOOLEAN DEFAULT 0",
            "electricity_meter": "BOOLEAN DEFAULT 0",
            "mobile_network": "BOOLEAN DEFAULT 0",
            "leakage_checked": "BOOLEAN DEFAULT 0",
            "parking_checked": "BOOLEAN DEFAULT 0",
            "security_checked": "BOOLEAN DEFAULT 0",
            "landlord_verified": "BOOLEAN DEFAULT 0",
            "notes": "VARCHAR DEFAULT ''",
        },
    }

    with engine.begin() as conn:
        inspector = inspect(conn)

        existing_tables = set(
            inspector.get_table_names()
        )

        for table_name, columns in additions.items():
            if table_name not in existing_tables:
                continue

            existing_columns = {
                column["name"]
                for column in inspector.get_columns(
                    table_name
                )
            }

            for column_name, column_type in columns.items():
                if column_name not in existing_columns:
                    conn.execute(
                        text(
                            f"""
                            ALTER TABLE {table_name}
                            ADD COLUMN {column_name}
                            {column_type}
                            """
                        )
                    )


def init_db():
    from backend.database import models  # noqa: F401

    Base.metadata.create_all(
        bind=engine
    )

    migrate_sqlite_schema()