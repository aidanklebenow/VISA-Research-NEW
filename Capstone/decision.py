"""Pass the valuation result into the investment review without modifying either engine."""
import json
from math import isfinite

from model import Settings, run as run_portfolio
from portfolio import evaluate_mix
from src.visa_model import load, run as run_visa


def review_cap(value, price, max_weight, portfolio_passes):
    # REQ[CAP-02]: Visa value changes the maximum direct weight eligible for review.
    if not all(isfinite(n) for n in (value, price, max_weight)):
        raise ValueError("Value, comparison price and maximum weight must be finite.")
    if price <= 0 or not 0 <= max_weight <= 1:
        raise ValueError("Enter a positive price and a maximum weight from 0% to 100%.")
    if price >= value or not portfolio_passes:
        return 0.0
    return max_weight


def evaluate(price=None, max_weight=0, target=Settings.target, overrides=None):
    # REQ[CAP-03]: Missing inputs stop the integrated calculation.
    try:
        assumptions, history = load()
        if overrides:
            assumptions.update(overrides)
        visa = run_visa(assumptions, history)
        portfolio = run_portfolio(Settings(target=target))
    except (OSError, KeyError, json.JSONDecodeError) as error:
        raise ValueError("Required source data is missing or unreadable.") from error

    reference = assumptions["reference_price"]
    comparison = reference if price is None else price
    value = visa["valuation"]["per_share"]
    candidate = next((row for row in portfolio["portfolios"]
                      if row["name"] == "Constrained portfolio"), None)
    portfolio_passes = bool(candidate and all(candidate["rules"].values()))
    cap = review_cap(value, comparison, max_weight, portfolio_passes)
    benchmark = {"VTI": .60, "IEF": .40}
    estimates = portfolio["estimates"]
    benchmark_result = evaluate_mix(
        [benchmark.get(ticker, 0) for ticker in portfolio["tickers"]],
        estimates["vehicles"], estimates["correlations"], {"SGOV"},
    )
    return dict(value=value, wacc=visa["wacc"]["wacc"], reference=reference,
                price=comparison, gap=1 - comparison / value if value > 0 else None,
                cap=cap, candidate=candidate, portfolio_passes=portfolio_passes,
                tickers=portfolio["tickers"], benchmark=benchmark_result)
