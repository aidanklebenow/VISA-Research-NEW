"""Display rows and annotations derived from existing studio outputs."""
from datetime import date
from statistics import mean

from studio_ui import money, pct, share


def operating_table(rows):
    columns = [f"Year {index} (FY ending {date.fromisoformat(row['Period']):%b %Y})"
               for index, row in enumerate(rows, 1)]
    metrics = ("Revenue", "Growth", "Operating income", "Margin", "Taxes", "NOPAT",
               "D&A", "Capex", "Change in NWC", "FCFF", "Discount factor", "PV")
    display = [{"Metric": name, **{
        column: pct(row[name]) if name in ("Growth", "Margin") else
        f"{row[name]:.4f}" if name == "Discount factor" else money(row[name])
        for column, row in zip(columns, rows)
    }} for name in metrics]
    flags = {}
    if rows[0]["Growth"] == max(row["Growth"] for row in rows):
        flags["Growth", columns[0]] = "Year 1 has the highest growth rate in the five-year forecast."
    for column, row in zip(columns, rows):
        if row["Margin"] >= .60:
            flags["Margin", column] = f"The modeled margin is {pct(row['Margin'])}. Visa's network model has a high operating margin, so even small margin changes can move FCFF substantially."
        if row["Change in NWC"] < 0:
            flags["Change in NWC", column] = "Working capital releases cash in this year, adding to FCFF."
        if row["Capex"] > row["D&A"]:
            flags["Capex", column] = "Capex exceeds D&A in this year, consistent with a growing asset base."
    return display, flags


def bridge_table(estimates):
    rows = (
        ("Enterprise value", money(estimates["enterprise_value"])),
        ("Net non-operating adjustments", money(estimates["equity_value"] - estimates["enterprise_value"])),
        ("Equity value", money(estimates["equity_value"])),
        ("Diluted economic shares", f"{estimates['economic_shares']:,.0f}m shares"),
        ("Value per share", share(estimates["per_share"])),
    )
    return [{"Bridge item": name, "Value": value} for name, value in rows]


def valuation_signals(result, rows, implied):
    terminal = result["visa"]["valuation"]["terminal_share"]
    premium = result["price"] / result["value"] - 1
    average = mean(row["Growth"] for row in rows)
    signals = [
        {"Measure": "Terminal PV share", "Value": pct(terminal)},
        {"Measure": "Price premium to base", "Value": f"{premium:+.1%}"},
        {"Measure": "Average modeled growth", "Value": pct(average)},
    ]
    flags = {}
    if terminal > .5:
        flags["Terminal PV share", "Value"] = "Most of the value comes from after Year 5, so the result is very sensitive to WACC and g."
    if premium >= .20:
        relation = ("The comparison price is above all modeled cases, including the high case."
                    if result["price"] > result["high"] else
                    "The comparison price is far above base value and remains at or below the high case.")
        flags["Price premium to base", "Value"] = relation
    if implied["status"] == "solved":
        growth = implied["implied_net_revenue_cagr"]
        signals.append({"Measure": "Reverse DCF growth", "Value": f"{growth:.2%}"})
        if average > 0 and growth / average >= 1.5:
            flags["Reverse DCF growth", "Value"] = (
                f"The comparison price needs about {growth / average:.1f}× the average growth this model assumes."
            )
    return signals, flags


def grid_flags(rows, price):
    flags = {}
    columns = list(rows[0])[1:]
    center_row = len(rows) // 2
    center_column = columns[len(columns) // 2]
    for index, row in enumerate(rows):
        for column in columns:
            value = row[column]
            reasons = []
            if index == center_row and column == center_column:
                reasons.append("Base cell: current WACC and terminal growth.")
            if float(column.rstrip("%")) >= 3.5:
                reasons.append("Terminal growth of at least 3.5% is aggressive versus a long-run nominal GDP growth assumption.")
            if value == "Invalid":
                reasons.append("Invalid DCF. Terminal growth must be below WACC, and all other valuation checks must pass.")
            elif float(value.replace("$", "").replace(",", "")) > price:
                reasons.append("This modeled value exceeds the comparison price. The price is supported in this combination.")
            if reasons:
                flags[row["WACC"], column] = " ".join(reasons)
    return flags


def portfolio_flags(candidate, inputs):
    estimates = {
        "SGOV reserve": (candidate["reserve_weight"], inputs["reserve"] / 100),
        "Annual return": (candidate["expected_return"], inputs["target"] / 100),
        "Annual volatility": (candidate["volatility"], inputs["volatility_limit"] / 100),
    }
    rows = [{"Check": name, "Estimate": pct(value), "Threshold": pct(limit)}
            for name, (value, limit) in estimates.items()]
    flags = {}
    reserve, floor = estimates["SGOV reserve"]
    if reserve - floor >= .20:
        flags["SGOV reserve", "Estimate"] = f"The modeled reserve is {(reserve - floor) * 100:.1f} percentage points above the minimum."
    annual, target = estimates["Annual return"]
    if abs(annual - target) < .001:
        flags["Annual return", "Estimate"] = "The modeled annual return is within 0.1 percentage points of the target, leaving little room for estimation error."
    return rows, flags


def projection_flags(rows, starting, withdrawal):
    flags = {}
    for row in rows:
        if row["Year"] in (1, 5) and row["Low"] < starting:
            flags[row["Year"], "Low"] = "This illustrative lower bound is below the original starting balance."
        if row["Withdrawals"] < withdrawal:
            flags[row["Year"], "Withdrawals"] = "The illustrated balance cannot fund the full scheduled withdrawal in this year."
    return flags
