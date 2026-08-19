from backend.services.cost_calculator import calculate_housing_ratio, calculate_true_cost


def test_true_cost():
    assert calculate_true_cost(12000, 1500, 1200, 700, 2000) == 17400


def test_housing_ratio():
    assert calculate_housing_ratio(17400, 40000) == 43.5
