"""Independently recompute the original case from frozen assumptions and observations."""
import csv
import json
from math import exp, sqrt
from pathlib import Path
from statistics import mean
import unittest

from decision import evaluate
from studio_analysis import pro_forma, project_balance

ROOT = Path(__file__).resolve().parents[1]
SEGMENTS = {
    "service": ("service_volume_growth", "service_yield_growth"),
    "processing": ("transaction_growth", "processing_yield_growth"),
    "international": ("cross_border_growth", "international_yield_growth"),
    "other": ("other_growth", None),
}
OPERATING_COSTS = ("personnel", "marketing", "network", "professional", "general_admin")


class IndependentRecalculation(unittest.TestCase):
    def setUp(self):
        self.result = evaluate()

    def test_visa_statements_discounting_and_equity_bridge(self):
        visa = self.result["visa"]
        history = visa["history"]
        observed = history["facts"]["bs_2026_06_30"]
        trailing = history["ttm_2026_06_30"]
        assumptions = json.loads((ROOT / "inputs/model_inputs.json").read_text())
        opening = visa["opening"]
        self.assertEqual(trailing["revenue"], 40000 + 33764 - 29276)
        segment_sales = {key: opening[key + "_runrate"] for key in SEGMENTS}
        assets = ("receivables", "settlement_receivable", "incentive_assets", "prepaid")
        liabilities = ("payables", "settlement_payable", "compensation", "incentive_liability", "accrued_liabilities")
        prior_nwc = sum(opening[key] for key in assets) - sum(opening[key] for key in liabilities)
        prior_revenue = opening["revenue_runrate"]
        ppe = opening["ppe"]

        diluted = assumptions["shares"] + assumptions["shares"] * assumptions["incremental_dilution"]
        debt = assumptions["debt_principal"]
        equity_market = diluted * assumptions["reference_price"]
        equity_cost = assumptions["risk_free"] + assumptions["beta"] * assumptions["erp"]
        debt_cost = (assumptions["risk_free"] + assumptions["credit_spread"]) * (1 - assumptions["tax_rate"])
        rate = (equity_market * equity_cost + debt * debt_cost) / (equity_market + debt) + assumptions["wacc_shift"]
        self.assertAlmostEqual(rate, visa["wacc"]["wacc"], places=12)

        present_values = []
        for index, production in enumerate(pro_forma(visa)):
            for segment, (activity, yield_field) in SEGMENTS.items():
                driver = 1 + assumptions[activity][index] + assumptions["growth_shift"]
                unit_yield = 1 + assumptions[yield_field][index] if yield_field else 1
                segment_sales[segment] *= driver * unit_yield
            gross = sum(segment_sales.values())
            incentive = gross * (assumptions["incentive_ratio"][index] + assumptions["incentive_shift"])
            revenue = gross - incentive
            depreciation = ppe * assumptions["ppe_depreciation_rate"]
            da = depreciation + assumptions["amortization"]
            cash_cost_rate = sum(trailing[key] for key in OPERATING_COSTS) / trailing["revenue"]
            EBIT = revenue * (1 - cash_cost_rate - assumptions["cash_expense_shift"] - assumptions["litigation_ratio"]) - da
            tax = max(0, EBIT) * assumptions["tax_rate"]
            nopat = EBIT - tax
            capex = revenue * assumptions["capex_ratio"]
            ppe += capex - depreciation

            sales_factor = revenue / trailing["revenue"] * assumptions["wc_scale"]
            gross_factor = gross / sum(trailing[key] for key in SEGMENTS) * assumptions["wc_scale"]
            incentive_factor = incentive / trailing["incentives"] * assumptions["wc_scale"]
            nwc = (
                sales_factor * (observed["receivables"] + observed["prepaid"] - 1211
                                - observed["payables"] - observed["compensation"] - observed["accrued_liabilities"])
                + 1211 + gross_factor * (observed["settlement_receivable"] - observed["settlement_payable"])
                + incentive_factor * (observed["incentive_assets"] - observed["incentive_liability"])
            )
            change_nwc = nwc - prior_nwc
            cash_flow = nopat + da - capex - change_nwc
            factor = (1 + rate) ** (-index - 1)
            pv = cash_flow * factor
            present_values.append(pv)
            manual = {
                "Revenue": revenue, "Growth": revenue / prior_revenue - 1,
                "Operating income": EBIT, "Margin": EBIT / revenue, "Taxes": tax,
                "NOPAT": nopat, "D&A": da, "Capex": capex,
                "Change in NWC": change_nwc, "FCFF": cash_flow, "Discount factor": factor, "PV": pv,
            }
            for field, value in manual.items():
                with self.subTest(year=index + 1, field=field):
                    self.assertAlmostEqual(value, production[field], places=7)
            prior_revenue, prior_nwc = revenue, nwc

        growth = assumptions["terminal_growth"]
        steady_nopat = nopat + nopat * growth
        investment = steady_nopat * (growth / assumptions["terminal_roic"])
        terminal_cash = steady_nopat - investment
        terminal_value = terminal_cash / (rate - growth)
        terminal_pv = terminal_value * (1 + rate) ** -len(present_values)
        ev = sum(present_values) + terminal_pv
        extra_cash = max(0, opening["cash"] - assumptions["cash_floor"])
        equity = ev - debt + extra_cash + assumptions["liquid_securities"] - assumptions["legacy_legal_claim"]
        manual = {
            "terminal_nopat": steady_nopat, "terminal_reinvestment": investment, "terminal_fcff": terminal_cash,
            "explicit_pv": sum(present_values), "terminal_value": terminal_value, "terminal_pv": terminal_pv,
            "terminal_share": terminal_pv / ev, "enterprise_value": ev, "excess_cash": extra_cash,
            "equity_value": equity, "per_share": equity / diluted, "economic_shares": diluted,
        }
        for field, value in manual.items():
            with self.subTest(field=field):
                self.assertAlmostEqual(value, visa["valuation"][field], places=7)

    def test_monthly_portfolio_statistics_and_first_year_balance(self):
        with (ROOT / "data/prices.csv").open(newline="") as file:
            prices = [[float(value) for value in row[1:]] for row in list(csv.reader(file))[1:]]
        candidate = self.result["candidate"]
        weights = candidate["weights"]
        portfolio_returns = [
            sum(weight * (later / earlier - 1)
                for weight, earlier, later in zip(weights, first, second))
            for first, second in zip(prices, prices[1:])
        ]
        monthly = mean(portfolio_returns)
        expected = 12 * monthly
        annual_variance = 12 * sum((value - monthly) ** 2 for value in portfolio_returns) / (len(portfolio_returns) - 1)
        risk = sqrt(annual_variance)
        self.assertAlmostEqual(expected, candidate["expected_return"], places=12)
        self.assertAlmostEqual(risk, candidate["volatility"], places=12)
        principal, withdrawal = 100000., 4000.
        balance = principal * (1 + expected) - withdrawal
        production = project_balance(principal, candidate["expected_return"], candidate["volatility"], withdrawal)[0]
        self.assertAlmostEqual(balance, production["Ending balance"], places=2)
        self.assertAlmostEqual(balance * exp(-risk), production["Low"], places=2)
        self.assertAlmostEqual(balance * exp(risk), production["High"], places=2)
