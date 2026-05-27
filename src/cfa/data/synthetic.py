"""
High-quality synthetic data generator for CFA development.

Allows full research and backtesting without a live data subscription.
Designed to produce realistic short-term momentum, volatility clustering,
and occasional large moves (good for testing options convexity).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np
import polars as pl


@dataclass
class SyntheticUniverse:
    n_stocks: int = 50
    start_date: date = date(2023, 1, 3)
    n_days: int = 400
    seed: int = 42
    base_drift: float = 0.0004
    base_vol: float = 0.018
    momentum_persistence: float = 0.65


def generate_synthetic_prices(
    universe: SyntheticUniverse | None = None,
) -> pl.DataFrame:
    """
    Generate realistic daily price data for a universe of stocks.
    """
    if universe is None:
        universe = SyntheticUniverse()

    rng = np.random.default_rng(universe.seed)

    dates = [universe.start_date + timedelta(days=i) for i in range(universe.n_days)]
    symbols = [f"SYM{i:03d}" for i in range(universe.n_stocks)]

    records = []

    for sym in symbols:
        vol = universe.base_vol * rng.uniform(0.6, 1.6)
        drift = universe.base_drift * rng.uniform(0.5, 1.8)
        momentum = universe.momentum_persistence * rng.uniform(0.4, 0.9)

        prices = [100.0]
        for t in range(1, universe.n_days):
            recent_vol = np.std([prices[max(0, t - 5) : t]]) or vol
            current_vol = 0.7 * recent_vol + 0.3 * vol
            prev_ret = (prices[-1] - prices[-2]) / prices[-2] if t > 1 else 0.0
            momentum_component = momentum * prev_ret
            ret = drift + momentum_component + rng.normal(0, current_vol)
            new_price = prices[-1] * (1 + ret)
            prices.append(max(new_price, 1.0))

        for i, p in enumerate(prices):
            ret = (p - prices[i - 1]) / prices[i - 1] if i > 0 else 0.0
            daily_range = abs(rng.normal(0, vol * 0.6))
            high = p * (1 + daily_range)
            low = p * (1 - daily_range)
            open_price = prices[i - 1] if i > 0 else p
            volume = int(rng.lognormal(mean=13.5, sigma=0.8))

            records.append(
                {
                    "date": dates[i],
                    "symbol": sym,
                    "open": round(open_price, 2),
                    "high": round(high, 2),
                    "low": round(low, 2),
                    "close": round(p, 2),
                    "volume": volume,
                    "returns": round(ret, 6),
                }
            )

    df = pl.DataFrame(records).sort(["symbol", "date"])
    return df


def generate_synthetic_options_chain(
    underlying_df: pl.DataFrame,
    dte_range: tuple[int, int] = (3, 45),
    n_strikes_per_day: int = 7,
) -> pl.DataFrame:
    """
    Simplified synthetic options data focused on directional convexity.
    """
    rng = np.random.default_rng(123)
    records = []

    for row in underlying_df.iter_rows(named=True):
        spot = row["close"]
        date = row["date"]
        symbol = row["symbol"]

        for dte in rng.integers(dte_range[0], dte_range[1] + 1, size=3):
            for k in range(n_strikes_per_day):
                moneyness = rng.uniform(0.85, 1.25)
                strike = round(spot * moneyness, 1)
                intrinsic = max(0, spot - strike)
                time_value = max(0.5, (spot * 0.04 * np.sqrt(dte / 365)))
                price = intrinsic + time_value + rng.normal(0, 0.15)

                volume = int(rng.lognormal(6.5, 1.2))
                if rng.random() < 0.06:
                    volume *= rng.integers(4, 12)

                records.append(
                    {
                        "date": date,
                        "underlying": symbol,
                        "dte": int(dte),
                        "strike": strike,
                        "option_type": "call" if moneyness > 0.98 else "put",
                        "price": round(max(price, 0.05), 2),
                        "volume": volume,
                        "spot": spot,
                    }
                )

    return pl.DataFrame(records)
