"""
Portable runtime smoke test.

This module hosts the installed console entrypoint for verifying the refactored
runtime boundary. A thin wrapper script under ``QuantInvestStrats/scripts`` calls
the same ``main()`` function for repository-local execution.
"""

from __future__ import annotations

import os
import tempfile
import warnings

temp_cache_dir = tempfile.mkdtemp(prefix="qis-cache-")
os.environ.setdefault("MPLCONFIGDIR", tempfile.mkdtemp(prefix="qis-mpl-"))
os.environ.setdefault("XDG_CACHE_HOME", temp_cache_dir)

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")


def _step(message: str) -> None:
    print(f"[qis-smoke-test] {message}")


def _require_runtime_dependencies() -> None:
    required_modules = (
        "numba",
        "numpy",
        "pandas",
        "scipy",
        "statsmodels",
        "matplotlib",
        "seaborn",
        "tabulate",
        "easydev",
    )
    missing = []
    for module_name in required_modules:
        try:
            __import__(module_name)
        except ModuleNotFoundError:
            missing.append(module_name)

    if missing:
        missing_csv = ", ".join(missing)
        raise RuntimeError(
            "Portable runtime smoke test cannot run because required dependencies "
            f"are missing: {missing_csv}. Activate the project virtual environment "
            "and reinstall with `pip install -e QuantInvestStrats`."
        )


def _build_prices() -> pd.DataFrame:
    # Use a longer daily history so rolling stats and regime classification have
    # enough observations for report generation.
    dates = pd.date_range("2023-01-02", periods=320, freq="B")
    t = np.linspace(0.0, 8.0 * np.pi, len(dates))

    # Build deterministic return paths with enough variation for rolling stats
    # and regime quantile bucketing while keeping prices strictly positive.
    asset_a_returns = 0.0005 + 0.0012 * np.sin(t) + 0.0004 * np.cos(0.5 * t)
    asset_b_returns = 0.0003 + 0.0009 * np.cos(0.8 * t) - 0.0003 * np.sin(0.3 * t)

    prices = pd.DataFrame(
        {
            "AssetA": 100.0 * np.cumprod(1.0 + asset_a_returns),
            "AssetB": 100.0 * np.cumprod(1.0 + asset_b_returns),
        },
        index=dates,
    )
    return prices


def main() -> int:
    _step("checking runtime dependencies")
    _require_runtime_dependencies()

    _step("importing public package surface")
    import qis
    import qis.models
    import qis.perfstats
    import qis.plots
    import qis.portfolio
    import qis.utils

    from qis import file_utils
    from qis.perfstats.config import PerfParams
    from qis.perfstats.regime_classifier import BenchmarkReturnsQuantilesRegime
    from qis.perfstats.perf_stats import compute_ra_perf_table
    from qis.perfstats.returns import to_returns
    from qis.portfolio.backtester import backtest_model_portfolio
    from qis.portfolio.reports.strategy_factsheet import generate_strategy_factsheet

    _step("building in-memory price data")
    prices = _build_prices()

    _step("running analytics smoke checks")
    returns = to_returns(prices=prices, freq="W-WED")
    if returns.empty:
        raise AssertionError("expected non-empty returns output")

    ra_table = compute_ra_perf_table(prices=prices)
    if ra_table.empty:
        raise AssertionError("expected non-empty risk-adjusted performance table")

    _step("running portfolio smoke checks")
    perf_params = PerfParams(freq="W-WED", freq_reg="W-WED")
    regime_classifier = BenchmarkReturnsQuantilesRegime(freq="W-WED")
    portfolio_data = backtest_model_portfolio(
        prices=prices,
        weights=np.array([0.6, 0.4]),
        rebalancing_freq="W-WED",
        ticker="SmokeTestPortfolio",
    )
    portfolio_nav = portfolio_data.get_portfolio_nav()
    if portfolio_nav.empty or portfolio_nav.isna().all():
        raise AssertionError("expected non-empty portfolio NAV output")

    figs = generate_strategy_factsheet(
        portfolio_data=portfolio_data,
        benchmark_prices=prices[["AssetA"]],
        perf_params=perf_params,
        regime_classifier=regime_classifier,
    )
    if len(figs) == 0:
        raise AssertionError("expected at least one generated factsheet figure")

    _step("verifying removed filesystem APIs fail clearly")
    warnings.simplefilter("always", DeprecationWarning)

    try:
        file_utils.get_output_path()
    except RuntimeError:
        pass
    else:
        raise AssertionError("expected file_utils.get_output_path() to raise RuntimeError")

    try:
        portfolio_data.save("smoke-test")
    except RuntimeError:
        pass
    else:
        raise AssertionError("expected PortfolioData.save() to raise RuntimeError")

    _step("portable runtime smoke test passed")
    return 0
