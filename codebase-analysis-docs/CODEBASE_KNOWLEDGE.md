# QIS Codebase Knowledge Dump (`QuantInvestStrats/qis`)

## Scope (what this doc covers)
- Code under `QuantInvestStrats/qis/**` (the `qis` Python package).
- Project metadata: `QuantInvestStrats/README.md`, `QuantInvestStrats/pyproject.toml`.
- Notebooks are intentionally excluded (`QuantInvestStrats/notebooks/**`).

Package identity:
- Package name: `qis` (`QuantInvestStrats/pyproject.toml`)
- Version: `3.5.3` (`QuantInvestStrats/pyproject.toml`)

This is a library (not a web app) aimed at quant researchers / portfolio analysts to:
- compute returns and risk-adjusted performance statistics (`qis.perfstats`)
- produce reusable matplotlib/seaborn visualizations (`qis.plots`)
- run statistical models (EWM filters, rolling stats, PCA) (`qis.models`)
- backtest weighted portfolios and generate factsheets/reports (`qis.portfolio`)

---

## Quickstart mental model (how the pieces fit)
The codebase is deliberately layered and “DataFrame-first”:
1. **You start with prices**: `pd.DataFrame(index=datetime, columns=tickers)`.
2. **Convert to returns/stats**: `qis.perfstats.returns` + `qis.perfstats.perf_stats`.
3. **Render plots/tables**: `qis.plots.*` (core primitives + `plots/derived/*` convenience wrappers).
4. **For strategies**: simulate a portfolio from `prices + weights` using `qis.portfolio.backtester.backtest_model_portfolio()`, yielding a `PortfolioData` object.
5. **Generate factsheets**: call report builders in `qis.portfolio.reports.*`, which are mostly “matplotlib figure assembly” (gridspec pages with many subplots).

---

## Configuration (post-refactor)
QIS no longer requires a repo-local `QuantInvestStrats/qis/settings.yaml` to import or run core analytics.
Paths and DB configuration are resolved lazily in `QuantInvestStrats/qis/config.py` with this precedence:
1) Explicit function arguments (e.g., `local_path=...`, `db_url=...`)
2) Environment variables: `QIS_RESOURCE_PATH`, `QIS_OUTPUT_PATH`, `QIS_CACHE_PATH`, `QIS_DB_URL`
3) User config file: `~/.config/qis/config.yaml` (platform-specific via `platformdirs`)
4) Legacy `QuantInvestStrats/qis/settings.yaml` (fallback only)
5) Safe defaults under OS user data/cache directories

Key entrypoints:
- `get_config()` / `get_resource_dir()` / `get_output_dir()` / `get_cache_dir()` (`QuantInvestStrats/qis/config.py`)
- `get_output_path()` / `get_resource_path()` now delegate to config (`QuantInvestStrats/qis/file_utils.py`)
- SQL requires a DB URL at call time (`QuantInvestStrats/qis/sql_engine.py`)

Breaking change (post-refactor):
- `qis.local_path` is no longer imported into the top-level `qis` namespace. Import it directly if needed: `import qis.local_path`.

## Repository map (high signal)
Top-level project:
- `QuantInvestStrats/README.md`: library overview and examples (also describes the intended dependency layering).
- `QuantInvestStrats/pyproject.toml`: packaging + dependencies.

Package root:
- `QuantInvestStrats/qis/__init__.py`: **flat namespace aggregator** (re-exports many functions/classes).
- `QuantInvestStrats/qis/settings.yaml`: **local environment config** (paths + DB URL placeholders).
- `QuantInvestStrats/qis/local_path.py`: reads `settings.yaml` and returns resource/output paths.
- `QuantInvestStrats/qis/file_utils.py`: path management + load/save DataFrames (CSV/Excel/Feather/Parquet) and figure export.
- `QuantInvestStrats/qis/sql_engine.py`: SQLAlchemy engine creation + read/write “df dict” to SQL tables.
- `QuantInvestStrats/qis/test_data.py`: sample ETF data loader/downloader (via `yfinance`), with local CSV cache.

Major modules (layered):
- `QuantInvestStrats/qis/utils/**`: pandas/numpy/date utilities + formatting helpers.
- `QuantInvestStrats/qis/perfstats/**`: returns, risk/return stats, drawdowns, regime classification, regressions.
- `QuantInvestStrats/qis/plots/**`: plotting primitives and derived convenience wrappers.
- `QuantInvestStrats/qis/models/**`: statistical/model utilities (EWM, rolling stats, PCA, bootstrap, etc.).
- `QuantInvestStrats/qis/portfolio/**`: portfolio simulation/backtesting, risk analytics, and report generation.

---

## Architecture (layering + dependency conventions)
The intended dependency chain is documented explicitly in `QuantInvestStrats/README.md`:
`qis.utils` → `qis.perfstats` → `qis.plots` → `qis.models` → `qis.portfolio`.

Diagrams (source-of-truth diagram files you can render with Mermaid):
- `codebase-analysis-docs/assets/architecture_layers.mmd`
- `codebase-analysis-docs/assets/dataflow_perfstats_to_plots.mmd`
- `codebase-analysis-docs/assets/dataflow_backtest_to_factsheet.mmd`

---

## Public API surface (how “import qis” works)
### The key convention
`QuantInvestStrats/qis/__init__.py` re-exports:
- a curated list of I/O helpers from `QuantInvestStrats/qis/file_utils.py` (e.g., `save_df_to_csv`, `load_df_from_parquet`, `save_figs_to_pdf`, `timer`, `FileTypes`)
- **everything** from:
  - `QuantInvestStrats/qis/utils/__init__.py` (dates, grouping, string formatting, weights helpers, etc.)
  - `QuantInvestStrats/qis/perfstats/__init__.py`
  - `QuantInvestStrats/qis/plots/__init__.py`
  - `QuantInvestStrats/qis/models/__init__.py`
  - `QuantInvestStrats/qis/portfolio/__init__.py`

Net effect: `import qis as qis` is meant to give a “single flat namespace” for most library functionality.

### High-value entrypoints (recommended to anchor feature work)
Time + scheduling:
- `TimePeriod`, `generate_dates_schedule`, `generate_rebalancing_indicators` (`QuantInvestStrats/qis/utils/dates.py`)

Core performance stats:
- `PerfParams`, `PerfStat` (`QuantInvestStrats/qis/perfstats/config.py`)
- `to_returns`, `returns_to_nav`, `compute_total_return`, `compute_pa_return` (`QuantInvestStrats/qis/perfstats/returns.py`)
- `compute_ra_perf_table`, `compute_ra_perf_table_with_benchmark` (`QuantInvestStrats/qis/perfstats/perf_stats.py`)

Regime analysis:
- `RegimeClassifier`, `BenchmarkReturnsQuantilesRegime` (`QuantInvestStrats/qis/perfstats/regime_classifier.py`)

Plots:
- `plot_time_series`, `plot_df_table` (`QuantInvestStrats/qis/plots/time_series.py`, `QuantInvestStrats/qis/plots/table.py`)
- `plot_prices`, `plot_prices_with_dd` (`QuantInvestStrats/qis/plots/derived/prices.py`)
- `plot_ra_perf_table`, `plot_ra_perf_table_benchmark` (`QuantInvestStrats/qis/plots/derived/perf_table.py`)
- `plot_rolling_drawdowns`, `plot_rolling_time_under_water` (`QuantInvestStrats/qis/plots/derived/drawdowns.py`)

Portfolio simulation and reporting:
- `backtest_model_portfolio` (`QuantInvestStrats/qis/portfolio/backtester.py`)
- `PortfolioData`, `MultiPortfolioData` (`QuantInvestStrats/qis/portfolio/portfolio_data.py`, `QuantInvestStrats/qis/portfolio/multi_portfolio_data.py`)
- `generate_strategy_factsheet` (`QuantInvestStrats/qis/portfolio/reports/strategy_factsheet.py`)
- `generate_multi_asset_factsheet` (`QuantInvestStrats/qis/portfolio/reports/multi_assets_factsheet.py`)
- `generate_strategy_benchmark_factsheet_plt` (`QuantInvestStrats/qis/portfolio/reports/strategy_benchmark_factsheet.py`)
- `generate_multi_portfolio_factsheet` (`QuantInvestStrats/qis/portfolio/reports/multi_strategy_factsheet.py`)

---

## Core data contracts (“schemas”)
This library is DataFrame-centric; most “interfaces” are implicit via pandas object shapes.

### Prices schema
Used broadly across `perfstats`, `plots`, and `portfolio`.
- Type: `pd.DataFrame`
- Index: `pd.DatetimeIndex` (often regular frequencies like `'B'`, `'W-WED'`, `'ME'`, `'QE'`)
- Columns: tickers/instrument identifiers (`str`)
- Values: strictly positive prices are expected in some computations (e.g., log returns in `qis.perfstats.returns.to_returns()`).

### Returns schema
Produced by `qis.perfstats.returns.to_returns()` (`QuantInvestStrats/qis/perfstats/returns.py`):
- Type: `pd.Series` or `pd.DataFrame`
- Index: same or resampled `pd.DatetimeIndex`
- Values depend on `ReturnTypes` (`QuantInvestStrats/qis/perfstats/config.py`):
  - relative returns: `S1/S0 - 1`
  - log returns: `ln(S1) - ln(S0)`
  - difference/levels variants are supported.

### Weights schema (portfolio)
Consumed by `qis.portfolio.backtester.backtest_model_portfolio()` (`QuantInvestStrats/qis/portfolio/backtester.py`):
- Allowed inputs:
  - `Dict[str, float]` (mapped to the `prices.columns` order)
  - `List[float]` / `np.ndarray` (must match number of instruments)
  - `pd.Series` (mapped to dict first)
  - `pd.DataFrame` indexed by rebalancing dates (columns must be subset of `prices.columns`)
- Key alignment behavior:
  - for `Dict` / array inputs: the backtester constructs a `portfolio_weights` DataFrame on computed rebalancing dates.
  - for `pd.DataFrame` input weights: weights are aligned to `prices.index` and rebalancing indicators are set via `set_rebalancing_timeindex_on_given_timeindex()` (`QuantInvestStrats/qis/utils/dates.py`).

### PortfolioData persisted datasets
`PortfolioData.save()` / `PortfolioData.load()` (`QuantInvestStrats/qis/portfolio/portfolio_data.py`) serialize to “df dict” keys:
- `nav`, `prices`, `weights`, `units`, `instrument_pnl`, `realized_costs`, `group_data`

The I/O implementation is delegated to `qis.save_df_dict_to_csv()` / `qis.load_df_dict_from_csv()` (re-exported from `QuantInvestStrats/qis/file_utils.py` via `QuantInvestStrats/qis/__init__.py`).

---

# Feature-by-feature analysis

## 1) Time + resampling primitives
### Business purpose
Standardize time windows, labeling, and schedule construction for:
- performance measurement periods
- rebalancing schedules
- “rolling window” computations

### Key entrypoints
- `class TimePeriod` (`QuantInvestStrats/qis/utils/dates.py`)
  - `locate(df)` truncates a Series/DataFrame to `[start:end]` with timezone awareness.
  - `to_pd_datetime_index(freq=...)` creates a schedule inside the time period.
  - `get_time_period_an()` returns annualized length via `get_time_to_maturity()`.
- `generate_dates_schedule(time_period, freq, ...)` (`QuantInvestStrats/qis/utils/dates.py`): builds a schedule with options for including explicit start/end dates.
- `generate_rebalancing_indicators(df/index, freq, ...)` (`QuantInvestStrats/qis/utils/dates.py`): marks dates on an existing index where rebalancing should occur (with off-grid mapping).
- `set_rebalancing_timeindex_on_given_timeindex(given_index, rebalancing_index)` (`QuantInvestStrats/qis/utils/dates.py`): core “snap schedule dates to data grid” helper.
- `find_upto_date_from_datetime_index(index, date)` (`QuantInvestStrats/qis/utils/dates.py`): used where covar updates or factor loading updates are sparser than weights.

### Edge cases / gotchas
- Timezone handling: `TimePeriod.locate()` tries to localize start/end when the data index has a timezone (`QuantInvestStrats/qis/utils/dates.py`).
- Off-grid rebalancing: schedule dates not in `given_index` are “bfilled” to the next available index point (`set_rebalancing_timeindex_on_given_timeindex()`).

---

## 2) Return & performance computation
### Business purpose
Compute the core metrics that feed tables/plots/factsheets:
- total return, annualized return, vol, Sharpe, drawdowns, tails (skew/kurtosis)
- optional benchmarked alpha/beta/R²

### Key types
- `PerfParams` (`QuantInvestStrats/qis/perfstats/config.py`)
  - Controls sampling frequencies for volatility, drawdowns, regressions, etc.
  - Important fields: `freq_vol`, `freq_drawdown`, `freq_reg`, `return_type`, `rates_data`.
- `PerfStat` (`QuantInvestStrats/qis/perfstats/config.py`)
  - An enum of named stats with formatting metadata (via `ColVar` in `QuantInvestStrats/qis/utils/generic.py`).

### Key entrypoints
Returns transforms:
- `to_returns(prices, return_type=..., freq=..., ...)` (`QuantInvestStrats/qis/perfstats/returns.py`)
  - Handles resampling via `prices_at_freq()` and masks invalid prices (NaNs or <= 0 for log return computation).
  - Critical options: `is_log_returns`, `drop_first`, `is_first_zero`.
- `returns_to_nav(returns, ...)` (`QuantInvestStrats/qis/perfstats/returns.py`): convert return streams to NAV-like price paths.

Performance tables:
- `compute_ra_perf_table(prices, perf_params)` (`QuantInvestStrats/qis/perfstats/perf_stats.py`)
  - Builds performance + risk tables, then computes Sharpe-like ratios using inferred annualization from `infer_annualisation_factor_from_df()` (`QuantInvestStrats/qis/utils/annualisation.py`).
- `compute_ra_perf_table_with_benchmark(prices, benchmark, ...)` (`QuantInvestStrats/qis/perfstats/perf_stats.py`)
  - Adds benchmark regression outputs (alpha/beta/R²) for each asset relative to the benchmark (see `PerfStat.ALPHA_*`, `PerfStat.BETA`, `PerfStat.R2` in `QuantInvestStrats/qis/perfstats/config.py`).

Drawdowns:
- `compute_rolling_drawdowns(prices)` (`QuantInvestStrats/qis/perfstats/perf_stats.py`)
- `compute_rolling_drawdown_time_under_water(prices)` (`QuantInvestStrats/qis/perfstats/perf_stats.py`)

### Side effects
Mostly pure computations (in-memory). Side effects tend to be in plotting/reporting layers.

---

## 3) Regime classification (bear/normal/bull, vol regimes)
### Business purpose
Partition time periods into regimes (e.g., market drawdowns vs rallies) to compute conditional performance and to shade plots.

### Key entrypoints
- `class RegimeClassifier` (abstract base) (`QuantInvestStrats/qis/perfstats/regime_classifier.py`)
  - `compute_sampled_returns_with_regime_id()` (subclasses implement)
  - `compute_regimes_pa_perf_table(...)` (template method: regimes → conditional perf tables)
- Concrete implementations:
  - `BenchmarkReturnsQuantilesRegime` (`QuantInvestStrats/qis/perfstats/regime_classifier.py`)
  - `BenchmarkVolsQuantilesRegime` (`QuantInvestStrats/qis/perfstats/regime_classifier.py`)
  - `BenchmarkReturnsPositiveNegativeRegime` (`QuantInvestStrats/qis/perfstats/regime_classifier.py`)

### Outputs
- Regime-conditioned performance tables are produced by:
  - `compute_regimes_pa_perf_table_from_sampled_returns(...)` (`QuantInvestStrats/qis/perfstats/regime_classifier.py`)
  - Which internally calls `pt.compute_ra_perf_table_with_benchmark(...)` (aliased as `pt` to `qis.perfstats.perf_stats`).

### Plot interaction
Regime data is used in plotting layers to add “background shading” (see usage in `QuantInvestStrats/qis/plots/derived/prices.py` and factsheet reports like `QuantInvestStrats/qis/portfolio/reports/strategy_factsheet.py`).

---

## 4) Plotting & derived visual layers
### Business purpose
Provide consistent, reusable plotting primitives (time series, tables, scatters) and “derived” wrappers that:
- compute stats for legend labels/tables
- apply consistent formatting and layout

### Core plotting primitives
- `plot_time_series(df, ...)` (`QuantInvestStrats/qis/plots/time_series.py`)
  - Uses seaborn lineplot, optional trend-line overlays (`TrendLine`), and rich legend label generation (`LegendStats` from `QuantInvestStrats/qis/plots/utils.py`).
- `plot_df_table(df, ...)` (`QuantInvestStrats/qis/plots/table.py`)
  - Renders pandas data into a matplotlib table; supports heatmap coloring via `compute_heatmap_colors()` (`QuantInvestStrats/qis/plots/utils.py`).
- Formatting helpers:
  - `TrendLine`, `LastLabel`, `LegendStats`, `get_legend_lines()` (`QuantInvestStrats/qis/plots/utils.py`)

### Derived “analytics + plotting” wrappers
Prices/performance:
- `plot_prices()` (`QuantInvestStrats/qis/plots/derived/prices.py`)
  - Builds legend labels using `get_performance_labels_for_stats()` which calls `qis.perfstats.perf_stats.compute_ra_perf_table()`.
- `plot_prices_with_dd()` (`QuantInvestStrats/qis/plots/derived/prices.py`)

Tables:
- `plot_ra_perf_table()` and `plot_ra_perf_table_benchmark()` (`QuantInvestStrats/qis/plots/derived/perf_table.py`)
  - Compute numeric tables via `qis.perfstats.perf_stats.*`, then string-format for display using `PerfStat.to_format()` and helpers in `qis.utils.df_str`.

Drawdowns:
- `plot_rolling_drawdowns()` and `plot_rolling_time_under_water()` (`QuantInvestStrats/qis/plots/derived/drawdowns.py`)
  - Use `qis.perfstats.perf_stats.compute_rolling_drawdowns()` / `compute_rolling_drawdown_time_under_water()`.

### Edge cases / gotchas
- Many plotting functions assume “no duplicated columns”; `get_performance_labels_for_stats()` explicitly checks `prices.columns.duplicated()` and raises (`QuantInvestStrats/qis/plots/derived/prices.py`).
- Legends can become huge if many columns; in reports, grouping is often enforced when the universe is large.

---

## 5) Statistical models (key internals)
### Business purpose
Provide reusable statistical filters and models for:
- volatility/covariance estimation
- rolling stats
- factor model betas/attribution

### Exponentially weighted moving average (EWM)
Core implementation:
- `ewm_recursion(a, init_value, ewm_lambda/span, nan_backfill, ...)` (`QuantInvestStrats/qis/models/linear/ewm.py`)
  - `@numba.njit` recursion with several NaN backfill policies (`NanBackfill` enum).
Covariance / correlation:
- `compute_ewm_covar(a, ..., is_corr=False)` (`QuantInvestStrats/qis/models/linear/ewm.py`)
  - Computes an EWM covariance matrix, optionally normalized to correlation.

Key design nuance:
- Many model/risk functions convert inputs to finite numpy via `qis.utils.np_ops.to_finite_np()` and then shift weights by one period (see risk functions below).

### Rolling performance stats
- `compute_rolling_perf_stat(prices, rolling_perf_stat, roll_freq, roll_periods)` (`QuantInvestStrats/qis/models/stats/rolling_stats.py`)
  - Implements rolling total returns, p.a. returns, vols, Sharpes, skew, EWMA vol.

### PCA utilities
- `apply_pca(cmatrix, ...)`, `compute_data_pca_r2(data, ...)` (`QuantInvestStrats/qis/models/linear/pca.py`)
  - Typically applied to an EWM correlation tensor from `models/linear/ewm.py`.

---

## 6) Portfolio simulation/backtesting
### Business purpose
Simulate a portfolio NAV time series (and derived weights/units/costs) from:
- instrument price history
- portfolio weights (static or time-varying)

### Key entrypoints
- `backtest_model_portfolio(prices, weights, rebalancing_freq='QE', ...) -> PortfolioData`
  (`QuantInvestStrats/qis/portfolio/backtester.py`)
  - Validates types and aligns weights to `prices.columns`.
  - Constructs `portfolio_weights` on rebalancing dates, and computes an `is_rebalancing` indicator series.
  - Converts funding/management fee/carry inputs to “dt-scaled” series via `qis.utils.df_ops.multiply_df_by_dt()`.
  - Calls the numba-accelerated engine and wraps results in `PortfolioData`.

Numba engine:
- `backtest_rebalanced_portfolio(prices: np.ndarray, weights: np.ndarray, is_rebalancing: np.ndarray, ...)`
  (`QuantInvestStrats/qis/portfolio/backtester.py`)
  - Maintains per-instrument `units`, portfolio `nav`, and `cash_balances`.
  - Optional rebalancing costs apply proportional transaction costs on unit changes.

### Edge cases / gotchas
- Weight alignment: dict/array weights must match `prices.columns` exactly; DataFrame weights must have a start date not after the price start date (`backtest_model_portfolio()`).
- Rebalancing schedule snapping: weight rebalancing dates that are off the price index are snapped forward to the next available price date (`qis.utils.dates.set_rebalancing_timeindex_on_given_timeindex()`).

---

## 7) Portfolio containers: `PortfolioData` and `MultiPortfolioData`

### `PortfolioData`
File: `QuantInvestStrats/qis/portfolio/portfolio_data.py`

#### Business purpose
Serve as the canonical “strategy run artifact”:
- NAV (with fees/costs applied)
- weights/units/prices
- per-instrument PnL and realized costs
- grouping metadata for asset-class rollups
- optional benchmark prices and signal decomposition inputs

#### Construction + invariants
`PortfolioData` is a `@dataclass`. `PortfolioData.__post_init__()` enforces defaults and derived fields:
- `nav` is coerced from single-column DataFrame to Series.
- If `prices` is None, it defaults to `nav.to_frame()`.
- If `weights` / `units` are None, defaults to “delta-1” (all 1.0) on `prices`.
- If `instrument_pnl` is None, defaults to `prices.pct_change() * weights.shift(1)` (with NaNs filled as 0.0).
- If `group_data` is None, instruments are their own groups (`group_data = Series(columns, index=columns)`).

#### Persistence contract
- `PortfolioData.save(ticker, local_path='./')` writes a dict of DataFrames/Series to CSVs (`qis.save_df_dict_to_csv`).
- `PortfolioData.load(ticker)` reads back the standard key set (`dataset_keys = [...]`) via `qis.load_df_dict_from_csv`.

#### High-impact analytics methods (non-exhaustive)
- Turnover and costs:
  - `get_turnover(...)` and `get_costs(...)` (`QuantInvestStrats/qis/portfolio/portfolio_data.py`)
    - Two turnover modes:
      - unit-based turnover uses `units.diff().abs() * prices` normalized by absolute exposure
      - weight-based turnover uses `input_weights.diff().abs()`
    - Optional group aggregation via `qis.utils.df_groups.agg_df_by_groups_ax1`.
- Benchmark beta/alpha attribution:
  - `compute_portfolio_benchmark_betas(...)` calls `qis.portfolio.risk.ewm_factor_model.compute_portfolio_ewm_benchmark_betas()`.
  - `compute_portfolio_benchmark_attribution(...)` calls `compute_portfolio_benchmark_ewm_beta_alpha_attribution()`.

### `MultiPortfolioData`
File: `QuantInvestStrats/qis/portfolio/multi_portfolio_data.py`

#### Business purpose
Enable consistent comparison reporting across multiple `PortfolioData` objects:
- aligned NAVs (`MultiPortfolioData.navs`)
- benchmark-aware tables/plots
- tracking error computations vs benchmark using a passed covariance dictionary

#### Key capabilities
- `get_ra_perf_table(...)` builds benchmarked RA tables using `qis.plots.derived.perf_table.get_ra_perf_benchmark_columns()`.
- `compute_tracking_error_implied_by_covar(...)` computes ex-ante TE from covar snapshots and weight differences.

---

## 8) Portfolio risk analytics
### Exponentially-weighted VaR / vol
File: `QuantInvestStrats/qis/portfolio/risk/ewm_covar_risk.py`
- `compute_portfolio_vol(returns, weights, ...)`:
  - aligns inputs, shifts weights by 1 period (`weights.shift(1)`), converts to finite numpy, and computes EWM variance via `compute_portfolio_var_np()`.
- `limit_weights_to_max_var_limit(weights, vols, max_var_limit_bp, ...)` (`@njit`):
  - caps weights so instrument-level VaR does not breach a basis-point threshold.

### Risk contributions
File: `QuantInvestStrats/qis/portfolio/risk/contributions.py`
- `compute_portfolio_risk_contributions(w, covar)` computes per-asset contributions as:
  - `portfolio_vol = sqrt(w' Σ w)`
  - `marginal = Σ w`
  - `rc = (marginal ⊙ w) / portfolio_vol`
- `compute_benchmark_portfolio_risk_contributions(...)` computes active risk contributions vs benchmark.

### Factor models (EWM)
Files:
- `QuantInvestStrats/qis/portfolio/risk/factor_model.py` (base `LinearModel` and attribution utilities)
- `QuantInvestStrats/qis/portfolio/risk/ewm_factor_model.py` (EWM implementation)

Key entrypoints:
- `EwmLinearModel.fit(...)` computes a time series tensor of betas via `qis.models.linear.ewm.compute_ewm_xy_beta_tensor()` and converts it to a dict of DataFrames with `qis.utils.df_ops.np_txy_tensor_to_pd_dict()`.
- `compute_portfolio_ewm_benchmark_betas(...)` estimates benchmark factor exposures by aggregating instrument betas with portfolio weights.
- `compute_portfolio_benchmark_ewm_beta_alpha_attribution(...)` creates a “beta * benchmark return + alpha” decomposition for portfolio NAV.

---

## 9) Factsheets & reports (matplotlib)
### Report configuration
File: `QuantInvestStrats/qis/portfolio/reports/config.py`
- `FactsheetConfig` is a NamedTuple defining “reporting presets” (frequencies, rolling windows, etc.).
- `fetch_default_report_kwargs(...)` / `fetch_factsheet_config_kwargs(...)` build:
  - a `PerfParams` instance
  - a `BenchmarkReturnsQuantilesRegime` classifier
  - a kwargs dict for plots/tables
- External integration: uses `yfinance.download('^IRX', ...)` to obtain a 3M rate series when `add_rates_data=True`.

### Strategy factsheet (single PortfolioData)
File: `QuantInvestStrats/qis/portfolio/reports/strategy_factsheet.py`
- `generate_strategy_factsheet(portfolio_data, benchmark_prices, ...) -> List[plt.Figure]`
  - Composes a portrait A4 figure (gridspec) containing:
    - cumulative performance with regime shading
    - drawdowns + time-under-water
    - rolling performance stats
    - exposures stack plot
    - turnover and costs time series
    - RA performance tables (benchmark-aware)
  - Automatically switches to grouped reporting if `len(weights.columns) >= 10` unless explicitly overridden.

### Multi-asset factsheet (prices universe)
File: `QuantInvestStrats/qis/portfolio/reports/multi_assets_factsheet.py`
- `class MultiAssetsReport(prices, benchmark_prices, ...)`
  - Provides methods: `plot_nav`, `plot_drawdowns`, `plot_ra_perf_table`, `plot_corr_table`, `plot_regime_data`, etc.
- `generate_multi_asset_factsheet(prices, benchmark_prices, ...)` orchestrates a one-page report layout.

### Strategy vs benchmark factsheet (MultiPortfolioData)
File: `QuantInvestStrats/qis/portfolio/reports/strategy_benchmark_factsheet.py`
- `generate_strategy_benchmark_factsheet_plt(multi_portfolio_data, strategy_idx=0, benchmark_idx=1, ...)`
  - Produces:
    - page 1: strategy factsheet
    - page 2: strategy vs benchmark comparison plots/tables
    - optional: Brinson attribution page (`add_brinson_attribution=True`)

### Multi-strategy factsheet (cross-sectional comparison)
File: `QuantInvestStrats/qis/portfolio/reports/multi_strategy_factsheet.py`
- `generate_multi_portfolio_factsheet(multi_portfolio_data, ...)`
  - Focuses on “many strategies” comparison: NAVs, drawdowns, perf table, periodic returns heatmap, correlations, betas, scatter.

### Brinson attribution
File: `QuantInvestStrats/qis/portfolio/reports/brinson_attribution.py`
- `compute_brinson_attribution_table(...)`
  - Aggregates PnL and weights by an `asset_class_data` grouping and computes:
    - allocation effect
    - selection effect
    - (optional) interaction effect
  - Returns both summary tables and time series suitable for plotting.

---

## 10) Data I/O utilities (files + SQL)
### Local paths (critical coupling)
Files:
- `QuantInvestStrats/qis/settings.yaml`
- `QuantInvestStrats/qis/local_path.py`

`settings.yaml` contains keys like `RESOURCE_PATH`, `OUTPUT_PATH`, and `AWS_POSTGRES`, but ships with placeholders.
Many workflows assume this file is configured correctly for your machine.

### File I/O helpers
File: `QuantInvestStrats/qis/file_utils.py`
- Defines `FileTypes` (extensions + standard folders) and helper `get_local_file_path(...)`.
- Implements save/load for:
  - CSV, Excel, Feather, Parquet (including dict-of-DataFrames variants)
  - figure output and “save figs to PDF” workflows
- Uses `LOCAL_PATHS = get_paths()` which reads `settings.yaml` via `qis.local_path.get_paths()`.

### SQL helpers
File: `QuantInvestStrats/qis/sql_engine.py`
- `get_engine(path='AWS_POSTGRES')` reads the SQL URL from `settings.yaml`.
- `save_df_dict_to_sql(engine, table_name, dfs, if_exists=...)` writes each df under `f"{table_name}_{key}"`.
- `load_df_dict_from_sql(engine, table_name, dataset_keys, ...)` reads those tables back into a dict.

---

# Things you must know before changing code (gotchas)

## Configuration now resolved lazily (no import-time settings)
- Core paths are resolved via `QuantInvestStrats/qis/config.py` with precedence: explicit args → env vars → user config → legacy repo `settings.yaml` → OS defaults.
- `QuantInvestStrats/qis/file_utils.py` delegates `get_resource_path()` / `get_output_path()` to config, so importing `qis` no longer requires a local `settings.yaml`.
- SQL helpers require a DB URL at call time (`QIS_DB_URL` or explicit `db_url`) and import SQLAlchemy lazily (`QuantInvestStrats/qis/sql_engine.py`).

## Frequency strings are “business logic”
- Many defaults rely on pandas frequencies like `'W-WED'`, `'ME'`, `'QE'`, `'B'`:
  - default `PerfParams(freq='ME', ...)` behavior (`QuantInvestStrats/qis/perfstats/config.py`)
  - report defaults (`FactsheetConfig`) (`QuantInvestStrats/qis/portfolio/reports/config.py`)
  - rolling-window choices assume trading calendars (e.g., 260 business days)

## Alignment and lag conventions
- Risk computations often **shift weights by 1 period** before applying returns (`compute_portfolio_vol()` in `QuantInvestStrats/qis/portfolio/risk/ewm_covar_risk.py`).
- Backtester rebalances on schedule dates snapped to the next available price index date (`QuantInvestStrats/qis/utils/dates.py`).

## NaN handling is pervasive and policy-driven
- `to_returns()` masks invalid prices and optionally forward-fills (`QuantInvestStrats/qis/perfstats/returns.py`).
- EWM recursion has explicit NaN backfill modes (`NanBackfill` in `QuantInvestStrats/qis/models/linear/ewm.py`).

## Large universes require grouping for report readability
- Factsheets frequently switch to grouped reporting when there are many instruments (e.g., `generate_strategy_factsheet()` checks `len(weights.columns) >= 10` in `QuantInvestStrats/qis/portfolio/reports/strategy_factsheet.py`).

---

# Technical reference (key symbols)

## “Core primitives”
- `TimePeriod` (`QuantInvestStrats/qis/utils/dates.py`)
- `PerfParams`, `PerfStat` (`QuantInvestStrats/qis/perfstats/config.py`)
- `PortfolioData`, `MultiPortfolioData`, `StrategySignalData` (`QuantInvestStrats/qis/portfolio/portfolio_data.py`, `QuantInvestStrats/qis/portfolio/multi_portfolio_data.py`, `QuantInvestStrats/qis/portfolio/signal_data.py`)

## Backtesting
- `backtest_model_portfolio()`, `backtest_rebalanced_portfolio()` (`QuantInvestStrats/qis/portfolio/backtester.py`)

## Performance stats
- `to_returns()`, `compute_total_return()`, `compute_pa_return()` (`QuantInvestStrats/qis/perfstats/returns.py`)
- `compute_ra_perf_table()`, `compute_ra_perf_table_with_benchmark()` (`QuantInvestStrats/qis/perfstats/perf_stats.py`)

## Plotting
- `plot_time_series()` (`QuantInvestStrats/qis/plots/time_series.py`)
- `plot_df_table()` (`QuantInvestStrats/qis/plots/table.py`)
- `plot_prices()`, `plot_prices_with_dd()` (`QuantInvestStrats/qis/plots/derived/prices.py`)
- `plot_ra_perf_table()` (`QuantInvestStrats/qis/plots/derived/perf_table.py`)

## Risk
- `compute_portfolio_vol()`, `compute_portfolio_correlated_var_by_groups()` (`QuantInvestStrats/qis/portfolio/risk/ewm_covar_risk.py`)
- `compute_portfolio_risk_contributions()` (`QuantInvestStrats/qis/portfolio/risk/contributions.py`)
- `EwmLinearModel`, `estimate_ewm_factor_model()` (`QuantInvestStrats/qis/portfolio/risk/ewm_factor_model.py`)

---

# Glossary (domain terms as used here)
- **NAV**: Net asset value / cumulative portfolio value curve (often a price-like series). See `PortfolioData.nav` (`QuantInvestStrats/qis/portfolio/portfolio_data.py`).
- **Drawdown (DD)**: peak-to-trough decline; computed from NAV/prices in `compute_rolling_drawdowns()` (`QuantInvestStrats/qis/perfstats/perf_stats.py`).
- **Time under water**: duration spent below previous peak; computed in `compute_rolling_drawdown_time_under_water()` (`QuantInvestStrats/qis/perfstats/perf_stats.py`).
- **Turnover**: absolute trading activity (units or weights); computed in `PortfolioData.get_turnover()` (`QuantInvestStrats/qis/portfolio/portfolio_data.py`).
- **Costs**: realized trading costs tracked per instrument and normalized to NAV in `PortfolioData.get_costs()` (`QuantInvestStrats/qis/portfolio/portfolio_data.py`).
- **VaR**: Value-at-Risk proxy using EWM vol/covar (`QuantInvestStrats/qis/portfolio/risk/ewm_covar_risk.py`).
- **Regime (bear/normal/bull)**: classification of time periods based on benchmark return quantiles (`BenchmarkReturnsQuantilesRegime` in `QuantInvestStrats/qis/perfstats/regime_classifier.py`).
- **Alpha/Beta/R²**: regression-based benchmark attribution metrics in RA tables (`QuantInvestStrats/qis/perfstats/perf_stats.py` + `PerfStat` definitions in `QuantInvestStrats/qis/perfstats/config.py`).
- **Tracking error (TE)**: volatility of active returns vs benchmark; in this codebase computed both ex-ante via covar (`MultiPortfolioData.compute_tracking_error_implied_by_covar()`) and realized via PnL diffs (`QuantInvestStrats/qis/portfolio/multi_portfolio_data.py`).
- **Brinson attribution**: allocation/selection decomposition vs benchmark (`QuantInvestStrats/qis/portfolio/reports/brinson_attribution.py`).

---

```text
STATE BLOCK
- Last updated: 2026-02-28 09:07:36 AEDT
- Coverage:
  - Phase 1: done (overview + repo map + public API conventions)
  - Phase 2: done (component map + data contracts + cross-cutting concerns)
  - Phase 3: done (feature breakdown for core modules + reports)
  - Phase 4: done (gotchas section)
  - Phase 5: done (technical reference + glossary)
- Open questions / TODOs:
  - Some module READMEs are placeholders ("TO DO"): e.g. `QuantInvestStrats/qis/utils/README.md`, `QuantInvestStrats/qis/portfolio/README.md`.
  - Plot regime shading implementation is used but not fully detailed here (search for `add_bnb_regime_shadows` usage under `QuantInvestStrats/qis/plots/derived/*`).
  - This doc intentionally does not enumerate every single re-exported symbol from `qis.utils/__init__.py` / `qis.plots/__init__.py`; it lists the highest-leverage entrypoints.
```
