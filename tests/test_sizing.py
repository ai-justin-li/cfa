from cfa.config import BacktestConfig
from cfa.signals.base import SignalOutput
from cfa.sizing.kelly import AggressiveKellySizer
from datetime import date


def test_aggressive_sizer_produces_positions():
    signals = [
        SignalOutput(date=date.today(), symbol="SYM001", score=2.8, confidence=0.82, metadata={}),
        SignalOutput(date=date.today(), symbol="SYM002", score=2.1, confidence=0.75, metadata={}),
        SignalOutput(date=date.today(), symbol="SYM003", score=0.4, confidence=0.55, metadata={}),
    ]

    sizer = AggressiveKellySizer(BacktestConfig(kelly_fraction=0.85))
    targets = sizer.size(signals, total_capital=80_000, current_portfolio_value=80_000)

    assert len(targets) >= 1
    assert any(t.instrument in ("call", "stock") for t in targets)
    assert sum(t.weight for t in targets) > 0.3
