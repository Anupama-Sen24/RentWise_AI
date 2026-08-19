from sqlalchemy import Boolean, Column, Float, Integer, String

from backend.database.database import Base


class Property(Base):
    __tablename__ = "properties"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    title = Column(
        String,
        nullable=False,
    )

    # --------------------------------------------------------
    # LOCATION
    # --------------------------------------------------------

    location = Column(
        String,
        nullable=False,
        index=True,
    )

    city = Column(
        String,
        nullable=True,
        index=True,
    )

    district = Column(
        String,
        nullable=True,
        index=True,
    )

    state = Column(
        String,
        nullable=True,
        index=True,
    )

    pincode = Column(
        String,
        nullable=True,
        index=True,
    )

    # --------------------------------------------------------
    # PROPERTY
    # --------------------------------------------------------

    property_type = Column(
        String,
        default="Apartment",
    )

    bedrooms = Column(
        Integer,
        default=1,
    )

    bathrooms = Column(
        Integer,
        default=1,
    )

    balconies = Column(
        Integer,
        default=0,
    )

    area_sqft = Column(
        Float,
        default=0.0,
    )

    area_rate = Column(
        Float,
        default=0.0,
    )

    furnished = Column(
        Boolean,
        default=False,
    )

    amenities = Column(
        String,
        default="",
    )

    # --------------------------------------------------------
    # COST
    # --------------------------------------------------------

    rent = Column(
        Float,
        default=0.0,
    )

    maintenance = Column(
        Float,
        default=0.0,
    )

    electricity = Column(
        Float,
        default=0.0,
    )

    internet = Column(
        Float,
        default=0.0,
    )

    transport_cost = Column(
        Float,
        default=0.0,
    )

    deposit = Column(
        Float,
        default=0.0,
    )

    # --------------------------------------------------------
    # COMMUTE
    # --------------------------------------------------------

    distance_km = Column(
        Float,
        default=0.0,
    )

    # --------------------------------------------------------
    # MAP
    # --------------------------------------------------------

    latitude = Column(
        Float,
        nullable=True,
    )

    longitude = Column(
        Float,
        nullable=True,
    )


class Favorite(Base):
    __tablename__ = "favorites"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    property_id = Column(
        Integer,
        nullable=False,
        unique=True,
        index=True,
    )


class ViewingChecklist(Base):
    __tablename__ = "viewing_checklists"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    property_id = Column(
        Integer,
        nullable=False,
        unique=True,
        index=True,
    )

    water_supply = Column(
        Boolean,
        default=False,
    )

    electricity_meter = Column(
        Boolean,
        default=False,
    )

    mobile_network = Column(
        Boolean,
        default=False,
    )

    leakage_checked = Column(
        Boolean,
        default=False,
    )

    parking_checked = Column(
        Boolean,
        default=False,
    )

    security_checked = Column(
        Boolean,
        default=False,
    )

    landlord_verified = Column(
        Boolean,
        default=False,
    )

    notes = Column(
        String,
        default="",
    )