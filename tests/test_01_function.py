import pytest

from input_tab import calculate_liquidity, conclusion


def sample_metrics():
    return calculate_liquidity(1000, 100, 50, 150, 400, 50, 50)


def test_absolute_liquidity_formula():
    metrics = sample_metrics()
    assert metrics['net_liabilities'] == 300
    assert metrics['absolute_ratio'] == pytest.approx(0.5)


def test_quick_liquidity_formula():
    metrics = sample_metrics()
    assert metrics['quick_ratio'] == pytest.approx(1.0)


def test_current_liquidity_formula():
    metrics = sample_metrics()
    assert metrics['current_ratio'] == pytest.approx(1000 / 300)


def test_conclusion_within_norm():
    assert conclusion(0.5, 0.2, 0.5).startswith('Соответствует нормативу')
    assert '0.2–0.5' in conclusion(0.5, 0.2, 0.5)


def test_conclusion_below_and_above_norm():
    assert conclusion(0.1, 0.2, 0.5).startswith('Ниже норматива')
    assert conclusion(2.0, 0.7, 1.0).startswith('Выше норматива')


def test_non_positive_net_liabilities_return_none():
    assert calculate_liquidity(1000, 100, 50, 150, 100, 50, 50) is None
    assert calculate_liquidity(1000, 100, 50, 150, 50, 50, 50) is None
