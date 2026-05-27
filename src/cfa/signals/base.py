"""
Signal interface for the CFA multi-factor system.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from typing import Protocol

import polars as pl


@dataclass
class SignalOutput:
    date: date
    symbol: str
    score: float
    confidence: float
    metadata: dict


class Signal(Protocol):
    name: str

    def compute(
        self,
        market_data: pl.DataFrame,
        options_data: pl.DataFrame | None = None,
        as_of: date | None = None,
    ) -> list[SignalOutput]: ...


class BaseSignal(ABC):
    name: str = "base"

    def filter_liquid(
        self,
        df: pl.DataFrame,
        min_volume: int = 500_000,
    ) -> pl.DataFrame:
        return df.filter(pl.col("volume") >= min_volume)

    @abstractmethod
    def compute(
        self,
        market_data: pl.DataFrame,
        options_data: pl.DataFrame | None = None,
        as_of: date | None = None,
    ) -> list[SignalOutput]:
        raise NotImplementedError
