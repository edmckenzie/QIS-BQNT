"""
generate and load test data using yf library
"""

import pandas as pd
import yfinance as yf
from enum import Enum
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "_test_data"


def _ensure_data_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def load_etf_data() -> pd.DataFrame:
    _ensure_data_dir()
    file_path = DATA_DIR / "etf_prices.csv"
    return pd.read_csv(file_path, index_col=0, parse_dates=True)


class LocalTests(Enum):
    ETF_PRICES = 1
    TEST_LOADING = 2


def run_local_test(local_test: LocalTests):
    """Run local tests for development and debugging purposes.

    These are integration tests that download real data and generate reports.
    Use for quick verification during development.
    """

    if local_test == LocalTests.ETF_PRICES:
        prices = yf.download(tickers=['SPY', 'QQQ', 'EEM', 'TLT', 'IEF', 'LQD', 'HYG', 'SHY', 'GLD'],
                             start="2003-12-31", end=None, ignore_tz=True, auto_adjust=True)['Close']
        print(prices)
        _ensure_data_dir()
        prices.to_csv(DATA_DIR / "etf_prices.csv")

    elif local_test == LocalTests.TEST_LOADING:
        prices = load_etf_data()
        print(prices)


if __name__ == '__main__':

    run_local_test(local_test=LocalTests.ETF_PRICES)
