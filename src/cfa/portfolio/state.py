"""
Portfolio state representation.
Supports both optimizing existing holdings and generating fresh aggressive portfolios.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Literal


@dataclass
class Position:
    symbol: str
    quantity: float
    avg_price: float
    instrument_type: Literal["stock", "call", "put"] = "stock"
    expiry: date | None = None
    strike: float | None = None


@dataclass
class PortfolioState:
    cash: float
    positions: list[Position] = field(default_factory=list)
    as_of: date | None = None

    @property
    def total_value(self) -> float:
        stock_value = sum(
            p.quantity * p.avg_price for p in self.positions if p.instrument_type == "stock"
        )
        return self.cash + stock_value

    def is_empty(self) -> bool:
        return len(self.positions) == 0 and self.cash > 0

    @classmethod
    def from_cash(cls, cash: float, as_of: date) -> PortfolioState:
        return cls(cash=cash, positions=[], as_of=as_of)

    @classmethod
    def from_holdings(
        cls, holdings: list[dict], cash: float, as_of: date
    ) -> PortfolioState:
        positions = [
            Position(
                symbol=h["symbol"],
                quantity=h["quantity"],
                avg_price=h.get("avg_price", 0.0),
                instrument_type=h.get("instrument_type", "stock"),
            )
            for h in holdings
        ]
        return cls(cash=cash, positions=positions, as_of=as_of)
