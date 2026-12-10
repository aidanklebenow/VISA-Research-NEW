"""Research and session-only allocation comparison."""
from math import sqrt

import streamlit as st

from investment_research import (
    add_investment, added_candidate, remove_investment, research_metrics, research_ticker, reset_investments,
)
from studio_sources import view_attribution
from studio_provenance import allocation_provenance
from studio_ui import kpi, literal_currency, money, number_note, pct, status, table

cached_candidate = st.cache_data(show_spinner=False)(added_candidate)


def investment_panel(result, inputs):
    st.caption("One added investment at a time. Adding another replaces the current research investment.")
    with st.expander("Research a stock or fund", expanded=True):
        with st.form("lookup_investment"):
            ticker = st.text_input("Yahoo Finance ticker", placeholder="SCHD or AAPL")
            mode = st.selectbox("Data source", ("Use cache if available", "Refresh from Yahoo Finance", "Use cached data only"))
            submitted = st.form_submit_button("Research ticker")
        if submitted:
            try:
                with st.spinner("Checking the profile and historical prices"):
                    st.session_state["investment_research"] = research_ticker(
                        ticker, refresh=mode == "Refresh from Yahoo Finance", offline=mode == "Use cached data only"
                    )
            except (ValueError, OSError) as error:
                st.session_state.pop("investment_research", None)
                st.warning(str(error))
        record = st.session_state.get("investment_research")
        if record:
            research_card(record, inputs)
            if record["ticker"] != "V" and record["ticker"] not in result["tickers"] and record["profile"].get("currency") == "USD":
                st.button("Add to portfolio", key="add_researched_investment",
                          on_click=add_investment, args=(st.session_state, record))
            else:
                st.caption("Use the Visa trial below for Visa. The screen accepts new assets with confirmed USD prices.")
        active = st.session_state.get("added_investment")
        if active:
            st.button("Remove", key="remove_investment", on_click=remove_investment, args=(st.session_state,))
        if active or record:
            st.button("Reset to original funds", key="reset_investments",
                      on_click=reset_investments, args=(st.session_state,))

    if active:
        ticker = active["ticker"]
        cap = st.number_input("Added investment cap (%)", 0., 100., 100., step=5., key=f"custom_cap_{ticker}")
        try:
            comparison = cached_candidate(active, inputs, fund_cap=cap / 100)
        except ValueError as error:
            st.warning(str(error))
        else:
            comparison_view(active, comparison, result, inputs)
            return active, comparison
    return None


def dated_source(record):
    return f"Yahoo Finance · {record['fetched_at'][:10]}", record["source"]


def research_card(record, inputs):
    profile = record["profile"]
    is_stock = profile["type"] == "EQUITY"
    st.subheader(f"{profile['name']} ({record['ticker']})")
    st.caption("Stock · screening only — no valuation" if is_stock else "Exchange-traded fund")
    if profile.get("description"):
        st.write(profile["description"])
    st.caption(f"Source: {'cached as of' if record['cached'] else 'fetched on'} {record['fetched_at'][:10]} · "
               f"[Yahoo Finance]({record['source']})")
    st.write(f"Sector or largest reported sector · {profile.get('sector') or 'Unavailable'}")
    if not is_stock:
        ratio, aum = profile.get("expense_ratio"), profile.get("aum")
        source = dated_source(record)
        if isinstance(ratio, (int, float)):
            st.html("Expense ratio · " + number_note(f"{ratio:.3%}", f"Reported annual expense ratio = {ratio:.3%} of fund assets.", source))
        if aum is not None:
            st.html("Assets under management · " + number_note(money(aum), f"Reported assets under management = {money(aum)}.", source))
        if profile.get("holdings"):
            rows = [{"Holding": item["ticker"], "Weight": f"{item['weight']:.2%}"} for item in profile["holdings"]]
            table(rows, {"Holding": "Published holding ticker.", "Weight": "Share of the source fund."},
                  key="research-holdings", source_key=source)
        else:
            st.caption("Top holdings unavailable from this source.")
    try:
        metrics = research_metrics(record)
    except ValueError as error:
        st.caption(str(error))
        return
    estimates = metrics["estimates"]
    st.caption(f"Adjusted monthly closes from {estimates['price_start']} through {estimates['price_end']}.")
    cols = st.columns(3)
    source = dated_source(record)
    annual, volatility, drawdown = (metrics[key] for key in ("annual_return", "volatility", "max_drawdown"))
    kpi("Estimated annual return", f"{annual:.2%}", "Mean monthly return scaled to one year.", cols[0],
        formula=f"Annual return = mean monthly return × 12 = {annual / 12:.5%} × 12 = {annual:.2%}.", source=source)
    kpi("Annual volatility", f"{volatility:.2%}", "Historical variation scaled to one year.", cols[1],
        formula=f"Annual volatility = monthly sample standard deviation × √12 = {volatility / sqrt(12):.5%} × √12 = {volatility:.2%}.", source=source)
    peak, trough = metrics["drawdown_prices"]
    kpi("Largest monthly drawdown", pct(drawdown), "Largest peak-to-trough loss measured at monthly closes.", cols[2],
        formula=f"Drawdown = trough ÷ prior peak − 1 = ${trough:,.2f} ÷ ${peak:,.2f} − 1 = {drawdown:.3%}.", source=source)
    rows = [{"Fund": ticker, "Return correlation": f"{correlation:.3f}"}
            for ticker, correlation in metrics["correlations"].items()]
    table(rows, {"Fund": "Fund from the active ETF universe.",
                 "Return correlation": "Pearson correlation of aligned monthly returns."},
          key="research-correlations", source_key=source)


def comparison_view(record, comparison, result, inputs):
    ticker = record["ticker"]
    st.subheader(f"Portfolio with {ticker} eligible")
    st.caption(f"Current screen cap {comparison['cap']:.2%}. The grid uses five-percentage-point steps. "
               "The 7% corporate issuer cap includes holdings inside funds and requires separate verification.")
    candidate = comparison["candidate"]
    if candidate is None:
        st.warning("The expanded fund set has no allocation that meets the return and reserve rules.")
        return
    size = inputs["size"]
    before = result["candidate"]
    original = dict(zip(result["tickers"], before["weights"])) if before else {}
    rows, formulas = [], {}
    for name, weight in zip(comparison["tickers"], candidate["weights"]):
        prior = original.get(name, 0)
        rows.append({"Investment": name, "Before": money(prior * size) if before else "—",
                     "After": money(weight * size), "Change": money((weight - prior) * size) if before else "—"})
        formulas[name, "Before"] = f"Before allocation = {prior:.2%} × {money(size)} = {money(prior * size)}." if before else None
        formulas[name, "After"] = f"After allocation = {weight:.2%} × {money(size)} = {money(weight * size)}."
        if before:
            formulas[name, "Change"] = f"Allocation change = {money(weight * size)} − {money(prior * size)} = {money((weight - prior) * size)}."
    table(rows, {"Investment": "Eligible holding.", "Before": "Base-case allocation.", "After": "Expanded-set allocation.",
                 "Change": "After less before."}, key="research-comparison", formulas=formulas, source_key=dated_source(record))
    st.caption(view_attribution("etf-allocation"))
    if before:
        risk_diff = 100 * (candidate["volatility"] - before["volatility"])
        weight = candidate["weights"][-1]
        change = f"Annual volatility changes by {risk_diff:+.2f} percentage points."
        st.write(literal_currency(f"The screen assigns {ticker} {pct(weight)} of the account, or {money(weight * size)}. {change}"))
    provenance = allocation_provenance(candidate, comparison["metrics"]["estimates"], size)
    st.html("Estimated annual return · " + number_note(f"{candidate['expected_return']:.2%}",
            provenance["Annual return", "Estimate"], dated_source(record)) + " · Volatility · " +
            number_note(f"{candidate['volatility']:.2%}", provenance["Annual volatility", "Estimate"], dated_source(record)))
    for rule, passed in candidate["rules"].items():
        status(rule, passed)
