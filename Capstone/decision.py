"""Pass the valuation result into the investment review without modifying either engine."""
import json
from math import isfinite

from model import Settings, run as run_portfolio
from portfolio import evaluate_mix
from sleeve import valuation_cap
from src.visa_model import load, run as run_visa, scenario_inputs


def evaluate(price=None, max_weight=0, target=Settings.target, overrides=None, minimum_discount=0,
             *, reserve=Settings.reserve, volatility_limit=Settings.volatility_limit,
             history_months=None, fund_limits=None):
    # REQ[CAP-03]: Missing inputs stop the integrated calculation.
    if price is not None and (not isfinite(price) or price <= 0):
        raise ValueError("Enter a positive, finite comparison price.")
    if not 0 <= max_weight <= 1 or not 0 <= minimum_discount <= .5:
        raise ValueError("Enter a maximum weight from 0% to 100% and a discount from 0% to 50%.")
    try:
        assumptions, history = load()
        if overrides:
            assumptions.update(overrides)
        visa = run_visa(assumptions, history)
        low, high = (
            run_visa(scenario_inputs(assumptions, name), history)["valuation"]["per_share"]
            for name in ("low", "high")
        )
        portfolio = run_portfolio(Settings(target=target, reserve=reserve, volatility_limit=volatility_limit),
                                  history_months=history_months, fund_limits=fund_limits)
    except (OSError, KeyError, json.JSONDecodeError) as error:
        raise ValueError("Required source data is missing or unreadable.") from error

    reference = assumptions["reference_price"]
    comparison = reference if price is None else price
    value = visa["valuation"]["per_share"]
    candidate = next((row for row in portfolio["portfolios"]
                      if row["name"] == "Constrained portfolio"), None)
    portfolio_passes = bool(candidate and all(candidate["rules"].values()))
    # REQ[CAP-02]: Visa value changes the maximum direct weight eligible for review.
    cap = valuation_cap(comparison, value, low, high, min(max_weight, .07),
                        minimum_discount, portfolio_passes)
    benchmark = {"VTI": .60, "IEF": .40}
    estimates = portfolio["estimates"]
    benchmark_result = evaluate_mix(
        [benchmark.get(ticker, 0) for ticker in portfolio["tickers"]],
        estimates["vehicles"], estimates["correlations"], {"SGOV"},
    )
    return dict(value=value, low=low, high=high, wacc=visa["wacc"]["wacc"], reference=reference,
                price=comparison, gap=1 - comparison / value if value > 0 else None,
                cap=cap, candidate=candidate, portfolio_passes=portfolio_passes,
                tickers=portfolio["tickers"], benchmark=benchmark_result, visa=visa,
                estimates=estimates, settings=portfolio["settings"])
