"""Finance views for the studio. Every view uses the same selected case."""
import json
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

from allocation_bands import APPROVED_BANDS, PRIOR_BANDS, band_check, shortfall_status
from model import IMPLEMENTED_CHECKS_PASS, OPEN_MANDATE_LIMITATION, Settings
from help_text import GLOSSARY
from model import Settings, sensitivity_grid, stress_suite
from sleeve import allocation, frontier, sensitivity
from src.analysis import reverse_dcf
from src.visa_model import run, scenario_inputs
from studio_analysis import pro_forma, project_balance
from studio_provenance import allocation_provenance, ceiling_provenance, correlation_provenance, operating_provenance, projection_provenance, valuation_provenance
from studio_sources import CAPSTONE, reconciliation_rows, source_rows, view_attribution
from studio_tables import bridge_table, grid_flags, operating_table, portfolio_flags, projection_flags, valuation_signals
from studio_validation import read_test_results, show_validation
from studio_ui import DISCLOSURE, FUNDS, PALETTES, chart, kpi, line, literal_currency, money, number_note, pct, share, status, table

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


def client_context_cards(tab, result, inputs, *, analyst_view):
    if analyst_view:
        return
    candidate = result["candidate"]
    ceiling = ("Client Visa ceiling", pct(result["cap"]), "Maximum direct Visa weight the current case can research.",
               ceiling_provenance(result, inputs))
    value = ("Client model value", share(result["value"]), "Estimated value of one Visa share.",
             valuation_provenance(result["visa"])["Value per share"])
    starting = ("Client starting balance", money(inputs["size"]), "Starting amount for dollar allocations and projections.",
                f"Starting account balance = {money(inputs['size'])}, supplied by the active scenario.")
    cards = []
    if tab == "Committee":
        cards = [value, ceiling, ("Comparison price", share(result["price"]),
                 "Active scenario price used by the research screen.",
                 f"Comparison price = {share(result['price'])} per Visa share from the active scenario.")]
    elif tab == "Methods":
        sources = source_rows()
        cards = [("Client history window", str(inputs["history_months"]), "Monthly returns used by the portfolio model.",
                  f"Selected window = {inputs['history_months']} monthly returns."),
                 ("Client filing sources", str(len(sources)), "Entries in the source register below.",
                  f"Number of listed sources = {len(sources)}.")]
        if record := read_test_results(ROOT / "evidence" / "test-results.json"):
            cards.append(("Client checks passed", f"{record['passed']}/{record['total']}",
                          f"Results from the key-free verification run on {record['run_date']}.",
                          f"Pass rate = {record['passed']} ÷ {record['total']} = {record['passed'] / (record['total'] or 1):.0%}."))
    elif tab in ("Ask the AI", "Add an Investment"):
        cards = [starting, value if tab == "Ask the AI" else ceiling]
        if candidate:
            provenance = allocation_provenance(candidate, result["estimates"], inputs["size"])
            metric = "Annual return" if tab == "Ask the AI" else "Annual volatility"
            field = "expected_return" if tab == "Ask the AI" else "volatility"
            meaning = "Annualized historical return estimate for the active allocation." if tab == "Ask the AI" else "Historical estimate of how much the existing allocation fluctuates."
            cards.append((f"Client {metric.lower()}", pct(candidate[field]), meaning, provenance[metric, "Estimate"]))
    for column, (label, value, meaning, formula) in zip(st.columns(len(cards)), cards):
        kpi(label, value, meaning, column, formula=formula)


def overview(result, decisions, inputs):
    st.header("Your portfolio in one minute")
    st.caption("Single-Stock Sleeve: Visa (V)")
    st.subheader("Bottom Line")
    st.write(decisions[0][1].split(". ", 1)[0] + ".")
    candidate = result["candidate"]
    formulas = valuation_provenance(result["visa"])
    allocation_formulas = (allocation_provenance(candidate, result["estimates"], inputs["size"])
                           if candidate else {})
    first, second, third, fourth = st.columns(4)
    kpi("Visa value", share(result["value"]),
        f"Modeled value per Visa share against {share(result['price'])} comparison price. Their gap drives trial eligibility.", first,
        formula=formulas["Value per share"])
    first.html(number_note(share(result["price"]),
                           f"Comparison price = {share(result['price'])} per Visa share from the active scenario.",
                           "Comparison price") + " comparison price")
    kpi("Visa ceiling", pct(result["cap"]), CEILING_HELP, second, formula=ceiling_provenance(result, inputs))
    kpi("Est. return", format(candidate["expected_return"], ".2%") if candidate else "—", RETURN_HELP, third,
        formula=allocation_formulas.get(("Annual return", "Estimate")))
    kpi("Est. volatility", format(candidate["volatility"], ".2%") if candidate else "—", RISK_HELP, fourth,
        formula=allocation_formulas.get(("Annual volatility", "Estimate")))
    if candidate:
        invested = [number_note(money(inputs["size"] * weight), allocation_formulas[ticker, "Allocation"],
                                "etf-allocation") + f" in {ticker}"
                    for ticker, weight in zip(result["tickers"], candidate["weights"]) if weight]
        year = project_balance(inputs["size"], candidate["expected_return"],
                               candidate["volatility"], inputs["withdrawal"])[0]
        st.html("<strong>Allocation in dollars</strong><br>" + " · ".join(invested))
        st.markdown("**Annual return and withdrawal**")
        formulas = projection_provenance([year], candidate, inputs)
        annotated = {field: number_note(money(year[field]), formulas[1, field], "projection-chart")
                     for field in ("Return dollars", "Low", "High")}
        withdrawal = number_note(money(inputs["withdrawal"]),
                                 f"Scheduled withdrawal = {money(inputs['withdrawal'])} per year, supplied by the active scenario.",
                                 "projection-chart")
        st.html(f"The first year illustrates {annotated['Return dollars']} of growth before the {withdrawal} "
                f"scheduled withdrawal. The illustrated ending balance ranges from {annotated['Low']} to {annotated['High']}.")
        covers = year["Return dollars"] >= inputs["withdrawal"]
        st.write(f"The central year's growth {'covers' if covers else 'falls short of'} that withdrawal. "
                 "The committee calls for a separate review of withdrawal sustainability.")
    st.markdown("**Visa verdict**")
    st.write(literal_currency(f"At the {share(result['price'])} comparison price, the current research ceiling is "
                              f"{pct(result['cap'])}."))
    reversal = next(text for heading, text in decisions if heading.startswith("6. "))
    st.write(literal_currency(reversal.split(". ", 1)[0] + "."))
    st.markdown("**What could change the decision**")
    st.write(literal_currency(". ".join(reversal.rsplit(". ", 2)[-2:])))
    st.subheader("How this app works")
    st.html("""<div class="studio-flow">
        <div><strong>Valuation →</strong><span>Estimate value per share</span></div>
        <div><strong>Ceiling →</strong><span>Limit the trial stock weight</span></div>
        <div><strong>Portfolio →</strong><span>Fund the stock from ETFs</span></div>
        <div><strong>Rule checks →</strong><span>Test return, risk and reserve</span></div>
        <div><strong>Committee decision</strong><span>Set the action and permitted use</span></div>
    </div>""")
    st.caption("Committee wording reflects the original reference case. Scenario results change with your inputs.")


def valuation(result, theme, *, analyst_view=False):
    st.header("Valuation")
    st.caption("Single-Stock Sleeve: Visa (V) · October 19, 2026 valuation · October 16, 2026 reference close")
    visa = result["visa"]
    inputs, history = visa["inputs"], visa["history"]
    estimates = visa["valuation"]
    formulas = valuation_provenance(visa)
    cases = {"Base": visa}
    cases.update({name.title(): run(scenario_inputs(inputs, name), history)
                  for name in ("downside", "low", "high")})
    downside = cases["Downside"]["valuation"]["per_share"]
    implied = reverse_dcf(inputs, history, price=result["price"])
    columns = st.columns(4)
    kpi("Base value", share(result["value"]), "Present value of the modeled business cash flows and balance-sheet adjustments per diluted economic share.", columns[0], formula=formulas["Value per share"])
    kpi("Low case", share(result["low"]), "Estimated value if the operating outlook is weaker.",
        columns[1], formula=valuation_provenance(cases["Low"])["Value per share"])
    columns[1].html(number_note(share(result["high"]),
                                valuation_provenance(cases["High"])["Value per share"], "Low case")
                    + " high case")
    kpi("Downside case", share(downside), "Estimated value if higher rates and weaker operations hit at once.",
        columns[2], formula=valuation_provenance(cases["Downside"])["Value per share"])
    kpi("WACC", f"{result['wacc']:.2%}", "Weighted average cost of capital. The rate discounts future operating cash flows.", columns[3], formula=formulas["WACC"])
    st.subheader("DCF cases against comparison price", anchor="visa-cases")
    p = PALETTES[theme]
    series = [("Downside", downside), ("Low", result["low"]), ("Base", result["value"]), ("High", result["high"])]
    fig = go.Figure()
    for label, value in series:
        case = cases[label]["valuation"]
        formula = (f"Equity ÷ diluted shares = {share(case['equity_value'])}m ÷ "
                   f"{case['economic_shares']:,.4f}m = {share(value)}")
        fig.add_trace(go.Scatter(x=[0, value], y=[label, label], mode="lines+markers+text",
                                line=dict(color=p["gold"] if label == "Base" else p["muted"], width=3),
                                text=["", share(value)], textposition="top left", cliponaxis=False,
                                showlegend=False, name=label, hovertemplate=formula + "<extra>%{fullData.name}</extra>"))
    fig.add_vline(x=result["price"], line_dash="dot", line_color=p["gold"])
    comparison = number_note(share(result["price"]),
                             f"Comparison price = {share(result['price'])} per share. The dotted line marks the active scenario input.",
                             "Comparison price")
    st.html(f'<div class="studio-chart-price">Dotted line · Comparison price {comparison}</div>')
    fig.update_xaxes(range=[0, max(result["price"], result["high"], result["value"]) * 1.17])
    fig.update_yaxes(range=[-.42, len(series) - .58])
    chart(fig, theme, "visa-cases", x_title="Value (USD per share)", y_title="Valuation case", x_nonnegative=True)

    with st.expander("Show the detailed numbers", expanded=analyst_view):
        st.subheader("Five-year operating pro forma", anchor="visa-pro-forma")
        st.caption("USD millions unless marked as a percentage or factor. Forecast periods are the five annual steps in the DCF.")
        rows = pro_forma(visa)
        formatted, flags = operating_table(rows)
        table(formatted, {}, key="visa-pro-forma", row_help=GLOSSARY, flags=flags,
              formulas=operating_provenance(visa, list(formatted[0])[1:]))
        st.caption("Operating margins summarize Visa’s network economics. Small changes can move free cash flow substantially.")
        st.caption(literal_currency(f"Present value of years 1–5: {money(estimates['explicit_pv'])}m · Present value of terminal cash flows: {money(estimates['terminal_pv'])}m"))

        st.subheader("Enterprise-to-equity bridge", anchor="visa-bridge")
        table(bridge_table(estimates), {}, key="visa-bridge", row_help=GLOSSARY,
              formulas={(name, "Value"): formula for name, formula in formulas.items()})
        st.subheader("Terminal value calculation", anchor="visa-terminal")
        terminal = {
            "Terminal NOPAT": money(estimates["terminal_nopat"]),
            "Terminal reinvestment rate": pct(inputs["terminal_growth"] / inputs["terminal_roic"]),
            "Terminal FCFF": money(estimates["terminal_fcff"]),
            "Terminal value": money(estimates["terminal_value"]),
            "Terminal PV": money(estimates["terminal_pv"]),
            "Terminal PV share": pct(estimates["terminal_share"]),
        }
        table([{"Measure": name, "Value": value} for name, value in terminal.items()], {},
              key="visa-terminal", source_key="visa-pro-forma", row_help={},
              formulas={(name, "Value"): formulas[name] for name in terminal})

        st.subheader("Valuation signals", anchor="visa-signals")
        signals, notable = valuation_signals(result, rows, implied)
        table(signals, {}, key="visa-signals", row_help=GLOSSARY, flags=notable,
              formulas={
                  ("Terminal PV share", "Value"): formulas["Terminal PV share"],
                  ("Price premium to base", "Value"): (
                      f"Price premium = comparison price ÷ base value − 1 = {share(result['price'])} ÷ "
                      f"{share(result['value'])} − 1 = {result['price'] / result['value'] - 1:.2%}."
                  ),
                  ("Average modeled growth", "Value"): (
                      "Average growth = sum of annual growth rates ÷ years = (" +
                      " + ".join(f"{row['Growth']:.4%}" for row in rows) +
                      f") ÷ {len(rows)} = {sum(row['Growth'] for row in rows) / len(rows):.2%}."
                  ),
              })

        st.subheader("Financing assumptions", anchor="visa-financing")
        financing = {
            "Risk-free rate": f"{inputs['risk_free']:.2%}",
            "Equity risk premium": f"{inputs['erp']:.2%}",
            "Share dilution": f"{inputs['incremental_dilution']:.2%}",
            "Debt principal": money(inputs["debt_principal"]),
        }
        table([{"Assumption": name, "Value": value} for name, value in financing.items()],
              {}, key="visa-financing", row_help={},
              formulas={(name, "Value"): formulas[name] for name in financing})
        st.subheader("WACC × terminal growth", anchor="visa-sensitivity")
        st.caption("The middle row and column meet at the current case. Invalid means the combination cannot support a DCF.")
        grid_details = {}
        grid = sensitivity(inputs, history, details=grid_details)
        grid_formulas = {}
        for cell, detail in grid_details.items():
            rate, growth, modeled = detail["wacc"], detail["growth"], detail["valuation"]
            if modeled:
                grid_formulas[cell] = (
                    f"Value per share = equity ÷ diluted shares = {share(modeled['equity_value'])}m ÷ "
                    f"{modeled['economic_shares']:,.4f}m = {share(modeled['per_share'])}. "
                    f"Terminal value = {share(modeled['terminal_fcff'])}m ÷ ({rate:.4%} − {growth:.2%}) "
                    f"= {share(modeled['terminal_value'])}m. This is the model's value at the selected rate and growth."
                )
            else:
                grid_formulas[cell] = (
                    f"Discount spread = WACC − terminal growth = {rate:.4%} − {growth:.2%} "
                    f"= {(rate - growth):.4%}. A valid valuation needs 0 ≤ growth < WACC < 100% "
                    "and must pass the operating and cash-flow checks."
                )
        table(grid, {}, key="visa-sensitivity", row_help={"*": GLOSSARY["WACC"]},
              flags={cell: note for cell, note in grid_flags(grid, result["price"]).items()
                     if "Base cell" in note or "Invalid DCF" in note}, group_title="Terminal growth (g)", formulas=grid_formulas)
        st.caption("Terminal growth of 3.5% or higher is aggressive against the model’s long-run nominal GDP assumption.")
        st.subheader("Reverse DCF")
        if implied["status"] == "solved":
            reverse_case = run(inputs | {"growth_shift": implied["uniform_activity_growth_shift"]}, history)
            ending = reverse_case["statements"][-1]["revenue"]
            starting = reverse_case["opening"]["revenue_runrate"]
            kpi("Implied annual net revenue growth", f"{implied['implied_net_revenue_cagr']:.2%}",
                "Growth that makes modeled value match the comparison price under the model’s fixed bridge and operating assumptions.",
                formula=f"Implied annual growth = (final revenue ÷ opening run rate)^(1 ÷ {len(rows)}) − 1 "
                f"= ({money(ending)} ÷ {money(starting)})^(1 ÷ {len(rows)}) − 1 "
                f"= {implied['implied_net_revenue_cagr']:.2%}. The model solves for growth at {share(result['price'])}.")
        else:
            st.caption("The comparison price is outside the model’s reverse DCF search range.")


def portfolio(result, inputs, aligned, theme, trial=None, *, analyst_view=False):
    st.header("Portfolio")
    st.caption(f"Historical estimates · {inputs['history_months']} monthly returns · October 30, 2026 research snapshot")
    candidate = result["candidate"]
    if candidate:
        formulas = allocation_provenance(candidate, result["estimates"], inputs["size"])
        columns = st.columns(3)
        kpi("Estimated Annual Return", pct(candidate["expected_return"]), RETURN_HELP, columns[0], formula=formulas["Annual return", "Estimate"])
        kpi("Estimated Annual Volatility", pct(candidate["volatility"]), RISK_HELP, columns[1], formula=formulas["Annual volatility", "Estimate"])
        kpi("Treasury Bill Reserve", pct(candidate["reserve_weight"]), RESERVE_HELP, columns[2], formula=formulas["SGOV reserve", "Estimate"])
        left, right = st.columns([2, 3])
        with left:
            weights = [(symbol, weight) for symbol, weight in zip(result["tickers"], candidate["weights"]) if weight > 0]
            p = PALETTES[theme]
            fig = go.Figure(go.Pie(labels=[symbol for symbol, _ in weights], values=[weight for _, weight in weights],
                                   hole=.68, sort=False, textposition="outside",
                                   customdata=[money(weight * inputs["size"]) for _, weight in weights],
                                   texttemplate="%{label} %{percent} · %{customdata}",
                                   marker=dict(colors=[p["gold"], p["muted"], p["line"], p["soft"], p["text"]],
                                               line=dict(color=p["surface"], width=2)),
                                   hovertemplate=f"%{{label}} · %{{percent}} × {money(inputs['size'])} = %{{customdata}}<extra></extra>"))
            fig.update_layout(showlegend=False)
            chart(fig, theme, "allocation-donut", height=250)
        with right:
            table([{"Fund": ticker, "Weight": pct(weight), "Allocation": money(weight * inputs["size"]),
                    "What it holds": FUNDS[ticker]} for ticker, weight in zip(result["tickers"], candidate["weights"])],
                  {"Fund": "Ticker for the exchange-traded fund.", "Weight": WEIGHT_HELP,
                   "Allocation": DOLLAR_HELP, "What it holds": "Summary of the assets the fund owns."}, key="etf-allocation", formulas=formulas)
        status("ETF model checks", result["portfolio_passes"])
        explanation = [OPEN_MANDATE_LIMITATION]
        if result["portfolio_passes"]:
            explanation.insert(0, IMPLEMENTED_CHECKS_PASS)
        st.caption(" ".join(explanation))

        checks_table, notable = portfolio_flags(candidate, inputs)
        table(checks_table, {"Check": "Portfolio assumption tested.", "Estimate": "Current modeled percentage.",
                             "Threshold": "Minimum for reserve and return, maximum for volatility."},
              key="portfolio-checks", flags=notable, formulas=formulas)
    else:
        st.warning("No ETF mix meets the return target with the selected fund caps and SGOV minimum.")
    if analyst_view:
        st.subheader("Allocation band check")
        prior_inside, prior_passed, _, _, _ = band_check(result["estimates"], PRIOR_BANDS)
        inside, passed, ranges, cushion, max_sgov = band_check(result["estimates"], APPROVED_BANDS)
        st.write(f"Prior bands · {prior_inside} inside · {prior_passed} pass")
        st.write(f"Approved narrowed bands · {inside} inside · {passed} pass · {inside - passed} fail")
        st.caption("Return ≥7.5%, volatility ≤10%, and SGOV ≥10% are required in both checks.")

        def band_label(bounds):
            return f"{bounds[0]:.0%}–{bounds[1]:.0%}"

        table([{"Fund": fund, "Prior band": band_label(PRIOR_BANDS[fund]),
                "Approved band": band_label(approved),
                "Passing range": band_label(ranges[fund]) if fund in ranges else "—"}
               for fund, approved in APPROVED_BANDS.items()],
              {"Fund": "Exchange-traded fund ticker.",
               "Prior band": "Weight range in the original Project 2 committee memo.",
               "Approved band": "Narrowed weight range in Capstone Decision 4.",
               "Passing range": "Weight extrema across approved mixes passing all three screens."},
              key="policy-bands")
        st.caption(f"55/30/15 return margin on this history: {cushion:+.3f} bp. "
                   + (f"Highest SGOV reaching 7.5% across the full grid: {max_sgov:.0%}."
                      if max_sgov is not None else "No grid mix reaches 7.5%."))
        st.subheader("Return shortfall monitor")
        target = Settings.target
        if candidate:
            annual_return = candidate["net_return_proxy"]
            st.write(f"{shortfall_status(annual_return)} · {annual_return:.5%} estimated vs {target:.2%} target")
        else:
            st.write(f"No selected mix · {target:.2%} policy target")
    st.subheader("60/40 comparison", anchor="benchmark")
    benchmark = result["benchmark"]
    benchmark_formulas = allocation_provenance(benchmark, result["estimates"], inputs["size"])
    benchmark_weights = [number_note(pct(weight), benchmark_formulas[ticker, "Weight"], "benchmark") + f" {ticker}"
                         for ticker, weight in zip(result["tickers"], benchmark["weights"]) if weight]
    benchmark_return = number_note(f"{benchmark['expected_return']:.2%}",
                                   benchmark_formulas["Annual return", "Estimate"], "benchmark")
    benchmark_risk = number_note(f"{benchmark['volatility']:.2%}",
                                 benchmark_formulas["Annual volatility", "Estimate"], "benchmark")
    st.html(" / ".join(benchmark_weights) + f" · {benchmark_return} estimated return · {benchmark_risk} estimated volatility")
    st.caption(view_attribution("allocation-donut"))
    st.caption("The fixed benchmark uses the same history window as the ETF search. Scenario fund caps apply to the search.")
    with st.expander("Show the detailed numbers · efficient frontier", expanded=analyst_view):
        st.subheader("Efficient frontier", anchor="frontier")
        if aligned:
            points = cached_frontier(aligned, result["cap"], inputs["reserve"]/100,
                                     inputs["volatility_limit"]/100, inputs["fund_limits"], include_weights=True)
            if points:
                fig = go.Figure()
                for name in ("ETF Only", "Visa Permitted"):
                    if name == "Visa Permitted" and result["cap"] < .05:
                        continue
                    series = [row for row in points if row["Universe"] == name]
                    trace = line([p["Volatility (%)"] for p in series], [p["Return (%)"] for p in series],
                                 name, theme, secondary=name == "Visa Permitted",
                                 hovertemplate="%{customdata}<br>Annual volatility = %{x:.3f}%<extra>%{fullData.name}</extra>")
                    trace.hovertemplate = "%{customdata}<extra>%{fullData.name}</extra>"
                    details = []
                    for point in series:
                        scenario = dict(weights=point["Weights"], expected_return=point["Return (%)"] / 100,
                                        volatility=point["Volatility (%)"] / 100, reserve_weight=point["Weights"][0])
                        formula = allocation_provenance(scenario, aligned, inputs["size"])
                        details.append(formula["Annual return", "Estimate"] + "<br>" +
                                       formula["Annual volatility", "Estimate"])
                    trace.customdata = details
                    fig.add_trace(trace)
                markers = [("Current ETF portfolio", candidate, result["tickers"]),
                           ("60/40 benchmark", benchmark, result["tickers"])]
                if trial and trial["weights"][-1] > 0:
                    markers.append(("With Visa", trial, result["tickers"] + ["V"]))
                for label, mix, names in markers:
                    if mix:
                        weights = " · ".join(f"{ticker} {weight:.1%}"
                                             for ticker, weight in zip(names, mix["weights"]) if weight)
                        estimates = aligned if len(names) > len(result["tickers"]) else result["estimates"]
                        detail = allocation_provenance(mix, estimates, inputs["size"])
                        fig.add_trace(go.Scatter(
                            x=[mix["volatility"] * 100], y=[mix["expected_return"] * 100],
                            mode="markers+text", text=[label], textposition="top left", name=label,
                            marker=dict(size=10, symbol="diamond"),
                            hovertemplate=f"{weights}<br>{detail['Annual volatility', 'Estimate']}<br>"
                                          f"{detail['Annual return', 'Estimate']}<extra></extra>",
                        ))
                chart(fig, theme, "frontier", x_title="Annual volatility (%)", y_title="Annual return (%)")
                st.caption("Best return at each risk level on the five-point grid within the reserve, fund and volatility rules. The Visa grid matches the ETF-only grid below a 5% ceiling.")
            else:
                st.caption("No grid allocations clear the selected limits.")
        else:
            st.caption("Aligned price history is required for the frontier.")

    with st.expander("Project 2 stress tests and sensitivity grid", expanded=analyst_view):
        st.caption("Project 2’s stress definitions applied to the active ETF case. Each row changes the named assumption and holds the other settings fixed.")
        settings = Settings(**result["settings"])
        options = {"history_months": inputs["history_months"], "fund_limits": inputs["fund_limits"]}
        stresses = cached_stresses(settings, **options, include_estimates=True)
        stress_formulas = {}
        for stress in stresses:
            if stress["result"]:
                formulas = allocation_provenance(stress["result"], stress["estimates"], inputs["size"])
                stress_formulas[stress["scenario"], "Return"] = formulas["Annual return", "Estimate"]
                stress_formulas[stress["scenario"], "Volatility"] = formulas["Annual volatility", "Estimate"]
        table([{"Scenario": row["scenario"], "Return": pct(row["result"]["expected_return"]) if row["result"] else "—",
                "Volatility": pct(row["result"]["volatility"]) if row["result"] else "—",
                "Verdict": "Stop" if row["stop"] else "Pass"} for row in stresses],
              {"Scenario": "Published stress assumption.", "Return": RETURN_HELP, "Volatility": RISK_HELP,
               "Verdict": "Stop means the modeled candidate is absent or fails a numerical check."},
              key="p2-stress", formulas=stress_formulas)
        stress_grid = cached_grid(settings, **options)
        grid = [{"Return target": pct(row["target"]), **{
            f"{cell['limit']:.2%}": cell["verdict"] for cell in row["cells"]}} for row in stress_grid]
        grid_details = {
            (pct(row["target"]), f"{cell['limit']:.2%}"): (
                f"Volatility check = {cell['volatility']:.4%} ≤ {cell['limit']:.2%}. "
                f"The return target is {row['target']:.2%}. Result: {cell['verdict']}."
                if cell["volatility"] is not None else
                f"Eligible allocation count = 0 at the {row['target']:.2%} return target under these constraints."
            )
            for row in stress_grid for cell in row["cells"]
        }
        table(grid, {column: "Required annual return." if column == "Return target" else
                     "Portfolio verdict at this volatility ceiling." for column in grid[0]},
              key="p2-grid", formulas=grid_details)


def holdings_table(mix, names, size, key, estimates):
    table([{"Asset": name, "Weight": pct(weight), "Allocation": money(weight * size)}
           for name, weight in zip(names, mix["weights"])],
          {"Asset": "ETF or direct stock ticker.", "Weight": WEIGHT_HELP, "Allocation": DOLLAR_HELP}, key=key,
          formulas=allocation_provenance(mix, estimates, size))


def sleeve_page(result, inputs, aligned, before, after, checks, theme, *, analyst_view=False):
    if not before:
        st.caption("A candidate ETF mix and aligned Visa history are needed to test a stock sleeve.")
    else:
        names = result["tickers"] + ["V"]
        columns = st.columns(2)
        for panel, heading, mix, key in zip(columns, ("ETF-only", "With Visa"), (before, after), ("before", "after")):
            with panel:
                st.subheader(heading)
                holdings_table(mix, names, inputs["size"], key, aligned)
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
                trace = line([w * 100 for w in weights], [row[field] * 100 for row in path],
                             label, theme, secondary=secondary, hovertemplate="Visa weight %{x:.2f}%<br>%{customdata}<extra></extra>")
                key = ("Annual return" if field == "expected_return" else "Annual volatility", "Estimate")
                trace.customdata = [allocation_provenance(row, aligned, inputs["size"])[key] for row in path]
                fig.add_trace(trace)
            chart(fig, theme, "sleeve-path", x_title="Visa weight (%)", y_title="Annual estimate (%)", x_nonnegative=True)
        with st.expander("Show the detailed numbers · correlations", expanded=analyst_view):
            st.subheader("Return correlations")
            rows = [{"Asset": name, **{ticker: f"{r:.2f}" for ticker, r in zip(names, values)}}
                    for name, values in zip(names, aligned["correlations"])]
            table(rows, {"Asset": "Asset whose monthly returns are compared.", **{
                name: f"Correlation with {name}. +1 moves together, −1 moves in opposite directions." for name in names}},
                  key="correlation", formulas=correlation_provenance(aligned["months"]))

    st.subheader("How valuation sets the ceiling", anchor="sleeve-rule")
    st.write("The ETF screen must pass. The ceiling is zero when price reaches the high case or fails the required discount to base value. Below the low case, the trial maximum applies, capped at 7%. Within the eligible range, the ceiling scales by the discount to base value. Visa is funded proportionally from the ETFs.")


def mix_checks(mix, inputs):
    return {
        "Annual return meets target": mix["expected_return"] >= inputs["target"] / 100,
        "Annual volatility within limit": mix["volatility"] <= inputs["volatility_limit"] / 100,
        "SGOV reserve meets minimum": mix["reserve_weight"] >= inputs["reserve"] / 100,
    }


def projections(result, inputs, before, after, theme, *, analyst_view=False, added=None):
    st.header("Projections", anchor="projection-chart")
    st.caption("Illustration from historical estimates, not a forecast.")
    st.write(literal_currency(f"{money(inputs['size'])} starting value · {money(inputs['withdrawal'])} scheduled year-end withdrawal"))
    candidate = result["candidate"]
    added_candidate = added[1]["candidate"] if added else None
    if not candidate and not added_candidate:
        st.caption("The five-year illustration needs a candidate allocation.")
        return
    cases = [("ETF-only", before or candidate)] if candidate else []
    if result["cap"] > 0 and after:
        cases.append(("With Visa", after))
    if added_candidate:
        cases.append((f"With {added[0]['ticker']} eligible", added_candidate))
    fig = go.Figure()
    upper = inputs["size"]
    for name, mix in cases:
        secondary = name != "ETF-only"
        rows = project_balance(inputs["size"], mix["expected_return"], mix["volatility"], inputs["withdrawal"])
        upper = max(upper, *(row["High"] for row in rows))
        x = [0] + [row["Year"] for row in rows]
        start = inputs["size"]
        formulas = projection_provenance(rows, mix, inputs)
        for bound in ("Low", "High"):
            shade = {"fill": "tonexty", "fillcolor": "rgba(139,132,118,.16)" if secondary else "rgba(173,131,52,.17)"} if bound == "High" else {}
            fig.add_trace(go.Scatter(
                x=x, y=[start] + [row[bound] for row in rows], mode="lines", line_width=0,
                showlegend=False, name=f"{name} {bound.lower()} estimate",
                customdata=[f"Starting balance = {money(start)}"] + [formulas[row["Year"], bound] for row in rows],
                hovertemplate="Year %{x} · %{customdata}<extra>%{fullData.name}</extra>", **shade,
            ))
        if name == cases[0][0]:
            cards = st.columns(3)
            last = rows[-1]
            for column, field, label, meaning in zip(
                cards, ("Ending balance", "Low", "High"),
                ("Year-five balance", "Year-five lower range", "Year-five upper range"),
                ("The central illustration after five annual withdrawals.",
                 "The lower end of the balance range under the model’s risk assumptions.",
                 "The upper end of the balance range under the model’s risk assumptions."),
            ):
                kpi(label, money(last[field]), meaning, column, formula=formulas[last["Year"], field])
        central = line(x, [start]+[r["Ending balance"] for r in rows], name, theme,
                       secondary=secondary, hovertemplate="Year %{x} · %{customdata}<extra>%{fullData.name}</extra>")
        central.customdata = [f"Starting account = {money(start)}"] + [
            f"{money(row['Starting balance'])} + {money(row['Return dollars'])} − "
            f"{money(row['Withdrawals'])} = {money(row['Ending balance'])}" for row in rows
        ]
        fig.add_trace(central)
        st.subheader(f"{name} · {pct(mix['expected_return'])} annual return")
        with st.expander("Show the detailed numbers", expanded=analyst_view):
            table([{"Year": row["Year"], **{column: money(value) for column, value in row.items() if column != "Year"}}
                   for row in rows],
                  {"Year": "Time since starting the portfolio.", "Starting balance": "Opening balance before that year’s return and withdrawal.",
                   "Return dollars": "Starting balance times the constant annual historical return estimate.",
                   "Withdrawals": "Cash paid at year end, limited to the remaining balance.",
                   "Ending balance": "Balance after the illustrated return and withdrawal.",
                   "Low": "Illustrated balance at the lower lognormal bound for this year.",
                   "High": "Illustrated balance at the upper lognormal bound for this year."}, key=f"projection-{name}",
                  flags=projection_flags(rows, inputs["size"], inputs["withdrawal"]),
                  formulas=formulas, source_key="projection-chart")

    fig.update_yaxes(range=[0, upper * 1.04], tickprefix="$", tickformat=",.0f")
    chart(fig, theme, "projection-chart", x_title="Year", y_title="Ending balance (USD)", y_nonnegative=True, height=300)
    st.caption("Likely range (about 2 in 3 outcomes) — not a forecast.")
    st.caption("The shaded range uses a lognormal illustration around the after-withdrawal balance. The approximate coverage comes from the assumed model.")
    if added:
        st.caption(f"Additional investment price source: [Yahoo Finance]({added[0]['source']}) "
                   f"· {'cached as of' if added[0]['cached'] else 'fetched on'} {added[0]['fetched_at'][:10]}.")


def committee(decisions):
    st.header("Committee Decision", anchor="committee")
    st.write("Decisions 2 and 3 are the two required recommendations, so they are shown first.")
    st.caption("My committee decisions for the original reference case")
    for heading, decision in decisions:
        with st.expander(heading):
            st.markdown(literal_currency(decision))


def methods(result, inputs):
    st.header("Data & Methods")
    st.subheader("Sources")
    table(source_rows(), {"Item": "Bundled input or observation.", "Source": "Provider or repo artifact.",
                          "Link": "Open the documented source.", "As-of date": "Date of the evidence or snapshot.",
                          "Used in": "How the studio uses this source."}, key="source-ledger", link_column="Link")
    st.subheader("Accuracy & audit trail")
    st.caption("Filing reconciliation for the original case. The starting revenue run rate and cash in the DCF include the October stub.")
    table(reconciliation_rows(), {
        "Line item": "Reported or reconciled filing item.", "Reported": "Reported amount in millions.",
        "Form": "SEC filing form.", "Period": "Reported fiscal period or balance sheet date.",
        "Locator": "Published source register locator.", "Model use": "How the model uses the reported amount.",
        "Filing": "Direct link to the SEC filing.",
    }, key="filing-reconciliation", link_column="Filing")
    show_validation()
    st.markdown(
        f"[AI tools, models and dates]({CAPSTONE}docs/validation-and-ai-use.md#ai-tools-models-and-dates)"
        f" · [Two independent AI systems compared]({CAPSTONE}docs/validation-and-ai-use.md#two-independent-ai-systems-compared)"
        f" · [Independent cold-run record]({CAPSTONE}docs/cold-run-record.md)"
    )
    st.subheader("Glossary", anchor="glossary")
    search = st.text_input("Search terms and definitions", key="glossary_search").strip().casefold()
    matches = [(term, definition) for term, definition in sorted(GLOSSARY.items())
               if search in (term + " " + definition).casefold()]
    if not matches:
        st.caption("No matching terms.")
    for term, definition in matches:
        if term in ("Withdrawal", "Lognormal range"):
            appears = "Projections"
        elif term in ("Issuer look-through", "Valuation ceiling", "Mandate", "Comparison price"):
            appears = "Valuation, Add an Investment or Committee"
        elif term in ("Volatility", "Correlation", "60/40", "ETF", "Efficient frontier", "Covariance",
                      "SGOV", "IEF", "LQD", "VTI", "VXUS", "Rebalancing", "Drawdown", "Adjusted close",
                      "Return target", "Annualized return", "Reserve"):
            appears = "Portfolio"
        else:
            appears = "Valuation"
        with st.expander(term):
            st.write(definition)
            st.caption(f"Appears in {appears}.")
    st.subheader("Assumptions and limits")
    st.write("The app fully values only Visa; other tickers can be researched and screened, but not valued.")
    st.write(f"This case uses {inputs['history_months']} monthly returns. The portfolio search is long-only, fully invested and uses five-percentage-point weight steps. The fixed 60/40 benchmark has its own weights.")
    st.write("DCF values are scenario estimates from dated inputs. The app does not establish future compounded growth, issuer look-through, or cash-flow sufficiency for withdrawals. Direct Visa exposure remains a research scenario.")
    st.write("Projection display: each after-withdrawal ending balance is the median. The shaded bounds multiply it by exp(±σ√t), where σ is the historical annual volatility used as a log-space proxy and t is the year. An exhausted balance stays at zero. The central path, portfolio estimates and decision rules are unaffected.")
    st.markdown(f"[Licensing, revisions and privacy]({CAPSTONE}docs/data-card.md#licensing-revisions-and-privacy)")
    with st.expander("Data card"):
        card = (ROOT / "docs" / "data-card.md").read_text(encoding="utf-8")
        base = CAPSTONE
        st.markdown(card.removeprefix("# Data Card\n").replace("](../", f"]({base}"))
    st.write(DISCLOSURE)
    st.markdown(literal_currency("### The agent confused Visa with the portfolio\n\nCodex's Dec 8 Phase 5 checkpoint reported, “Live end-to-end answers for all seven prompts remain open.” Claude's Dec 8 live test surfaced a draft the guard rejected: “The current model values the portfolio at $267.46 per share, and over the next five years it could range from roughly $103,369 on the low end to $140,092 on the high end.”\n\n$267.46 is the model's value per Visa share. The portfolio projections are account balances. The repaired agent labels each figure with its entity and unit, checks the citations sentence by sentence, and retries unsupported sentences. The Dec 9 Purdue evaluation passed manual review on 11 of 12 questions. [Phase 5 checkpoint](https://github.com/aidanklebenow/VISA-Research-NEW/blob/capstone-v3/Capstone/docs/rebuild-plan.md#phase-5-checkpoint) · [Live evaluation](https://github.com/aidanklebenow/VISA-Research-NEW/blob/capstone-v3/Capstone/evidence/agent-live-eval.md)"))
    st.subheader("Reproduce the studio")
    st.code("./run_app.sh", language="bash")
    st.markdown("[Launch instructions and sources](https://github.com/aidanklebenow/VISA-Research-NEW/tree/capstone-v3/Capstone) · [Data card](https://github.com/aidanklebenow/VISA-Research-NEW/blob/capstone-v3/Capstone/docs/data-card.md)")
