# QIS Portable Runtime Quickstart

This quickstart shows the intended usage pattern after the portability refactor.

## 1. Create and activate a virtual environment

```bash
cd /Users/edwardmckenzie/Desktop/QIS-BQNT
python3.11 -m venv .venv
source .venv/bin/activate
python --version
```

Expected: `Python 3.11.x`

## 2. Install the package

```bash
pip install --upgrade pip setuptools wheel
pip install -e QuantInvestStrats
```

## 3. Verify the runtime

```bash
python QuantInvestStrats/scripts/smoke_test_portable_runtime.py
```

Expected final line:

```text
[qis-smoke-test] portable runtime smoke test passed
```

## 4. Use modular imports

Do not rely on the old flat `import qis` style for day-to-day work.

```python
from qis.perfstats.config import PerfParams
from qis.perfstats.returns import to_returns
from qis.perfstats.perf_stats import compute_ra_perf_table

from qis.plots.derived.prices import plot_prices
from qis.portfolio.backtester import backtest_model_portfolio
from qis.portfolio.reports.strategy_factsheet import generate_strategy_factsheet
from qis.perfstats.regime_classifier import BenchmarkReturnsQuantilesRegime
```

## 5. Pass your own data into QIS

QIS is now an in-memory analytics and reporting engine. You must provide your own pandas objects.

```python
import numpy as np
import pandas as pd

dates = pd.date_range("2023-01-02", periods=260, freq="B")
prices = pd.DataFrame(
    {
        "AssetA": 100 * np.cumprod(1 + 0.0005 + 0.001 * np.sin(np.linspace(0, 12, len(dates)))),
        "AssetB": 100 * np.cumprod(1 + 0.0003 + 0.0008 * np.cos(np.linspace(0, 10, len(dates)))),
    },
    index=dates,
)
```

## 6. Run analytics

```python
perf_params = PerfParams(freq="W-WED", freq_reg="W-WED")

returns = to_returns(prices=prices, freq="W-WED")
perf_table = compute_ra_perf_table(prices=prices, perf_params=perf_params)
```

## 7. Plot results

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(10, 5))
plot_prices(prices=prices, perf_params=perf_params, ax=ax)
plt.show()
```

## 8. Run a portfolio backtest

```python
portfolio_data = backtest_model_portfolio(
    prices=prices,
    weights=np.array([0.6, 0.4]),
    rebalancing_freq="W-WED",
    ticker="DemoPortfolio",
)
```

## 9. Generate a factsheet

```python
figs = generate_strategy_factsheet(
    portfolio_data=portfolio_data,
    benchmark_prices=prices[["AssetA"]],
    perf_params=perf_params,
    regime_classifier=BenchmarkReturnsQuantilesRegime(freq="W-WED"),
)
```

## 10. Persist outputs outside QIS

Filesystem and SQL helpers are no longer part of the portable runtime.

Use pandas and Matplotlib directly:

```python
portfolio_data.nav.to_csv("nav.csv")
figs[0].savefig("strategy_factsheet_page1.png", dpi=300)
```

Deprecated APIs in `qis.file_utils` and `PortfolioData.save/load()` now warn and raise by design.
