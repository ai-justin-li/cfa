"""
Central configuration for the CFA velocity system.
"""

from __future__ import annotations

from pydantic import BaseModel, Field
from typing import Literal


class BacktestConfig(BaseModel):
    """Configuration for backtesting and rate evaluation."""

    evaluation_window_days: int = Field(
        default=5,
        description="Length of each short window used to compute ΔV/Δt",
    )
    robustness_threshold: float = Field(
        default=0.70,
        ge=0.5,
        le=0.95,
        description="Minimum fraction of windows that must show positive rate",
    )
    kelly_fraction: float = Field(
        default=0.8,
        ge=0.1,
        le=1.0,
        description="Fraction of full Kelly to use (1.0 = very aggressive)",
    )
    max_single_position_pct: float = Field(
        default=0.35,
        description="Soft cap on single name exposure (can be overridden)",
    )
    max_gross_leverage: float = Field(
        default=2.5,
        description="Maximum gross exposure (1.0 = fully invested)",
    )


class DataConfig(BaseModel):
    """Data source configuration."""

    polygon_api_key: str | None = Field(default=None, description="Polygon.io API key")
    use_cache: bool = True
    cache_dir: str = "data/cache"


class SignalConfig(BaseModel):
    """Signal generation parameters."""

    lookback_days: int = 20
    min_volume: int = 500_000


class CFAConfig(BaseModel):
    """Root configuration object."""

    mode: Literal["aggressive", "balanced", "research"] = "aggressive"
    backtest: BacktestConfig = Field(default_factory=BacktestConfig)
    data: DataConfig = Field(default_factory=DataConfig)
    signals: SignalConfig = Field(default_factory=SignalConfig)

    @classmethod
    def aggressive_default(cls) -> CFAConfig:
        return cls(
            mode="aggressive",
            backtest=BacktestConfig(
                kelly_fraction=0.9,
                max_gross_leverage=3.0,
                max_single_position_pct=0.40,
            ),
        )
