"""Portfolio Trust — Valuation & Allocation Studio."""
from pathlib import Path

import streamlit as st

from decision import evaluate
from sleeve import aligned_estimates, allocation
from src.visa_model import run as run_visa
from studio_ai import ai_analyst
from studio_controls import controls
from studio_pages import committee, methods, mix_checks, overview, portfolio, projections, sleeve_page, valuation
from studio_ui import PAGES, TITLE, hero, pct, style

st.set_page_config(page_title=TITLE, page_icon="◈", layout="wide")

original_valuation = st.cache_data(show_spinner=False)(run_visa)
evaluate_case = st.cache_data(show_spinner=False)(evaluate)
estimate_aligned = st.cache_data(show_spinner=False)(aligned_estimates)

try:
    inputs = controls(original_valuation())
except (OSError, ValueError) as error:
    st.error(f"The original valuation could not be loaded. {error}")
    st.stop()

style(inputs["theme"])
hero()
try:
    result = evaluate_case(inputs["price"], inputs["maximum"] / 100, inputs["target"] / 100,
                           inputs["overrides"], inputs["discount"] / 100,
                           reserve=inputs["reserve"] / 100, volatility_limit=inputs["volatility_limit"] / 100,
                           history_months=inputs["history_months"], fund_limits=inputs["fund_limits"])
except (ValueError, ArithmeticError) as error:
    st.error(f"This case could not be evaluated. {error}")
    st.stop()

try:
    aligned = estimate_aligned(history_months=inputs["history_months"])
except (OSError, ValueError):
    aligned = None

memo = (Path(__file__).resolve().parent / "docs" / "decision-memo.md").read_text(encoding="utf-8")
section = memo.split("## Committee Decision\n", 1)[1].split("\n## Model Evidence", 1)[0]
decisions = [entry.strip().split("\n\n", 1) for entry in section.split("### ")[1:]]

banner = st.empty()
overview_tab, value_tab, portfolio_tab, sleeve_tab, projection_tab, ai_tab, committee_tab, methods_tab = st.tabs(
    PAGES, default="Overview", key=f"studio_page_{st.session_state.get('studio_revision', 0)}"
)
before = after = None
checks = {}
with sleeve_tab:
    st.header("Add a Stock")
    st.caption("Single-Stock Sleeve: Visa (V)")
    candidate = result["candidate"]
    if candidate and aligned:
        maximum = round(result["cap"] * 100, 6)
        selected = st.slider(
            "Trial Visa weight (%)", 0., maximum or 7., step=min(.1, maximum) if maximum else .1,
            key="sleeve", disabled=not maximum,
            help="Trial allocation to Visa, funded proportionally from the ETFs. Changes before/after comparisons, current checks and the Visa illustration."
        ) / 100
        if not maximum:
            selected = 0.
            st.caption("The current valuation ceiling is 0.0%. A passing valuation and ETF screen are needed to enable the slider.")
        before = allocation(candidate["weights"], 0., aligned)
        after = allocation(candidate["weights"], selected, aligned)
        checks = mix_checks(after, inputs)
        if selected:
            inputs["changes"].append(f"Trial Visa weight: {pct(selected)}")
    sleeve_page(result, inputs, aligned, before, after, checks, inputs["theme"])

if inputs["changes"]:
    banner.info("Modified case · " + " · ".join(inputs["changes"]))

with overview_tab:
    overview(result, decisions)
with value_tab:
    try:
        valuation(result, inputs["theme"])
    except (ValueError, ArithmeticError) as error:
        st.warning(f"A valuation scenario is unavailable. {error}")
with portfolio_tab:
    portfolio(result, inputs, aligned, inputs["theme"])
with projection_tab:
    projections(result, inputs, before, after, inputs["theme"])
with ai_tab:
    ai_analyst(result, after, bool(checks) and all(checks.values()))
with committee_tab:
    committee(decisions)
with methods_tab:
    methods(result, inputs)
