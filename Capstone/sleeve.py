"""Scenario sizing and synchronized portfolio statistics."""
from pathlib import Path

from portfolio import estimate_from_csv, evaluate_mix
from src.visa_model import cost_of_capital, run

ROOT = Path(__file__).resolve().parent


def valuation_cap(price, base, low, high, ceiling, minimum_discount, eligible):
    """Scale the in-range allowance by the discount to base value."""
    if not eligible or price >= high or price >= base * (1 - minimum_discount):
        return 0.0
    if price < low:
        return ceiling
    return ceiling * min(1.0, max(0.0, 1 - price / base))


def sensitivity(inputs, history):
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
                    value = f"${result['valuation']['per_share']:,.0f}"
                except ValueError:
                    pass
            row[f"{terminal:.2%}"] = value
        rows.append(row)
    return rows


def aligned_estimates(source=ROOT / "data" / "prices-with-visa.csv"):
    result = estimate_from_csv(source)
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
