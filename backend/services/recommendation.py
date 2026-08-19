from .cost_calculator import calculate_true_cost


def score_property(prop, req):
    true_cost = calculate_true_cost(
        prop.rent, prop.maintenance, prop.electricity,
        prop.internet, prop.transport
    )

    score = 100.0
    reasons = []

    budget_ratio = true_cost / req.budget
    if budget_ratio <= 0.85:
        score += 8
        reasons.append("Comfortably within your budget")
    elif budget_ratio <= 1.0:
        score += 2
        reasons.append("Within your budget")
    elif budget_ratio <= 1.15:
        score -= 12
        reasons.append("Slightly above your budget")
    else:
        score -= 25
        reasons.append("Significantly above your budget")

    distance = prop.distance_km
    if distance <= req.max_distance_km * 0.6:
        score += 8
        reasons.append("Good commute distance")
    elif distance <= req.max_distance_km:
        score += 3
    else:
        score -= 12
        reasons.append("Farther than preferred")

    if prop.bedrooms >= req.bedrooms:
        score += 6
        reasons.append("Meets bedroom requirement")
    else:
        score -= 18
        reasons.append("Does not meet bedroom requirement")

    if req.furnished_required:
        if prop.furnished:
            score += 5
            reasons.append("Furnished")
        else:
            score -= 12
            reasons.append("Not furnished")

    if req.preferred_location:
        if req.preferred_location.strip().lower() in prop.location.lower():
            score += 8
            reasons.append("Matches preferred location")
        else:
            score -= 2

    score += min(max(prop.rating, 0), 5) * 2
    score = max(0, min(round(score, 1), 100))

    return score, true_cost, reasons
