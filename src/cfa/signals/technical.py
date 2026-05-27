"""
Technical momentum signals optimized for short-term velocity.
"""

from __future__ import annotations

from datetime import date

import polars as pl

from cfa.signals.base import BaseSignal, SignalOutput


class ShortTermMomentumSignal(BaseSignal):
    name = "short_term_momentum"

    def __init__(self, lookback_short: int = 5, lookback_medium: int = 10):
        self.lookback_short = lookback_short
        self.lookback_medium = lookback_medium

    def compute(
        self,
        market_data: pl.DataFrame,
        options_data: pl.DataFrame | None = None,
        as_of: date | None = None,
    ) -> list[SignalOutput]:
        if as_of is None:
            as_of = market_data["date"].max()

        recent = (
            market_data.filter(pl.col("date") <= as_of)
            .sort(["symbol", "date"])
            .group_by("symbol")
            .agg(
                [
                    pl.col("close").last().alias("close"),
                    pl.col("returns").tail(self.lookback_short).sum().alias("ret_5d"),
                    pl.col("returns").tail(self.lookback_medium).sum().alias("ret_10d"),
                    pl.col("volume").tail(5).mean().alias("avg_vol"),
                    pl.col("volume").last().alias("last_vol"),
                ]
            )
        )

        recent = recent.with_columns(
            (pl.col("last_vol") / pl.col("avg_vol")).clip(0.5, 4.0).alias("vol_factor")
        )

        recent = recent.with_columns(
            (
                (pl.col("ret_5d") * 0.55)
                + (pl.col("ret_10d") * 0.35)
                + (pl.col("vol_factor") - 1.0) * 0.08
            ).alias("raw_score")
        )

        recent = recent.with_columns(
            (pl.col("raw_score") * 2.5).clip(-3.5, 3.5).alias("score")
        )

        outputs = []
        for row in recent.iter_rows(named=True):
            outputs.append(
                SignalOutput(
                    date=as_of,
                    symbol=row["symbol"],
                    score=float(row["score"]),
                    confidence=min(0.95, 0.55 + abs(row["score"]) * 0.12),
                    metadata={
                        "ret_5d": round(row["ret_5d"], 4),
                        "ret_10d": round(row["ret_10d"], 4),
                        "vol_factor": round(row["vol_factor"], 2),
                    },
                )
            )

        return outputs
