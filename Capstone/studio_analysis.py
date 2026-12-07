"""Presentation-ready rows from the finance engines and the balance illustration."""


def pro_forma(visa):
    prior_revenue = visa["opening"]["revenue_runrate"]
    wacc = visa["wacc"]["wacc"]
    rows = []
    for year, statement in enumerate(visa["statements"], start=1):
        revenue = statement["revenue"]
        factor = 1 / (1 + wacc) ** year
        rows.append({
            "Period": statement["period"].removeprefix("12M ending "),
            "Revenue": revenue, "Growth": revenue / prior_revenue - 1,
            "Operating income": statement["ebit"], "Margin": statement["ebit"] / revenue,
            "Taxes": statement["unlevered_tax"], "NOPAT": statement["ebit"] - statement["unlevered_tax"],
            "D&A": statement["da"], "Capex": statement["capex"], "Change in NWC": statement["change_nwc"],
            "FCFF": statement["fcff"], "Discount factor": factor,
            "PV": statement["fcff"] / (1 + wacc) ** year,
        })
        prior_revenue = revenue
    return rows


def project_balance(initial, annual_return, volatility, annual_withdrawal):
    """Apply constant annual returns, then withdraw at each year end."""
    base = low = high = initial
    rows = []
    for year in range(1, 6):
        growth = base * annual_return
        withdrawal = min(annual_withdrawal, max(0., base + growth))
        ending = max(0., base + growth - withdrawal)
        low = max(0., low * (1 + annual_return - volatility) - annual_withdrawal)
        high = max(0., high * (1 + annual_return + volatility) - annual_withdrawal)
        rows.append({"Year": year, "Starting balance": base, "Return dollars": growth,
                     "Withdrawals": withdrawal, "Ending balance": ending, "Low": low, "High": high})
        base = ending
    return rows
