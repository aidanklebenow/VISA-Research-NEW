"""Named adjustments to the original sidebar case."""
from dataclasses import dataclass

from decision import evaluate
from studio_analysis import project_balance
from studio_ui import money, pct, share


ORIGINAL = {
    "portfolio_size": 100000.0, "withdrawal": 4000.0, "target": 7.5, "volatility_limit": 10.0,
    "reserve": 10.0, "price": 402.61, "maximum": 0.0, "discount": 0.0,
    "history_months": 60, "appearance": "Dark",
}



@dataclass(frozen=True)
class Preset:
    changes: dict[str, float]
    for_client: str
    watch: str


PRESETS = {
    "Original committee case": Preset({}, "The published committee reference case.",
                                      "Use this as the comparison for any changes."),
    "Cautious retiree": Preset({"reserve": 65., "volatility_limit": 7., "withdrawal": 5000.},
                              "A retiree who wants a larger Treasury bill reserve and takes more cash out.",
                              "Check whether the reserve makes the return hurdle harder to reach."),
    "Balanced long-term investor": Preset({"reserve": 20., "target": 8.5},
                                         "An investor seeking more growth with a dedicated reserve.",
                                         "Compare long-term balances and how much of the account is in stocks."),
    "Growth investor": Preset({"reserve": 5., "volatility_limit": 15., "target": 12.},
                             "An investor who can tolerate larger swings for a higher return target.",
                             "Watch the equity allocation and the width of the balance range."),
    "Larger account": Preset({"portfolio_size": 1_000_000.}, "A household investing a larger cash balance.",
                            "Compare dollar amounts and the relative size of the same withdrawal."),
    "Visa on sale": Preset({"price": 165., "maximum": 5.},
                          "A committee member testing the conditional research ceiling.",
                          "Watch the Visa ceiling and try a trial allocation on the stock tab."),
    "Visa at fair value": Preset({"price": 267.}, "A committee member testing the published review trigger.",
                                "Compare the price with the base value and distinguish review from position size."),
    "Pessimistic Visa": Preset({"growth_shift": -2., "wacc_shift": 1.},
                              "A reviewer who expects slower sales growth and a higher discount rate.",
                              "Watch the base price and terminal value."),
    "Optimistic Visa": Preset({"growth_shift": 2.}, "A reviewer expecting stronger Visa sales growth.",
                             "Watch the gap between the comparison price and the higher base value."),
    "Rates up 1%": Preset({"wacc_shift": 1.}, "A reviewer testing a higher discount rate.",
                         "Watch Visa's present value. The locked record tests a separate change to the risk-free-rate input."),
    "Market stress": Preset({"volatility_limit": 5.}, "A committee member testing the existing Project 2 volatility stress.",
                           "Check whether the selected mix breaches the lower volatility ceiling."),
}

RATE_INPUTS = frozenset(("growth_shift", "wacc_shift"))


def preset_case(name):
    changes = PRESETS[name].changes
    controls = ORIGINAL | changes
    overrides = {key: changes[key] / 100 for key in RATE_INPUTS & changes.keys()}
    result = evaluate(
        price=controls["price"], max_weight=controls["maximum"] / 100,
        target=controls["target"] / 100, overrides=overrides,
        minimum_discount=controls["discount"] / 100, reserve=controls["reserve"] / 100,
        volatility_limit=controls["volatility_limit"] / 100, history_months=controls["history_months"],
    )
    return summarize(result, controls["portfolio_size"], controls["withdrawal"])


def summarize(result, size, withdrawal):
    candidate = result["candidate"]
    summary = {
        "Visa value": result["value"], "Visa ceiling": result["cap"],
        "ETF screen passes": result["portfolio_passes"], "Allocation": {},
        "Annual return": None, "Annual volatility": None, "Year 5 low": None, "Year 5 high": None,
    }
    if candidate:
        annual, risk = candidate["expected_return"], candidate["volatility"]
        year = project_balance(size, annual, risk, withdrawal)[-1]
        summary.update({
            "Allocation": dict(zip(result["tickers"], candidate["weights"])),
            "Annual return": annual, "Annual volatility": risk,
            "Year 5 low": year["Low"], "Year 5 high": year["High"],
        })
    return summary


LABELS = {
    "portfolio_size": "Portfolio size", "withdrawal": "Annual withdrawal",
    "price": "Comparison price", "maximum": "Maximum direct Visa trial", "reserve": "Treasury bill minimum",
    "target": "Annual return target", "volatility_limit": "Annual volatility limit",
    "growth_shift": "Revenue growth shift", "wacc_shift": "WACC shift",
}


def original_settings():
    return ORIGINAL | dict.fromkeys(RATE_INPUTS, 0.)


def describe_change(key, old, new):
    formatter = (money if key in ("portfolio_size", "withdrawal") else share if key == "price"
                 else lambda value: f"{value:.2f}%")
    return f"{LABELS[key]} {formatter(old)} → {formatter(new)}"


def comparison_rows(cases):
    rows = []
    for metric in next(iter(cases.values())):
        row = {"Measure": metric}
        for name, case in cases.items():
            value = case[metric]
            if value is None:
                shown = "—"
            elif metric == "Allocation":
                shown = " · ".join(f"{ticker} {pct(weight)}" for ticker, weight in value.items() if weight) or "No mix"
            elif metric == "ETF screen passes":
                shown = "Pass" if value else "Stop"
            elif metric == "Visa value":
                shown = share(value)
            elif metric.startswith("Year 5"):
                shown = money(value)
            else:
                shown = f"{value:.2%}"
            row[name] = shown
        rows.append(row)
    return rows


def scenario_table(cases):
    from studio_ui import table

    methods = {
        "Visa value": "Modeled equity value ÷ diluted share count",
        "Visa ceiling": "Eligible Visa trial weight after price, mandate and fund checks",
        "Annual return": "Sum of fund weights × annualized fund returns",
        "Annual volatility": "Square root of weighted portfolio covariance",
        "Year 5 low": "Year-five ending balance × exp(−annual volatility × √5)",
        "Year 5 high": "Year-five ending balance × exp(annual volatility × √5)",
        "Allocation": "Selected eligible weights, each equal to holding dollars ÷ account balance",
    }
    rows = comparison_rows(cases)
    formulas = {(row["Measure"], name): f"{methods[row['Measure']]} = {row[name]}."
                for row in rows for name in cases if row["Measure"] in methods and row[name] != "—"}
    table(rows, {"Measure": "Modeled output.", **{name: "Output for the named case." for name in cases}},
          key="scenario-comparison", formulas=formulas)
