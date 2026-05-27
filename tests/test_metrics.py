"""Basic tests for the core velocity metrics."""

import numpy as np
from cfa.backtest.metrics import (
    compute_short_term_rates,
    overall_velocity_score,
    robustness_score,
)


def test_rates_computation():
    equity = np.array([100_000 + i * 120 for i in range(30)])
    rates = compute_short_term_rates(equity, window_days=5)
    assert len(rates) == 25
    assert np.allclose(rates[0], 120.0)


def test_robustness_and_scoring():
    good_rates = np.array([120, 80, -30, 150, 90, 200, 40, 110, 70, 95])
    pos_pct, passes = robustness_score(good_rates, threshold=0.70)
    assert pos_pct > 0.7
    assert passes is True

    report = overall_velocity_score(good_rates, 0.70)
    assert report.passes_robustness is True
    assert report.mean_rate > 0
