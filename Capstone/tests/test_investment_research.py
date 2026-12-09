from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock

from investment_research import (
    add_investment, added_candidate, history_rows, remove_investment, research_metrics,
    research_ticker, reset_investments,
)


class InvestmentResearchTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.cache = Path(directory.name)
        self.state = {}
        self.inputs = dict(fund_limits=None, history_months=60, reserve=10., target=7.5,
                           volatility_limit=10., maximum=5.)

    def fetched(self, asset_type):
        prices = {
            row[0][:7]: float(row[4]) * (1 + (i % 4) / 100)
            for i, row in enumerate(history_rows()[1:])
        }
        return Mock(return_value=({"type": asset_type, "name": "Test security", "currency": "USD"}, prices))

    def test_add_etf_and_remove(self):
        provider = self.fetched("ETF")
        record = research_ticker("SCHD", fetch=provider, cache_dir=self.cache)
        self.assertFalse(record["cached"])
        self.assertEqual(research_metrics(record)["estimates"]["months"], 60)
        add_investment(self.state, record)
        mix = added_candidate(self.state["added_investment"], self.inputs)
        self.assertEqual(mix["tickers"][-1], "SCHD")
        self.assertTrue(mix["candidate"]["rules"])
        self.assertEqual(mix["cap"], 1.)
        remove_investment(self.state)
        self.assertNotIn("added_investment", self.state)

    def test_add_stock_and_reset(self):
        record = research_ticker("AAPL", fetch=self.fetched("EQUITY"), cache_dir=self.cache)
        self.state["investment_research"] = record
        add_investment(self.state, record)
        mix = added_candidate(record, self.inputs)
        self.assertEqual(mix["cap"], .05)
        self.assertLessEqual(mix["candidate"]["weights"][-1], .05)
        reset_investments(self.state)
        self.assertFalse(self.state)

    def test_offline_and_failed_refresh_use_real_cache(self):
        research_ticker("SCHD", fetch=self.fetched("ETF"), cache_dir=self.cache)
        provider = Mock(side_effect=TimeoutError)
        record = research_ticker("SCHD", offline=True, fetch=provider, cache_dir=self.cache)
        self.assertTrue(record["cached"])
        provider.assert_not_called()
        refreshed = research_ticker("SCHD", refresh=True, fetch=provider, cache_dir=self.cache)
        self.assertEqual(refreshed["fetched_at"], record["fetched_at"])
        with self.assertRaisesRegex(ValueError, "No cached data"):
            research_ticker("AAPL", offline=True, cache_dir=self.cache)
