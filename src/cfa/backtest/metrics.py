"""
Core evaluation metrics for the CFA objective.

Primary functions:
- compute_short_term_rates()
- overall_velocity_score()  ← this implements the main success criteria
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import polars as pl


@dataclass
class VelocityReport:
    """Primary output of the backtester / evaluation system."""

    mean_rate: float
    median_rate: float
    positive_rate_pct: float
    max_rate: float
    min_rate: float
    n_windows: int
    passes_robustness: bool

    def summary(self) -> str:
        status = "✓ PASSES" if self.passes_robustness else "✗ FAILS"
        return (
            f"Velocity Report {status}\n"
            f"  Mean rate:     {self.mean_rate:,.2f} $/day\n"
            f"  Median rate:   {self.median_rate:,.2f} $/day\n"
            f"  Positive windows: {self.positive_rate_pct:.1%}\n"
            f"  Range: [{self.min_rate:,.0f}, {self.max_rate:,.0f}] $/day\n"
            f"  Windows: {self.n_windows}"
        )


def compute_short_term_rates(
    equity_curve: pl.DataFrame | np.ndarray,
    window_days: int = 5,
) -> np.ndarray:
    """
    Compute realized ΔV / Δt over rolling windows.
    This is the fundamental quantity the system optimizes.
    """
    if isinstance(equity_curve, pl.DataFrame):
        values = equity_curve["portfolio_value"].to_numpy()
    else:
        values = np.asarray(equity_curve)

    if len(values) < window_days + 1:
        return np.array([])

    rates = []
    for i in range(window_days, len(values)):
        delta_v = values[i] - values[i - window_days]
        rate = delta_v / window_days
        rates.append(rate)

    return np.array(rates)


def robustness_score(rates: np.ndarray, threshold: float = 0.70) -> tuple[float, bool]:
    if len(rates) == 0:
        return 0.0, False
    positive_pct = (rates > 0).mean()
    passes = positive_pct >= threshold
    return positive_pct, passes


def overall_velocity_score(
    rates: np.ndarray,
    robustness_threshold: float = 0.70,
) -> VelocityReport:
    """Primary scoring function — directly implements the project goal."""
    if len(rates) == 0:
        return VelocityReport(0, 0, 0, 0, 0, 0, False)

    mean_r = float(np.mean(rates))
    median_r = float(np.median(rates))
    pos_pct, passes = robustness_score(rates, robustness_threshold)

    return VelocityReport(
        mean_rate=mean_r,
        median_rate=median_r,
        positive_rate_pct=pos_pct,
        max_rate=float(np.max(rates)),
        min_rate=float(np.min(rates)),
        n_windows=len(rates),
        passes_robustness=passes,
    )
