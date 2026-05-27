"""
Quickstart example using only synthetic data.

Demonstrates the full flow for maximizing short-term portfolio velocity.
"""

from datetime import date

from cfa.backtest.metrics import overall_velocity_score, compute_short_term_rates
from cfa.config import CFAConfig
from cfa.data import generate_synthetic_prices, generate_synthetic_options_chain
from cfa.portfolio.state import PortfolioState
from cfa.signals.technical import ShortTermMomentumSignal
from cfa.sizing.kelly import AggressiveKellySizer


def main() -> None:
    print("=== CFA Quickstart (Synthetic Data) ===\n")

    cfg = CFAConfig.aggressive_default()
    print(f"Mode: {cfg.mode}")
    print(f"Kelly fraction: {cfg.backtest.kelly_fraction}")
    print(f"Robustness threshold: {cfg.backtest.robustness_threshold}\n")

    prices = generate_synthetic_prices(n_days=300)
    print(f"Generated {prices['symbol'].n_unique()} symbols over {prices['date'].n_unique()} days")

    options = generate_synthetic_options_chain(prices)
    print(f"Generated {len(options):,} synthetic option records\n")

    momentum = ShortTermMomentumSignal()
    latest_date = prices["date"].max()
    signals = momentum.compute(prices, options, as_of=latest_date)
    print(f"Generated {len(signals)} signals on {latest_date}")

    top = sorted(signals, key=lambda s: s.score * s.confidence, reverse=True)[:5]
    print("Top signals:")
    for s in top:
        print(f"  {s.symbol}: score={s.score:.2f}, conf={s.confidence:.2f}")

    sizer = AggressiveKellySizer(cfg.backtest)
    portfolio = PortfolioState.from_cash(cash=75_000, as_of=latest_date)

    targets = sizer.size(
        signals=signals,
        total_capital=portfolio.total_value,
        current_portfolio_value=portfolio.total_value,
        allow_options=True,
    )

    print(f"\nAggressive targets generated: {len(targets)}")
    for t in targets[:6]:
        print(f"  {t.symbol} ({t.instrument}): weight={t.weight:.1%} | {t.rationale}")

    import numpy as np

    rng = np.random.default_rng(7)
    base = 75_000
    curve = [base]
    for _ in range(80):
        daily = rng.normal(180, 420)
        curve.append(curve[-1] + daily)

    rates = compute_short_term_rates(curve, window_days=cfg.backtest.evaluation_window_days)
    report = overall_velocity_score(rates, cfg.backtest.robustness_threshold)

    print("\n" + report.summary())

    if report.passes_robustness:
        print("\n✓ This allocation style would be considered promising under current criteria.")
    else:
        print("\n✗ Failed robustness filter — would be rejected.")


if __name__ == "__main__":
    main()
