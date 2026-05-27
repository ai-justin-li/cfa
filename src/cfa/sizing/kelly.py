"""
Aggressive growth-optimal position sizing for high dV/dt.

Uses a fractional Kelly / growth-optimal framework with strong bias
toward options for convexity when signals are strong.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np

from cfa.config import BacktestConfig
from cfa.signals.base import SignalOutput


@dataclass
class TargetPosition:
    symbol: str
    weight: float
    instrument: Literal["stock", "call", "put"] = "stock"
    expected_rate_contribution: float = 0.0
    rationale: str = ""


class AggressiveKellySizer:
    """
    Very aggressive position sizer aligned with maximizing short-term velocity.
    """

    def __init__(self, config: BacktestConfig | None = None):
        self.config = config or BacktestConfig()

    def size(
        self,
        signals: list[SignalOutput],
        total_capital: float,
        current_portfolio_value: float,
        allow_options: bool = True,
    ) -> list[TargetPosition]:
        if not signals:
            return []

        ranked = sorted(
            signals,
            key=lambda s: s.score * s.confidence,
            reverse=True,
        )

        targets: list[TargetPosition] = []
        remaining_weight = self.config.max_gross_leverage

        for sig in ranked:
            if remaining_weight <= 0.01:
                break

            edge = np.tanh(sig.score * 0.6) * 0.035
            variance_proxy = 0.0008 + abs(edge) * 0.6
            kelly = edge / variance_proxy
            allocation = kelly * self.config.kelly_fraction

            use_option = allow_options and abs(sig.score) > 1.4 and sig.confidence > 0.65

            if use_option:
                allocation *= 1.6
                instrument = "call" if sig.score > 0 else "put"
            else:
                instrument = "stock"

            weight = min(allocation, self.config.max_single_position_pct * 1.3)
            weight = min(weight, remaining_weight)

            if weight < 0.03:
                continue

            targets.append(
                TargetPosition(
                    symbol=sig.symbol,
                    weight=round(weight, 4),
                    instrument=instrument,
                    expected_rate_contribution=edge * weight,
                    rationale=f"score={sig.score:.2f} conf={sig.confidence:.2f} edge≈{edge*100:.1f}%",
                )
            )

            remaining_weight -= weight

        return targets
