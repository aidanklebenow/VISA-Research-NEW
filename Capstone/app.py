"""Portfolio Trust — Valuation & Allocation Studio."""
import json
from pathlib import Path

import streamlit as st

from decision import evaluate
from help_text import help_for
from sleeve import aligned_estimates, allocation
from src.visa_model import run as run_visa
from studio_provenance import POPOVER_SCRIPT
from studio_agent import agent_dialog, open_agent, show_agent
from studio_ai import analyst_facts, ceiling_reasons, evidence_review
from studio_catalog import build_catalog
from studio_chat import show_chat
from studio_controls import ORIGINAL, apply_preset, controls, go_to_tab
from studio_guides import guide
from studio_investments import comparison_view, investment_panel
from studio_scenarios import PRESETS, preset_case, scenario_table, summarize
from studio_pages import client_context_cards, committee, methods, mix_checks, overview, portfolio, projections, sleeve_page, valuation
from studio_ui import DISCLOSURE, PAGES, TITLE, hero, pct, style

st.set_page_config(page_title=TITLE, page_icon="◈", layout="wide")

estimate_aligned = st.cache_data(show_spinner=False)(aligned_estimates)

try:
    inputs = controls(run_visa())
except (OSError, ValueError) as error:
    st.error(f"The original valuation could not be loaded. {error}")
    st.stop()

style(inputs["theme"])
left, right = st.columns([4, 1], vertical_alignment="center")
with left:
    hero()
with right:
    header_ask = st.button("Ask AI", key="top_ask_ai", type="primary")
    view = st.radio("Detail level", ("Client view", "Analyst view"), horizontal=True,
                    key="detail_level", label_visibility="collapsed")
analyst_view = view == "Analyst view"
try:
    result = evaluate(inputs["price"], inputs["maximum"] / 100, inputs["target"] / 100,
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

cached_preset = st.cache_data(show_spinner=False)(preset_case)
original_scenario = next(iter(PRESETS))
banner = st.container()
with st.expander("Compare scenarios"):
    comparison = st.multiselect("Choose two or three presets", tuple(PRESETS),
                                default=(original_scenario, "Visa on sale"),
                                max_selections=3, key="scenario_comparison")
    if len(comparison) >= 2:
        scenario_table({name: cached_preset(name) for name in comparison})
    else:
        st.caption("Select at least two scenarios to compare.")
tab_key = f"studio_page_{st.session_state.get('studio_revision', 0)}"
overview_tab, value_tab, portfolio_tab, sleeve_tab, projection_tab, ai_tab, committee_tab, methods_tab = st.tabs(
    PAGES, default=st.session_state.pop("studio_tab_target", "Overview"), key=tab_key, on_change="rerun"
)
if header_ask:
    open_agent(st.session_state.get(tab_key, "Overview"), prefill=False)
before = after = None
checks = {}


st.html(POPOVER_SCRIPT, unsafe_allow_javascript=True)

def set_preview(active):
    st.session_state.update(price=165. if active else ORIGINAL["price"],
                            maximum=5. if active else ORIGINAL["maximum"],
                            select_preview_weight=active)
    st.session_state.pop("sleeve", None)


with sleeve_tab:
    guide("Add an Investment", result, inputs)
    client_context_cards("Add an Investment", result, inputs, analyst_view=analyst_view)
    st.header("Add an Investment")
    active_investment = investment_panel(result, inputs)
    st.subheader("Single-Stock Sleeve: Visa (V)")
    candidate = result["candidate"]
    if result["cap"] == 0:
        st.info("Visa ceiling is 0.0%. " + " ".join(ceiling_reasons(result, inputs)))
    if result["cap"] == 0 or result["price"] != ORIGINAL["price"]:
        preview, restore = st.columns(2)
        preview.button("Preview at $165 comparison price", on_click=set_preview, args=(True,))
        restore.button("Back to original", on_click=set_preview, args=(False,))
    select_preview_weight = st.session_state.pop("select_preview_weight", False)
    if candidate and aligned:
        maximum = round(result["cap"] * 100, 6)
        if select_preview_weight:
            st.session_state["sleeve"] = maximum
        selected = st.slider(
            "Trial Visa weight (%)", 0., maximum or 7., step=min(.1, maximum) if maximum else .1,
            key="sleeve", disabled=not maximum,
            help=help_for("sleeve")
        ) / 100
        if not maximum:
            selected = 0.
            st.caption("The current valuation ceiling is 0.0%. A passing valuation and ETF screen are needed to enable the slider.")
        before = allocation(candidate["weights"], 0., aligned)
        after = allocation(candidate["weights"], selected, aligned)
        checks = mix_checks(after, inputs)
        if selected:
            inputs["changes"].append(f"Trial Visa weight: {pct(selected)}")
    sleeve_page(result, inputs, aligned, before, after, checks, inputs["theme"], analyst_view=analyst_view)

if inputs["changes"] or inputs["scenario"] != original_scenario:
    with banner:
        st.info("Modified case · " + inputs["scenario"] + " · " + " · ".join(inputs["changes"]))
        st.button("Back to original case", on_click=apply_preset, args=(original_scenario,))
        with st.expander("Current case compared with the original"):
            case = summarize(result, inputs["size"], inputs["withdrawal"])
            scenario_table({original_scenario: cached_preset(original_scenario), "Current case": case})

with overview_tab:
    guide("Overview", result, inputs)
    overview(result, decisions, inputs)
with value_tab:
    guide("Valuation", result, inputs)
    try:
        valuation(result, inputs["theme"], analyst_view=analyst_view)
    except (ValueError, ArithmeticError) as error:
        st.warning(f"A valuation scenario is unavailable. {error}")
with portfolio_tab:
    guide("Portfolio", result, inputs)
    if active_investment:
        comparison_view(*active_investment, result, inputs)
    portfolio(result, inputs, aligned, inputs["theme"], trial=after, analyst_view=analyst_view)
with projection_tab:
    guide("Projections", result, inputs, trial=after)
    projections(result, inputs, before, after, inputs["theme"], analyst_view=analyst_view,
                added=active_investment)
with ai_tab:
    guide("Ask the AI", result, inputs)
    client_context_cards("Ask the AI", result, inputs, analyst_view=analyst_view)
    st.header("Ask the AI")
    st.markdown("[Evidence Review (guarded source check)](#ai-evidence)")
    catalog = build_catalog(result, inputs, after, aligned, decisions, analyst_facts(result, inputs, after), before=before)
    show_agent(result, inputs, catalog, tab="Ask the AI", surface="page")
    with st.expander("Reference-case evidence browser"):
        show_chat(catalog, inputs["theme"])
    st.divider()
    evidence_review(result, bool(checks) and all(checks.values()))
with committee_tab:
    guide("Committee", result, inputs)
    client_context_cards("Committee", result, inputs, analyst_view=analyst_view)
    committee(decisions)
with methods_tab:
    guide("Methods", result, inputs)
    client_context_cards("Methods", result, inputs, analyst_view=analyst_view)
    methods(result, inputs)


for tab in (overview_tab, value_tab, portfolio_tab, sleeve_tab, projection_tab, ai_tab, committee_tab, methods_tab):
    tab.caption(DISCLOSURE)


if agent_context := st.session_state.pop("open_agent_context", None):
    agent_dialog(result, inputs, catalog, agent_context)

if anchor := st.session_state.pop("studio_scroll_target", None):
    target = json.dumps(anchor)
    st.html(f"""<script>
    function revealEvidence(attempts) {{
        const heading = document.getElementById({target});
        if (heading && heading.getClientRects().length) heading.scrollIntoView({{block: "start"}});
        else if (attempts) requestAnimationFrame(() => revealEvidence(attempts - 1));
    }}
    revealEvidence(90);
    </script>""", unsafe_allow_javascript=True)
