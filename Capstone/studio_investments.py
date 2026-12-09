"""Research and session-only allocation comparison."""
import streamlit as st

from investment_research import (
    add_investment, added_candidate, remove_investment, research_metrics, research_ticker, reset_investments,
)
from studio_sources import view_attribution
from studio_ui import kpi, money, pct, status

cached_candidate = st.cache_data(show_spinner=False)(added_candidate)


def investment_panel(result, inputs):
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
        st.write(f"Expense ratio · {f'{ratio:.3%}' if isinstance(ratio, (int, float)) else 'Unavailable'}")
        st.write(f"Assets under management · {money(aum) if aum is not None else 'Unavailable'} "
                 f"{profile.get('currency') or ''}")
        if profile.get("holdings"):
            st.dataframe(profile["holdings"], hide_index=True)
            st.caption(f"Source: [Yahoo Finance holdings]({record['source']}) · Retrieved {record['fetched_at'][:10]}")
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
    kpi("Estimated annual return", f"{metrics['annual_return']:.2%}", "Mean monthly return times 12.", cols[0])
    kpi("Annual volatility", f"{metrics['volatility']:.2%}", "Sample monthly volatility times the square root of 12.", cols[1])
    kpi("Largest monthly drawdown", pct(metrics["max_drawdown"]), "Largest peak-to-trough loss measured at monthly closes.", cols[2])
    st.dataframe([{"Fund": ticker, "Return correlation": f"{correlation:.3f}"}
                  for ticker, correlation in metrics["correlations"].items()], hide_index=True)
    st.caption(f"Source: [Yahoo Finance history]({record['source']}) · " + view_attribution("etf-allocation"))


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
    rows = []
    for name, weight in zip(comparison["tickers"], candidate["weights"]):
        prior = original.get(name, 0)
        rows.append({"Investment": name, "Before": money(prior * size) if before else "—",
                     "After": money(weight * size), "Change": money((weight - prior) * size) if before else "—"})
    st.dataframe(rows, hide_index=True)
    st.caption(f"Source: [Yahoo Finance history]({record['source']}) · " + view_attribution("etf-allocation"))
    if before:
        risk_diff = 100 * (candidate["volatility"] - before["volatility"])
        weight = candidate["weights"][-1]
        change = f"Annual volatility changes by {risk_diff:+.2f} percentage points."
        st.write(f"The screen assigns {ticker} {pct(weight)} of the account, or {money(weight * size)}. {change}")
    st.write(f"Estimated return is {candidate['expected_return']:.2%} and volatility is {candidate['volatility']:.2%}.")
    for rule, passed in candidate["rules"].items():
        status(rule, passed)
