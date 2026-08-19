from backend.database.models import Property


def true_monthly_cost(
    prop: Property,
) -> float:

    return round(
        prop.rent
        + prop.maintenance
        + prop.electricity
        + prop.internet
        + prop.transport_cost,
        2,
    )


def yearly_cost(
    prop: Property,
) -> float:

    return round(
        true_monthly_cost(prop) * 12,
        2,
    )


def price_per_sqft(
    prop: Property,
) -> float:

    if not prop.area_sqft:
        return 0.0

    return round(
        prop.rent / prop.area_sqft,
        2,
    )


def affordability_label(
    cost: float,
    income: float,
) -> str:

    if income <= 0:
        return "UNKNOWN"

    ratio = (
        cost / income
    ) * 100

    if ratio <= 30:
        return "AFFORDABLE"

    if ratio <= 40:
        return "MODERATE"

    if ratio <= 50:
        return "HIGH COST"

    return "VERY HIGH COST"


def property_score(
    prop: Property,
    pref,
) -> float:

    cost = true_monthly_cost(
        prop
    )

    score = 0.0

    # Budget
    if pref.budget > 0:

        ratio = cost / pref.budget

        if ratio <= 0.85:
            score += 35

        elif ratio <= 1.0:
            score += 30

        elif ratio <= 1.10:
            score += 20

        elif ratio <= 1.25:
            score += 10

    # Bedrooms
    if prop.bedrooms >= pref.bedrooms:
        score += 15

    else:

        score += max(
            0,
            15
            - (
                pref.bedrooms
                - prop.bedrooms
            ) * 7,
        )

    # Location
    if pref.preferred_location:

        requested = (
            pref.preferred_location
            .strip()
            .lower()
        )

        actual = (
            prop.location
            .strip()
            .lower()
        )

        if requested in actual:
            score += 20

    else:
        score += 10

    # Distance
    if pref.max_distance_km > 0:

        if prop.distance_km <= 0:
            # Dataset doesn't contain the user's commute.
            # Do not punish the property.
            score += 5

        elif (
            prop.distance_km
            <= pref.max_distance_km * 0.6
        ):
            score += 20

        elif prop.distance_km <= pref.max_distance_km:
            score += 15

        elif (
            prop.distance_km
            <= pref.max_distance_km * 1.25
        ):
            score += 8

    # Furnishing
    if pref.furnished_required:

        if prop.furnished:
            score += 15

    else:
        score += 15

    return round(
        min(score, 100),
        1,
    )


def recommendation(
    score: float,
    cost: float,
    budget: float,
) -> str:

    if (
        score >= 85
        and cost <= budget
    ):
        return "EXCELLENT MATCH"

    if score >= 70:
        return "GOOD MATCH"

    if (
        budget > 0
        and cost <= budget * 1.10
    ):
        return "CONSIDER"

    return "WEAK MATCH"