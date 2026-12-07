"""Finance views for the studio. Every view uses the same selected case."""
import json
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

from model import Settings, sensitivity_grid, stress_suite
from sleeve import allocation, frontier, sensitivity
from src.analysis import reverse_dcf
from src.visa_model import run, scenario_inputs
from studio_analysis import pro_forma, project_balance
from studio_ui import FUNDS, PALETTES, chart, kpi, line, money, pct, share, status, table

ROOT = Path(__file__).resolve().parent

cached_frontier = st.cache_data(show_spinner=False)(frontier)
cached_stresses = st.cache_data(show_spinner=False)(stress_suite)
cached_grid = st.cache_data(show_spinner=False)(sensitivity_grid)

RETURN_HELP = "Annualized arithmetic mean of the selected monthly returns, weighted by each holding. Changes with the history or mix."
RISK_HELP = "Annualized standard deviation from the selected return history and covariance. Higher values indicate larger historical swings."
CEILING_HELP = "Maximum direct Visa weight eligible for research. The valuation discount and ETF screen can reduce or close it."
RESERVE_HELP = "Share of the portfolio in SGOV, the short-term U.S. Treasury bill reserve."
WEIGHT_HELP = "Percentage of portfolio capital assigned to this holding."
DOLLAR_HELP = "Starting portfolio size multiplied by the holding weight."


def overview(result, decisions):
    st.header("Overview")
    st.caption("Single-Stock Sleeve: Visa (V)")
    st.subheader("Bottom Line")
    st.write(decisions[0][1].split(". ", 1)[0] + ".")
    candidate = result["candidate"]
    first, second, third, fourth = st.columns(4)
    kpi("Visa value", share(result["value"]),
        f"Modeled value per Visa share against {share(result['price'])} comparison price. Their gap drives trial eligibility.", first)
    first.caption(f"{share(result['price'])} comparison price")
    kpi("Visa ceiling", pct(result["cap"]), CEILING_HELP, second)
    kpi("Est. return", pct(candidate["expected_return"]) if candidate else "—", RETURN_HELP, third)
    kpi("Est. volatility", pct(candidate["volatility"]) if candidate else "—", RISK_HELP, fourth)
    st.subheader("How to use this app")
    st.html("""<div class="studio-flow">
        <div><strong>1. Adjust inputs on the left →</strong></div>
        <div><strong>2. Read the result in each tab →</strong></div>
        <div><strong>3. See the committee decision</strong></div>
    </div>""")
    st.caption("End result: a recommended ETF allocation and whether Visa can be added, and how much.")
    st.subheader("From valuation to decision")
    st.html("""<div class="studio-flow">
        <div><strong>Valuation →</strong><span>Estimate value per share</span></div>
        <div><strong>Ceiling →</strong><span>Limit the trial stock weight</span></div>
        <div><strong>Portfolio →</strong><span>Fund the stock from ETFs</span></div>
        <div><strong>Rule checks →</strong><span>Test return, risk and reserve</span></div>
        <div><strong>Committee decision</strong><span>Set the action and permitted use</span></div>
    </div>""")
    st.caption("Committee wording reflects the original reference case. Scenario results change with your inputs.")


def valuation(result, theme):
    st.header("Valuation")
    st.caption("Single-Stock Sleeve: Visa (V) · October 19, 2026 valuation · October 16, 2026 reference close")
    visa = result["visa"]
    inputs, history = visa["inputs"], visa["history"]
    estimates = visa["valuation"]
    downside = run(scenario_inputs(inputs, "downside"), history)["valuation"]["per_share"]
    implied = reverse_dcf(inputs, history, price=result["price"])
    columns = st.columns(4)
    kpi("Base value", share(result["value"]), "Present value of the modeled business cash flows and balance-sheet adjustments per diluted economic share.", columns[0])
    kpi("Low case", share(result["low"]),
        f"Lower operating-case value per share. The high case is {share(result['high'])}.", columns[1])
    columns[1].caption(f"{share(result['high'])} high case")
    kpi("Downside case", share(downside), "Per-share value under the separate downside operating and discount-rate stress.", columns[2])
    kpi("WACC", f"{result['wacc']:.2%}", "Weighted average cost of capital. The rate discounts future operating cash flows.", columns[3])
    st.subheader("DCF cases against comparison price")
    p = PALETTES[theme]
    series = [("Downside", downside), ("Low", result["low"]), ("Base", result["value"]), ("High", result["high"])]
    fig = go.Figure()
    for label, value in series:
        fig.add_trace(go.Scatter(x=[0, value], y=[label, label], mode="lines+markers",
                                line=dict(color=p["gold"] if label == "Base" else p["muted"], width=3),
                                showlegend=False, name=label, hovertemplate="$%{x:,.2f}<extra>%{fullData.name}</extra>"))
    fig.add_vline(x=result["price"], line_dash="dot", line_color=p["gold"])
    chart(fig, theme, "visa-cases", x_title="USD per share · dotted line = comparison price", x_nonnegative=True)

    st.subheader("Five-year operating pro forma")
    st.caption("USD millions unless marked as a percentage or factor. Forecast periods are the five annual steps in the DCF.")
    help_text = {
        "Period": "End date of each twelve-month modeled period.", "Revenue": "Net revenue after client incentives.",
        "Growth": "Net revenue change versus the preceding annual run rate.", "Operating income": "Earnings before interest and taxes.",
        "Margin": "Operating income divided by net revenue.", "Taxes": "Unlevered cash tax on operating income used by the DCF.",
        "NOPAT": "Net operating profit after the modeled unlevered tax.", "D&A": "Depreciation and amortization added back to cash flow.",
        "Capex": "Capital spending deducted from cash flow.", "Change in NWC": "Change in net working capital deducted from cash flow.",
        "FCFF": "Free cash flow available to all capital providers.", "Discount factor": "Multiplier converting period cash flow to present value.",
        "PV": "Present value of that period’s free cash flow.",
    }
    rows = pro_forma(visa)
    # Periods run across the table so all twelve metrics can be read without a wide spreadsheet.
    rotated = [{"Metric": name, **{
        row["Period"]: pct(row[name]) if name in ("Growth", "Margin") else
        f"{row[name]:.4f}" if name == "Discount factor" else money(row[name])
        for row in rows}}
        for name in help_text if name != "Period"]
    table(rotated, {"Metric": "Operating or DCF line and its definition.",
                    **{row["Period"]: help_text["Period"] for row in rows}}, key="visa-pro-forma")
    with st.expander("Operating and cash-flow definitions"):
        for label, description in help_text.items():
            st.write(f"**{label}** · {description}")
    st.caption(f"Present value of years 1–5: {money(estimates['explicit_pv'])}m · Present value of terminal cash flows: {money(estimates['terminal_pv'])}m")

    st.subheader("Enterprise-to-equity bridge")
    bridge = (
        ("Enterprise value", estimates["enterprise_value"], "Value of operations including the terminal period."),
        ("Less debt", -estimates["debt"], "Principal deducted from enterprise value."),
        ("Plus excess cash", estimates["excess_cash"], "Cash available above the modeled operating floor."),
        ("Plus eligible liquid securities", estimates["liquid_securities"], "Eligible investments outside operating value."),
        ("Less other claims", -estimates["other_claims"], "Other modeled claims deducted before equity."),
        ("Equity value", estimates["equity_value"], "Residual value available to shareholders."),
        ("Diluted economic shares", estimates["economic_shares"], "Share count in millions."),
        ("Value per share", estimates["per_share"], "Equity value divided by diluted economic shares."),
    )
    table([{"Bridge item": label, "Value": share(value) if label == "Value per share" else
            f"{value:,.0f}m shares" if label == "Diluted economic shares" else f"{money(value)}m",
            "Meaning": meaning} for label, value, meaning in bridge],
          {"Bridge item": "Step from operating value to the shareholder residual.",
           "Value": "USD millions except where shown per share or as a share count.",
           "Meaning": "How this line enters the DCF bridge."}, key="visa-bridge")

    st.subheader("WACC × terminal growth")
    st.caption("The middle row and column meet at the current case. Invalid means the combination cannot support a DCF.")
    grid = sensitivity(inputs, history)
    table(grid, {name: "Discount rates in grid rows." if name == "WACC"
                 else "Value per share at this terminal growth rate and the row’s WACC."
                 for name in grid[0]}, key="visa-sensitivity")
    st.subheader("Reverse DCF")
    if implied["status"] == "solved":
        kpi("Implied annual net revenue growth", f"{implied['implied_net_revenue_cagr']:.2%}",
            "Growth that makes modeled value match the comparison price under the model’s fixed bridge and operating assumptions.")
    else:
        st.caption("The comparison price is outside the model’s reverse DCF search range.")


def portfolio(result, inputs, aligned, theme):
    st.header("Portfolio")
    st.caption(f"Historical estimates · {inputs['history_months']} monthly returns · October 30, 2026 research snapshot")
    candidate = result["candidate"]
    if candidate:
        columns = st.columns(3)
        kpi("Estimated Annual Return", pct(candidate["expected_return"]), RETURN_HELP, columns[0])
        kpi("Estimated Annual Volatility", pct(candidate["volatility"]), RISK_HELP, columns[1])
        kpi("Treasury Bill Reserve", pct(candidate["reserve_weight"]), RESERVE_HELP, columns[2])
        left, right = st.columns([2, 3])
        with left:
            weights = [(symbol, weight) for symbol, weight in zip(result["tickers"], candidate["weights"]) if weight > 0]
            p = PALETTES[theme]
            fig = go.Figure(go.Pie(labels=[symbol for symbol, _ in weights], values=[weight for _, weight in weights],
                                   hole=.68, sort=False, textinfo="label", textposition="outside",
                                   marker=dict(colors=[p["gold"], p["muted"], p["line"], p["soft"], p["text"]],
                                               line=dict(color=p["surface"], width=2)),
                                   hovertemplate="%{label} · %{percent}<extra></extra>"))
            fig.update_layout(showlegend=False)
            chart(fig, theme, "allocation-donut", height=250)
        with right:
            table([{"Fund": ticker, "Weight": pct(weight), "Allocation": money(weight * inputs["size"]),
                    "What it holds": FUNDS[ticker]} for ticker, weight in zip(result["tickers"], candidate["weights"])],
                  {"Fund": "Ticker for the exchange-traded fund.", "Weight": WEIGHT_HELP,
                   "Allocation": DOLLAR_HELP, "What it holds": "Summary of the assets the fund owns."}, key="etf-allocation")
        status("ETF model checks", result["portfolio_passes"])
    else:
        st.warning("No ETF mix meets the return target with the selected fund caps and SGOV minimum.")
    st.subheader("60/40 comparison")
    benchmark = result["benchmark"]
    st.write(f"60% VTI / 40% IEF · **{pct(benchmark['expected_return'])}** estimated return · **{pct(benchmark['volatility'])}** estimated volatility")
    st.caption("The fixed benchmark uses the same history window as the ETF search. Scenario fund caps apply to the search.")
    st.subheader("Efficient frontier")
    if aligned:
        points = cached_frontier(aligned, result["cap"], inputs["reserve"]/100,
                                 inputs["volatility_limit"]/100, inputs["fund_limits"])
        if points:
            fig = go.Figure()
            for name in ("ETF Only", "Visa Permitted"):
                if name == "Visa Permitted" and result["cap"] < .05:
                    continue
                series = [row for row in points if row["Universe"] == name]
                fig.add_trace(line([p["Volatility (%)"] for p in series], [p["Return (%)"] for p in series],
                                   name, theme, secondary=name == "Visa Permitted", hovertemplate="%{x:.1f}% volatility · %{y:.1f}% return"))
            chart(fig, theme, "frontier", x_title="Annual volatility (%)", y_title="Annual return (%)")
            st.caption("Best return at each risk level on the five-point grid within the reserve, fund and volatility rules. The Visa grid matches the ETF-only grid below a 5% ceiling.")
        else:
            st.caption("No grid allocations clear the selected limits.")
    else:
        st.caption("Aligned price history is required for the frontier.")
    with st.expander("Project 2 stress tests and sensitivity grid"):
        st.caption("Project 2’s stress definitions applied to the active ETF case. Each row changes the named assumption and holds the other settings fixed.")
        settings = Settings(**result["settings"])
        options = {"history_months": inputs["history_months"], "fund_limits": inputs["fund_limits"]}
        table([{"Scenario": row["scenario"], "Return": pct(row["result"]["expected_return"]) if row["result"] else "—",
                "Volatility": pct(row["result"]["volatility"]) if row["result"] else "—",
                "Verdict": "Stop" if row["stop"] else "Pass"} for row in cached_stresses(settings, **options)],
              {"Scenario": "Published stress assumption.", "Return": RETURN_HELP, "Volatility": RISK_HELP,
               "Verdict": "Stop means the modeled candidate is absent or fails a numerical check."}, key="p2-stress")
        grid = [{"Return target": pct(row["target"]), **{
            f"{cell['limit']:.2%}": cell["verdict"] for cell in row["cells"]}}
                for row in cached_grid(settings, **options)]
        table(grid, {column: "Required annual return." if column == "Return target" else
                     "Portfolio verdict at this volatility ceiling." for column in grid[0]}, key="p2-grid")


def holdings_table(mix, names, size, key):
    table([{"Asset": name, "Weight": pct(weight), "Allocation": money(weight * size)}
           for name, weight in zip(names, mix["weights"])],
          {"Asset": "ETF or direct stock ticker.", "Weight": WEIGHT_HELP, "Allocation": DOLLAR_HELP}, key=key)


def sleeve_page(result, inputs, aligned, before, after, checks, theme):
    if not before:
        st.caption("A candidate ETF mix and aligned Visa history are needed to test a stock sleeve.")
    else:
        names = result["tickers"] + ["V"]
        columns = st.columns(2)
        for panel, heading, mix, key in zip(columns, ("ETF-only", "With Visa"), (before, after), ("before", "after")):
            with panel:
                st.subheader(heading)
                holdings_table(mix, names, inputs["size"], key)
                st.caption(f"{pct(mix['expected_return'])} return · {pct(mix['volatility'])} volatility · {pct(mix['reserve_weight'])} SGOV")
                for label, good in (checks if key == "after" else mix_checks(before, inputs)).items():
                    status(label, good)
        st.caption("Issuer look-through needs dated fund holdings. The numerical checks cover modeled return, volatility and reserve.")
        if result["cap"] > 0:
            st.subheader("Risk and return along the sleeve")
            weights = [result["cap"] * i / 20 for i in range(21)]
            path = [allocation(result["candidate"]["weights"], weight, aligned) for weight in weights]
            fig = go.Figure()
            for label, field, secondary in (("Return", "expected_return", False), ("Volatility", "volatility", True)):
                fig.add_trace(line([w * 100 for w in weights], [row[field] * 100 for row in path],
                                   label, theme, secondary=secondary, hovertemplate="%{x:.1f}% Visa · %{y:.1f}%"))
            chart(fig, theme, "sleeve-path", x_title="Visa weight (%)", y_title="Annual estimate (%)", x_nonnegative=True)
        st.subheader("Return correlations")
        rows = [{"Asset": name, **{ticker: f"{r:.2f}" for ticker, r in zip(names, values)}}
                for name, values in zip(names, aligned["correlations"])]
        table(rows, {"Asset": "Asset whose monthly returns are compared.", **{
            name: f"Correlation with {name}. +1 moves together, −1 moves in opposite directions." for name in names}},
              key="correlation")
    st.subheader("How valuation sets the ceiling")
    st.write("The ETF screen must pass. The ceiling is zero when price reaches the high case or fails the required discount to base value. Below the low case, the trial maximum applies, capped at 7%. Within the eligible range, the ceiling scales by the discount to base value. Visa is funded proportionally from the ETFs.")


def mix_checks(mix, inputs):
    return {
        "Annual return meets target": mix["expected_return"] >= inputs["target"] / 100,
        "Annual volatility within limit": mix["volatility"] <= inputs["volatility_limit"] / 100,
        "SGOV reserve meets minimum": mix["reserve_weight"] >= inputs["reserve"] / 100,
    }


def projections(result, inputs, before, after, theme):
    st.header("Projections")
    st.caption("Illustration from historical estimates, not a forecast.")
    st.write(f"{money(inputs['size'])} starting value · {money(inputs['withdrawal'])} scheduled year-end withdrawal")
    candidate = result["candidate"]
    if not candidate:
        st.caption("The five-year illustration needs a candidate ETF allocation.")
        return
    cases = [("ETF-only", before or candidate)]
    if result["cap"] > 0 and after:
        cases.append(("With Visa", after))
    fig = go.Figure()
    upper = inputs["size"]
    for name, mix in cases:
        secondary = name == "With Visa"
        rows = project_balance(inputs["size"], mix["expected_return"], mix["volatility"], inputs["withdrawal"])
        upper = max(upper, *(row["High"] for row in rows))
        x = [0] + [row["Year"] for row in rows]
        start = inputs["size"]
        fig.add_trace(go.Scatter(x=x, y=[start]+[r["Low"] for r in rows], mode="lines",
                                 line_width=0, showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=x, y=[start]+[r["High"] for r in rows], mode="lines",
                                 line_width=0, fill="tonexty",
                                 fillcolor="rgba(139,132,118,.16)" if secondary else "rgba(173,131,52,.17)",
                                 showlegend=False, hoverinfo="skip"))
        fig.add_trace(line(x, [start]+[r["Ending balance"] for r in rows], name, theme,
                           secondary=secondary, hovertemplate="Year %{x} · $%{y:,.0f}"))
        st.subheader(f"{name} · {pct(mix['expected_return'])} annual return")
        table([{"Year": row["Year"], **{column: money(value) for column, value in row.items() if column != "Year"}}
               for row in rows],
              {"Year": "Time since starting the portfolio.", "Starting balance": "Opening balance before that year’s return and withdrawal.",
               "Return dollars": "Starting balance times the constant annual historical return estimate.",
               "Withdrawals": "Cash paid at year end, limited to the remaining balance.",
               "Ending balance": "Balance after the illustrated return and withdrawal.",
               "Low": "Illustrated balance at the lower lognormal bound for this year.",
               "High": "Illustrated balance at the upper lognormal bound for this year."}, key=f"projection-{name}")
    fig.update_yaxes(range=[0, upper * 1.04], tickprefix="$", tickformat=",.0f")
    chart(fig, theme, "projection-chart", x_title="Year", y_title="Ending balance (USD)", y_nonnegative=True, height=300)
    st.caption("Likely range (about 2 in 3 outcomes) — not a forecast.")
    st.caption("The shaded range uses a lognormal illustration around the after-withdrawal balance. The approximate coverage comes from the assumed model.")


def committee(decisions):
    st.header("Committee Decision")
    st.write("Decisions 2 and 3 are the two required recommendations, so they are shown first.")
    st.caption("Aidan Klebenow’s decisions for the original reference case")
    for heading, decision in decisions:
        with st.expander(heading):
            st.markdown(decision)


def methods(result, inputs):
    st.header("Data & Methods")
    ledger = [
        ("Visa filings and model inputs", "June 30, 2026 financial facts · October 19 valuation anchor",
         "SEC filings and Project 1 source register"),
        ("Visa comparison close", "October 16, 2026", "Frozen original close: $402.61 per share"),
        ("ETF and aligned Visa history", "September 2021–September 2026 price observations",
         "USD adjusted close from Yahoo Finance, matched by calendar month"),
        ("Portfolio research snapshot", "October 30, 2026", "Project 2 search and historical estimates"),
        ("Inflation monitor", "October 29, 2026 vintage", "Bundled CPI source, available to the model from October 30"),
    ]
    table([{"Source": name, "As of": date, "Use": definition} for name, date, definition in ledger],
          {"Source": "Bundled input or observation.", "As of": "Date of the evidence or model snapshot.",
           "Use": "How the studio uses this source."}, key="source-ledger")
    st.subheader("Assumptions and limits")
    st.write(f"This case uses {inputs['history_months']} monthly returns. The portfolio search is long-only, fully invested and uses five-percentage-point weight steps. The fixed 60/40 benchmark has its own weights.")
    st.write("DCF values are scenario estimates from dated inputs. The app does not establish future compounded growth, issuer look-through, or cash-flow sufficiency for withdrawals. Direct Visa exposure remains a research scenario.")
    st.write("Projection display: each after-withdrawal ending balance is the median. The shaded bounds multiply it by exp(±σ√t), where σ is the historical annual volatility used as a log-space proxy and t is the year. An exhausted balance stays at zero. The central path, portfolio estimates and decision rules are unaffected.")
    with st.expander("Data card"):
        card = (ROOT / "docs" / "data-card.md").read_text(encoding="utf-8")
        base = "https://github.com/aidanklebenow/VISA-Research-NEW/blob/capstone-v2/Capstone/"
        st.markdown(card.removeprefix("# Data Card\n").replace("](../", f"]({base}"))
    st.write("OpenAI Codex assisted with implementation, validation and documentation. Purdue GenAI Studio supports source review. Claude reviewed the wording of Aidan's committee decisions for consistency.")
    st.write("The analysis and committee decisions belong to Aidan Klebenow. Education, not investment advice.")
    st.subheader("Reproduce the studio")
    st.code('"$HOME/.venvs/capstone/bin/python" -m streamlit run app.py', language="bash")
    st.markdown("[Launch instructions and sources](https://github.com/aidanklebenow/VISA-Research-NEW/tree/capstone-v2/Capstone) · [Data card](https://github.com/aidanklebenow/VISA-Research-NEW/blob/capstone-v2/Capstone/docs/data-card.md)")
