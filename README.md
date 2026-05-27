# CFA — Capital Acceleration Framework

**Goal**: Maximize the rate of portfolio value growth (ΔValue / ΔTime) with realistic robustness.

This is an aggressive, research-first system designed to generate the highest sustainable short-term growth rate possible using stocks + options on swing-to-multi-day horizons (1-10 trading days).

---

## Core Philosophy & Success Criteria

The **only primary metric** is:

```
Rate = ΔPortfolioValue / ΔTime
```

Higher is strictly better. We optimize for this directly.

### Robustness Requirement (Critical)

Pure maximization of average rate is dangerous (overfitting to outliers). Every strategy and allocation must also satisfy a **robustness filter**:

- Positive rate in at least **70%+** of evaluation windows (configurable)
- Reasonable behavior across market regimes
- Not dependent on a tiny number of massive winning trades

This is a deliberate design choice to avoid "lottery ticket" strategies that look amazing in backtests but fail in reality.

---

## Key Design Decisions (Based on Requirements)

| Dimension              | Choice                              | Rationale |
|------------------------|-------------------------------------|---------|
| **Instruments**        | Stocks + heavy directional options  | Options provide the convexity needed for extreme short-term rates |
| **Horizon**            | 1–10 trading days (swing)           | Best risk/reward for velocity vs. feasibility |
| **Aggressiveness**     | Very high (fractional-to-full Kelly style) | User explicitly wants minimal constraints |
| **Capital target**     | < $100k                             | Influences liquidity filters and position sizing |
| **Edge sources**       | Multi-factor (Technical + Catalyst + Options Flow) | Highest probability of finding real short-term edges |
| **Modes**              | Optimize existing portfolio **or** generate from scratch | Maximum flexibility |
| **Platform**           | Hybrid (elite backtester first)     | Research quality >> premature live trading |
| **Data**               | Polygon.io (with synthetic fallback)| Good coverage + affordable |
| **Execution target**   | Interactive Brokers (future)        | Best for serious options trading |

---

## Project Structure

```
cfa/
├── README.md                 # This file (living spec)
├── pyproject.toml
├── src/
│   └── cfa/
│       ├── __init__.py
│       ├── config.py
│       ├── data/             # Polygon + synthetic data
│       ├── signals/          # Pluggable multi-factor signals
│       ├── portfolio/        # State + target generation
│       ├── sizing/           # Aggressive growth-optimal sizing
│       ├── backtest/         # Engine + dV/dt metrics
│       └── utils/
├── tests/
├── notebooks/
├── data/cache/               # Local data cache (gitignored)
└── configs/
```

---

## Current Status & Roadmap

### Phase 1 — Foundations (Current)
- [ ] Professional project setup (uv + types)
- [ ] Data layer (Polygon client + excellent synthetic generator)
- [ ] Signal protocol + 2–3 initial factors
- [ ] Portfolio state (supports existing holdings vs fresh)
- [ ] Growth-optimal / Kelly-style aggressive sizer (options-aware)
- [ ] Backtester with **primary dV/dt + robustness metrics**
- [ ] Working end-to-end example on synthetic data

### Phase 2 — Research Power
- Advanced signal research harness
- Walk-forward + regime-aware backtesting
- Monte Carlo robustness testing
- Visualization of equity curves + rate distributions

### Phase 3 — Live Path (Later)
- Abstract execution interface
- IBKR integration
- Real-time signal + sizing loop
- Risk monitoring (even in aggressive mode)

---

## Installation & Development

```bash
# Recommended (fastest)
curl -LsSf https://astral.sh/uv/install.sh | sh
uv python pin 3.11
uv sync

# Or with pip
pip install -e ".[dev]"
```

---

## Philosophy Notes

This system is intentionally **not** trying to be a "safe" or "risk-adjusted" portfolio optimizer. It is a **velocity engine**.

Most capital in traditional finance is optimized for Sharpe, drawdown, or long-term compounding. This tool is different: it is allowed (and encouraged) to be extremely aggressive in pursuit of the highest possible short-term rate of wealth increase, provided it passes the robustness filter.

With great power (and options + high Kelly fractions) comes extreme risk of ruin. The user has explicitly chosen the aggressive path.

Use responsibly. Or don't — your choice.

---

## Next Steps for Contributors / Users

1. Run the synthetic data quickstart notebook
2. Implement or improve a signal
3. Experiment with different aggressiveness levels in the sizer
4. Study the distribution of short-window rates, not just the mean

---

**Status**: Early construction. Everything is designed to be extended.

Built for maximum intellectual honesty around the stated objective.
