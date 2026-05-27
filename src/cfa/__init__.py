"""
CFA — Capital Acceleration Framework

Goal: Maximize ΔPortfolio Value / ΔTime with robustness.
"""

__version__ = "0.1.0"

from cfa.config import CFAConfig
from cfa.backtest.metrics import VelocityReport, overall_velocity_score
from cfa.sizing.kelly import AggressiveKellySizer

__all__ = [
    "CFAConfig",
    "VelocityReport",
    "overall_velocity_score",
    "AggressiveKellySizer",
]
