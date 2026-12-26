"""Offline tests for update_market.py. All prices here are made up; nothing is downloaded."""

import sys
import types
import unittest
from unittest.mock import patch

import pandas as pd

import update_market

DAYS = pd.bdate_range("2026-01-01", "2026-12-24", tz="Asia/Taipei")
CLOSES = pd.Series([100.0 + i for i in range(len(DAYS))], index=DAYS)


class FakeTicker:
    """Reads start and period as yfinance 1.9 does: a start alone runs to today, start + period ends there."""

    def __init__(self, symbol):
        self.symbol = symbol

    def history(self, start=None, period=None, **_):
        begin = pd.Timestamp(start, tz="Asia/Taipei")
        end = begin + pd.DateOffset(months=int(period[:-2])) if period else DAYS[-1]
        return pd.DataFrame({"Close": CLOSES[begin:end]})


class FetchPerfTests(unittest.TestCase):
    def perf(self, start):
        with patch.dict(sys.modules, {"yfinance": types.SimpleNamespace(Ticker=FakeTicker)}):
            return update_market.fetch_perf("2330.TW", start)

    def test_prices_run_from_the_first_mention_to_the_latest_close(self):
        perf = self.perf("2026-04-15")
        self.assertEqual((perf["start_date"], perf["end_date"]), ("2026-04-15", "2026-12-24"))
        self.assertEqual(perf["end_close"], CLOSES.iloc[-1])
        self.assertEqual(perf["days_elapsed"], 253)

    def test_a_first_mention_on_a_weekend_starts_at_the_next_close(self):
        self.assertEqual(self.perf("2026-12-19")["start_date"], "2026-12-21")


if __name__ == "__main__":
    unittest.main()
