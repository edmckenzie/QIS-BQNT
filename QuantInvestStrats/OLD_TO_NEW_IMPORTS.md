# Old to New Import Mapping

This table covers the most common import migrations from the old flat `import qis` style to the new modular API.

| Old usage | New usage |
|---|---|
| `import qis` | Prefer explicit module imports |
| `qis.PerfParams` | `from qis.perfstats.config import PerfParams` |
| `qis.PerfStat` | `from qis.perfstats.config import PerfStat` |
| `qis.ReturnTypes` | `from qis.perfstats.config import ReturnTypes` |
| `qis.to_returns` | `from qis.perfstats.returns import to_returns` |
| `qis.returns_to_nav` | `from qis.perfstats.returns import returns_to_nav` |
| `qis.compute_total_return` | `from qis.perfstats.returns import compute_total_return` |
| `qis.compute_pa_return` | `from qis.perfstats.returns import compute_pa_return` |
| `qis.compute_ra_perf_table` | `from qis.perfstats.perf_stats import compute_ra_perf_table` |
| `qis.compute_ra_perf_table_with_benchmark` | `from qis.perfstats.perf_stats import compute_ra_perf_table_with_benchmark` |
| `qis.BenchmarkReturnsQuantilesRegime` | `from qis.perfstats.regime_classifier import BenchmarkReturnsQuantilesRegime` |
| `qis.BenchmarkVolsQuantilesRegime` | `from qis.perfstats.regime_classifier import BenchmarkVolsQuantilesRegime` |
| `qis.TimePeriod` | `from qis.utils.dates import TimePeriod` |
| `qis.get_time_period` | `from qis.utils.dates import get_time_period` |
| `qis.get_time_period_label` | `from qis.utils.dates import get_time_period_label` |
| `qis.update_kwargs` | `from qis.utils.struct_ops import update_kwargs` |
| `qis.plot_prices` | `from qis.plots.derived.prices import plot_prices` |
| `qis.plot_prices_with_dd` | `from qis.plots.derived.prices import plot_prices_with_dd` |
| `qis.plot_rolling_perf_stat` | `from qis.plots.derived.prices import plot_rolling_perf_stat` |
| `qis.plot_ra_perf_table` | `from qis.plots.derived.perf_table import plot_ra_perf_table` |
| `qis.plot_ra_perf_table_benchmark` | `from qis.plots.derived.perf_table import plot_ra_perf_table_benchmark` |
| `qis.plot_rolling_drawdowns` | `from qis.plots.derived.drawdowns import plot_rolling_drawdowns` |
| `qis.plot_rolling_time_under_water` | `from qis.plots.derived.drawdowns import plot_rolling_time_under_water` |
| `qis.DdLegendType` | `from qis.plots.derived.drawdowns import DdLegendType` |
| `qis.LegendStats` | `from qis.plots.utils import LegendStats` |
| `qis.TrendLine` | `from qis.plots.utils import TrendLine` |
| `qis.RollingPerfStat` | `from qis.models.stats.rolling_stats import RollingPerfStat` |
| `qis.compute_ewm_vol` | `from qis.models.linear.ewm import compute_ewm_vol` |
| `qis.backtest_model_portfolio` | `from qis.portfolio.backtester import backtest_model_portfolio` |
| `qis.PortfolioData` | `from qis.portfolio.portfolio_data import PortfolioData` |
| `qis.AttributionMetric` | `from qis.portfolio.portfolio_data import AttributionMetric` |
| `qis.SnapshotPeriod` | `from qis.portfolio.portfolio_data import SnapshotPeriod` |
| `qis.MultiPortfolioData` | `from qis.portfolio.multi_portfolio_data import MultiPortfolioData` |
| `qis.generate_strategy_factsheet` | `from qis.portfolio.reports.strategy_factsheet import generate_strategy_factsheet` |
| `qis.generate_strategy_benchmark_factsheet_plt` | `from qis.portfolio.reports.strategy_benchmark_factsheet import generate_strategy_benchmark_factsheet_plt` |
| `qis.generate_multi_asset_factsheet` | `from qis.portfolio.reports.multi_assets_factsheet import generate_multi_asset_factsheet` |
| `qis.generate_multi_portfolio_factsheet` | `from qis.portfolio.reports.multi_strategy_factsheet import generate_multi_portfolio_factsheet` |
| `qis.fetch_default_report_kwargs` | `from qis.portfolio.reports.config import fetch_default_report_kwargs` |

## Removed runtime APIs

These are intentionally no longer part of the portable runtime:

| Old usage | Replacement |
|---|---|
| `qis.get_output_path()` | Manage paths outside QIS |
| `qis.get_resource_path()` | Manage paths outside QIS |
| `qis.save_df_to_csv(...)` | Use `pandas.DataFrame.to_csv(...)` |
| `qis.load_df_from_csv(...)` | Use `pandas.read_csv(...)` |
| `qis.save_fig(...)` | Use `matplotlib.figure.Figure.savefig(...)` |
| `qis.save_figs_to_pdf(...)` | Use your own PDF/export workflow |
| `qis.local_path` | Removed |
| `qis.config` | Removed |
| `qis.sql_engine` | Removed |
| `PortfolioData.save()` | Persist externally and rebuild `PortfolioData` manually |
| `PortfolioData.load()` | Load externally and rebuild `PortfolioData` manually |
