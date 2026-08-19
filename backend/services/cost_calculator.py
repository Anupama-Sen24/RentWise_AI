def calculate_true_cost(rent, maintenance=0, electricity=0, internet=0, transport=0):
    return round(rent + maintenance + electricity + internet + transport, 2)


def calculate_housing_ratio(true_monthly_cost, income):
    return round((true_monthly_cost / income) * 100, 2)


def affordability_label(ratio):
    if ratio <= 30:
        return "COMFORTABLE"
    if ratio <= 40:
        return "MODERATE"
    if ratio <= 50:
        return "HIGH COST"
    return "VERY HIGH COST"
