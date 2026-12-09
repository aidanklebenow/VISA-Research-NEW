"""Scenario sizing and synchronized portfolio statistics."""
from pathlib import Path

from portfolio import covariance_matrix, estimate_from_csv, evaluate_mix, expected_return, grid_allocations, portfolio_volatility
from src.visa_model import cost_of_capital, run

ROOT = Path(__file__).resolve().parent


def valuation_cap(price, base, low, high, ceiling, minimum_discount, eligible):
    """Scale the in-range allowance by the discount to base value."""
    if not eligible or price >= high or price >= base * (1 - minimum_discount):
        return 0.0
    if price < low:
        return ceiling
    return ceiling * min(1.0, max(0.0, 1 - price / base))


def sensitivity(inputs, history, *, details=None):
    wacc = cost_of_capital(inputs)["wacc"]
    growth = inputs["terminal_growth"]
    rows = []
    for offset in (-.02, -.01, 0, .01, .02):
        rate = wacc + offset
        row = {"WACC": f"{rate:.1%}"}
        for delta in (-.01, -.005, 0, .005, .01):
            terminal = growth + delta
            value = "Invalid"
            if 0 <= terminal < rate < 1:
                try:
                    result = run(inputs | {"wacc_shift": inputs["wacc_shift"] + offset,
                                           "terminal_growth": terminal}, history)
                    value = f"${result['valuation']['per_share']:,.2f}"
                except ValueError:
                    pass
            label = f"{terminal:.2%}"
            row[label] = value
            if details is not None:
                details[row["WACC"], label] = {
                    "wacc": rate, "growth": terminal,
                    "valuation": result["valuation"] if value != "Invalid" else None,
                }
        rows.append(row)
    return rows


def aligned_estimates(source=ROOT / "data" / "prices-with-visa.csv", *, history_months=None):
    result = estimate_from_csv(source, history_months=history_months)
    if [v[0] for v in result["vehicles"]] != ["SGOV", "IEF", "LQD", "VTI", "VXUS", "V"]:
        raise ValueError("Combined history must use the five ETF columns followed by V.")
    if result["months"] < 36:
        raise ValueError("Combined risk requires at least 36 aligned monthly returns.")
    return result


def allocation(base_weights, direct_weight, estimates):
    """Fund Visa proportionally out of each ETF and keep weights fully invested."""
    weights = [w * (1 - direct_weight) for w in base_weights] + [direct_weight]
    result = evaluate_mix(weights, estimates["vehicles"], estimates["correlations"], {"SGOV"})
    return result | {"weights": weights}


def visa_issuer_weight(weights, holdings):
    """Sum direct Visa and the Visa securities embedded in each fund."""
    if len(weights) != len(holdings) + 1 or any(
        h is None and w > 0 for w, h in zip(weights, holdings)
    ):
        return None
    return weights[-1] + sum(w * (h or 0) for w, h in zip(weights, holdings))


def frontier(estimates, direct_ceiling, reserve=.10, volatility_limit=.10, fund_limits=None, *, include_weights=False):
    """Find non-dominated grid points within the modeled reserve and risk ceilings."""
    vehicles = estimates["vehicles"]
    covariance = covariance_matrix(vehicles, estimates["correlations"])
    points = [[], []]
    limits = [fund_limits.get(ticker, 1.) if fund_limits else 1. for ticker, *_ in vehicles[:-1]]
    for weights in grid_allocations(6, limits + [direct_ceiling]):
        if weights[0] < reserve:
            continue
        risk = portfolio_volatility(weights, covariance)
        if risk <= volatility_limit:
            pair = (risk, expected_return(weights, vehicles), tuple(weights) if include_weights else None)
            points[1].append(pair)
            if weights[-1] == 0:
                points[0].append(pair)
    rows = []
    for label, series in zip(("ETF Only", "Visa Permitted"), points):
        best = float("-inf")
        for risk, reward, weights in sorted(series, key=lambda pair: (pair[0], -pair[1])):
            if reward > best:
                best = reward
                rows.append({"Volatility (%)": 100 * risk, "Return (%)": 100 * reward,
                             "Universe": label})
                if include_weights:
                    rows[-1]["Weights"] = weights
    return rows
