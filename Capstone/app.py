"""Visa and Portfolio Trust in one committee review workflow."""
import os
import json
from datetime import date
from pathlib import Path

import streamlit as st

from analyst import PROVIDERS, request_analysis
from decision import evaluate
from evidence_review import advancement, build_prompt, request_studio_review, validate_response
from src.analysis import reverse_dcf
from src.visa_model import load
from sleeve import aligned_estimates, allocation, frontier, sensitivity

cached_frontier = st.cache_data(show_spinner=False)(frontier)

st.set_page_config(page_title="Visa Portfolio Review", page_icon="◈", layout="wide")
defaults = {"price": 402.61, "maximum": 0.0, "target": 7.5}
reserved = {
    "Risk-free rate": "risk_free",
    "Equity risk premium": "erp",
    "Incremental share dilution": "incremental_dilution",
    "Debt principal": "debt_principal",
}


def reset():
    for key, value in defaults.items():
        st.session_state[key] = value
    for key in ("growth_shift", "cash_expense_shift", "wacc_shift", "terminal_growth", "discount", "sleeve", "analyst_result", "source", "excerpt", "response", "verified"):
        st.session_state.pop(key, None)


def evaluation_error(message):
    st.error(message)
    st.stop()


def clear_evidence_response():
    st.session_state.pop("response", None)
    st.session_state.pop("verified", None)


# REQ[CAP-01]: Streamlit is the README launch entry point.
with st.sidebar:
    st.header("Model Inputs")
    theme = st.radio("Appearance", ["Light", "Dark"], index=1, key="appearance", horizontal=True)
    st.button("Reset to Original Inputs", on_click=reset)
    price = st.number_input("Visa comparison price ($ per share)", min_value=.01,
                            value=defaults["price"], step=10., key="price")
    maximum = st.number_input("Trial maximum direct weight (%)", 0., 100.,
                              defaults["maximum"], step=1., key="maximum")
    target = st.number_input("ETF annual return target (%)", 0., 100.,
                             defaults["target"], step=.5, key="target")
    overrides = {}
    with st.expander("Visa Model Assumptions"):
        try:
            baseline, history = load()
        except (OSError, ValueError):
            evaluation_error("Required Visa source data is missing or unreadable.")
        driver_labels = {"growth_shift": "Revenue growth shift", "cash_expense_shift": "Cash expense ratio shift",
                         "wacc_shift": "WACC shift", "terminal_growth": "Terminal growth"}
        for key, label in driver_labels.items():
            old = float(baseline[key] * 100)
            new = st.number_input(f"{label} (%)", value=old, step=.5, key=key)
            if new != old:
                overrides[key] = new / 100
    discount = st.number_input("Minimum discount to base value (%)", 0., 50., 0., key="discount")

if theme == "Dark":
    st.html("""<style>
        .stApp {
            color-scheme: dark;
            --capstone-ink: #181715;
            --capstone-surface: #25221e;
            --capstone-text: #f1eade;
            --capstone-gold: #d6b36a;
            --capstone-border: #605442;
        }
        .stApp, [data-testid="stHeader"], [data-testid="stSidebar"] {
            background: var(--capstone-ink); color: var(--capstone-text);
        }
        .stApp [data-testid="stSidebar"] {
            background: #1e1c19;
            border-inline-end: 1px solid var(--capstone-border);
        }
        .stApp :is(h1,h2,h3,p,label,small,li,th,td),
        .stApp [data-testid="stMetricValue"] {color: var(--capstone-text);}
        .stApp h1 {
            color: var(--capstone-gold);
            font-family: Georgia, "Times New Roman", serif;
            font-weight: 500;
        }
        .stApp [data-testid="stMetricValue"] {color: var(--capstone-gold);}
        .stApp a {color: var(--capstone-gold);}
        .stApp :is(input,textarea,button,summary), .stApp code {
            background: var(--capstone-surface); color: var(--capstone-text);
        }
        .stApp [data-testid="stAlert"] {
            background: #30291e;
            border-inline-start: 2px solid var(--capstone-gold);
        }
        .stApp :is([data-baseweb="input"], [data-baseweb="textarea"],
                   [data-baseweb="select"] > div, [data-testid="stExpander"] details,
                   [data-testid="stCodeBlock"] pre) {
            background: var(--capstone-surface);
            color: var(--capstone-text);
            border-color: var(--capstone-border);
        }
        .stApp [data-baseweb="popover"] :is([role="listbox"], [role="option"]) {
            background: var(--capstone-surface); color: var(--capstone-text);
        }
        .stApp [data-baseweb="popover"] [role="option"]:hover {
            background: #3c3224;
        }
    </style>""")
st.title("Visa Portfolio Review")
st.caption("Built by Aidan Klebenow · Purdue University · FIN 43900 Capstone")
try:
    result = evaluate(price, maximum / 100, target / 100, overrides, minimum_discount=discount / 100)
    inputs = baseline | overrides
    implied = reverse_dcf(inputs, history, price=price)
except (ValueError, ArithmeticError) as error:
    evaluation_error(str(error))

if overrides or discount or (price, maximum, target) != tuple(defaults.values()):
    st.info("Modified case. Reset restores the original inputs.")

st.header("Bottom Line", anchor="bottom-line")
memo = (Path(__file__).resolve().parent / "docs" / "decision-memo.md").read_text(encoding="utf-8")
decision_section = memo.split("## Committee Decision\n", 1)[1].split("\n## Model Evidence", 1)[0]
committee_decisions = [section.strip().split("\n\n", 1) for section in decision_section.split("### ")[1:]]
st.caption("Aidan Klebenow’s committee decisions for the reference case")
for heading, decision in committee_decisions[:2]:
    st.info(decision.split(". ", 1)[0] + ".")
    with st.expander(heading):
        st.markdown(decision)
st.write("Visa’s estimated value and the ETF portfolio’s risk checks determine how much "
         "direct Visa exposure can be considered for further review.")
low, high, cap = result["low"], result["high"], result["cap"]
first, second, third = st.columns(3)
first.metric("Visa Estimated Value", f"${result['value']:,.0f}")
second.metric("Comparison Price", f"${price:,.0f}")
third.metric("Valuation Review Ceiling", f"{cap:.1%}")
st.caption("The ceiling is for review. The combined portfolio must still clear its mandate checks.")
if result["gap"] is not None:
    st.write(f"Discount to base value: {result['gap']:.1%}")
st.header("1. Visa Valuation", anchor="visa-valuation")
st.write(f"Modeled case range **${low:.2f} to ${high:.2f}**. "
         f"Weighted average cost of capital **{result['wacc']:.2%}**.")
st.caption("Discounted cash flow translates expected cash available to all capital providers "
           "into a value today. The weighted average cost of capital is the rate used to do that. "
           "The case range reflects different business assumptions.")
if implied["status"] == "solved":
    st.write(f"Implied annual sales growth **{implied['implied_net_revenue_cagr']:.2%}** "
             "under the reverse calculation, which works backward from the comparison price.")
else:
    st.write("The comparison price falls outside the reverse calculation’s search range.")
st.caption("October 19, 2026 valuation anchor. October 16 reference close. "
           "The trial comparison price leaves the original financing assumptions fixed.")

with st.expander("WACC × Terminal Growth"):
    st.caption("The middle cell uses the current case. Invalid cells cannot support a valuation.")
    st.dataframe(sensitivity(inputs, history), hide_index=True)

st.header("2. Portfolio Trust", anchor="portfolio-trust")
candidate = result["candidate"]
if candidate:
    cols = st.columns(3)
    cols[0].metric("Estimated Annual Return", f"{candidate['expected_return']:.2%}")
    cols[1].metric("Estimated Annual Volatility", f"{candidate['volatility']:.2%}")
    cols[2].metric("Treasury Bill Reserve", f"{candidate['reserve_weight']:.0%}")
    st.write("**ETF weights** · " + "  |  ".join(
        f"{ticker} {weight:.0%}" for ticker, weight in zip(result["tickers"], candidate["weights"])
    ))
    st.write("The ETF allocation clears the model checks." if result["portfolio_passes"]
             else "The ETF allocation fails at least one model check.")
else:
    st.warning("No ETF mix reaches the return target under the original reserve rule.")
b = result["benchmark"]
st.write(f"**60/40 comparison** · 60% VTI and 40% IEF · {b['expected_return']:.2%} estimated return "
         f"and {b['volatility']:.2%} estimated volatility.")
st.caption("Exchange-traded funds (ETFs) hold baskets of investments. Volatility measures "
           "variation in returns. The search compares allocations in 5-point steps using the "
           "October 30, 2026 research snapshot, a 10% SGOV reserve floor and a 10% volatility ceiling. "
           "Historical estimates do not establish five-year growth or the risk of a portfolio that adds Visa.")

after = None
current_portfolio_passes = False
st.header("3. Visa In The Portfolio")
st.caption("Project 2 client: $100,000, five years, 4% annual withdrawals, 7% corporate issuer look-through ceiling. The comparison models historical returns and risk.")
if candidate:
    try:
        estimates = aligned_estimates()
    except (OSError, ValueError) as error:
        st.warning("Combined risk unavailable. A dated, aligned Visa return history is required before sizing a sleeve.")
    else:
        limit = round(cap * 100, 6)
        weight = st.slider("Trial Visa weight (%)", 0., limit, step=min(.1, limit), key="sleeve") / 100 if limit else 0.
        before = allocation(candidate["weights"], 0., estimates)
        after = allocation(candidate["weights"], weight, estimates)
        st.dataframe([{"Asset": ticker, "ETF Only": f"{old:.1%}", "With Visa": f"{new:.1%}",
                       "ETF Only Dollars": f"${old * 100000:,.0f}", "With Visa Dollars": f"${new * 100000:,.0f}"}
                      for ticker, old, new in zip(result["tickers"] + ["V"], before["weights"], after["weights"])],
                     hide_index=True)
        st.table([{"Portfolio": label, "Estimated Return": f"{row['expected_return']:.1%}",
                   "Volatility": f"{row['volatility']:.1%}", "SGOV Reserve": f"{row['reserve_weight']:.1%}"}
                  for label, row in (("ETF Only", before), ("With Visa", after))])
        checks = {"Return target": after["expected_return"] >= target / 100,
                  "Volatility ceiling": after["volatility"] <= .10,
                  "SGOV reserve": after["reserve_weight"] >= .10}
        current_portfolio_passes = all(checks.values())
        for label, passed in checks.items():
            st.write(f"{label} · {'Pass' if passed else 'Fail'}")
        st.warning("Corporate issuer look-through is unavailable without dated holdings. Overall mandate clearance is unavailable.")
        if limit:
            path = [allocation(candidate["weights"], cap * i / 20, estimates) for i in range(21)]
            st.line_chart([{"Visa weight (%)": cap * i * 5, "Annual return (%)": row["expected_return"] * 100,
                            "Annual volatility (%)": row["volatility"] * 100} for i, row in enumerate(path)],
                          x="Visa weight (%)", y=["Annual return (%)", "Annual volatility (%)"])
        with st.expander("Efficient Frontier"):
            st.line_chart(cached_frontier(estimates, cap), x="Volatility (%)", y="Return (%)", color="Universe")
            st.caption("The frontier shows the best return at each risk level across five-point grid mixes that clear the reserve and volatility checks. Issuer clearance is separate. A ceiling below 5% produces coincident grid frontiers.")
        st.caption("This is a proportional funding path. Each risk estimate uses the covariance of the six return histories.")

st.header("4. AI Evidence Review", anchor="ai-evidence-review")
st.write("Use a dated public source to identify a risk or diligence question the financial models cannot read.")
source = st.text_input("Source link and date", key="source", on_change=clear_evidence_response)
excerpt = st.text_area("Exact source excerpt", key="excerpt", on_change=clear_evidence_response)
checked = None
if source.strip() and excerpt.strip():
    prompt = build_prompt(source, excerpt)
    st.code(prompt, language=None)
    api_key = os.environ.get("GENAI_API_KEY")
    model_id = os.environ.get("GENAI_MODEL")
    if api_key and model_id and st.button("Run Purdue GenAI Studio Review"):
        st.session_state.pop("verified", None)
        try:
            st.session_state["response"] = request_studio_review(prompt, api_key, model_id)
        except ValueError as error:
            st.session_state.pop("response", None)
            st.warning(str(error))
    raw = st.text_area("Paste the model’s JSON response", key="response",
                       on_change=lambda: st.session_state.pop("verified", None))
    if raw.strip():
        try:
            feedback = validate_response(excerpt, raw)
        except ValueError as error:
            st.warning(str(error))
        else:
            st.text(f"Quoted evidence: {feedback['quote']}")
            st.text(f"Mechanism: {feedback['mechanism']}")
            st.text(f"Diligence question: {feedback['question']}")
            if st.checkbox("I checked the source, mechanism and question.", key="verified"):
                checked = feedback
st.write(advancement(cap, checked, current_portfolio_passes))
if not (os.environ.get("GENAI_API_KEY") and os.environ.get("GENAI_MODEL")):
    st.info("AI unavailable — add your own key in .env.")

with st.expander("Saved AI Evidence Example"):
    example = json.loads((Path(__file__).parent / "evidence" / "ai-manual-review.json").read_text())
    st.caption(f"OpenAI Codex · Exact model unrecorded · {example['date']} · AI-generated, not verified")
    st.write(example["validated_fields"]["mechanism"])
    st.write(example["validated_fields"]["question"])
    st.write(example["challenge"])

st.subheader("Ask The Analyst")
purdue_available = bool(os.environ.get("GENAI_API_KEY") and os.environ.get("GENAI_MODEL"))
provider_options = ["No AI", *PROVIDERS]
provider = st.selectbox("AI provider", provider_options,
                        index=provider_options.index("Purdue GenAI Studio") if purdue_available else 0)
if purdue_available:
    st.caption(f"Purdue GenAI Studio available · {os.environ['GENAI_MODEL']}")
job = st.radio("Output", ["Question", "Committee report"], horizontal=True)
question = st.text_input("Question about this case", max_chars=500) if job == "Question" else ""
facts = {
    "visa.value": f"Estimated Visa value is ${result['value']:,.2f} per share.",
    "visa.ceiling": f"The valuation review ceiling is {cap:.1%}.",
    "mandate.issuer": "Total corporate issuer clearance requires dated holdings.",
}
if candidate:
    facts["etf.return"] = f"The ETF-only return estimate is {candidate['expected_return']:.2%}."
    facts["etf.risk"] = f"The ETF-only volatility estimate is {candidate['volatility']:.2%}."
if after:
    facts["sleeve.risk"] = f"The selected mix estimates {after['volatility']:.2%} annual volatility."
    facts["sleeve.return"] = f"The selected mix estimates {after['expected_return']:.2%} annual return."
allowed = ({"Answer": list(facts)} if job == "Question" else {
    "Strengths": [key for key in facts if key != "mandate.issuer"],
    "Weaknesses and risks": [key for key in facts if key.endswith(".risk") or key == "mandate.issuer"],
    "Mandate assessment": ["mandate.issuer"],
})
if provider == "No AI" and purdue_available:
    st.caption("No AI selected.")
elif provider == "No AI" or not os.environ.get(PROVIDERS[provider][1]):
    st.info("AI unavailable — add your own key in .env.")
else:
    _, key_name, model_name, default_model = PROVIDERS[provider]
    model = os.environ.get(model_name) or default_model
    cache_key = (provider, model, job, question, tuple(facts.items()))
    cached = st.session_state.get("analyst_result")
    if st.button("Generate", disabled=job == "Question" and not question.strip()) and (
        not cached or cached[0] != cache_key
    ):
        try:
            sections = request_analysis(provider, model, os.environ[key_name], question, facts, allowed)
        except ValueError as error:
            st.warning(str(error))
        else:
            cached = (cache_key, date.today().isoformat(), sections)
            st.session_state["analyst_result"] = cached
    if cached and cached[0] == cache_key:
        st.caption(f"{provider} · {model} · {cached[1]} · AI-generated, not verified")
        for section, entries in cached[2].items():
            st.write(f"**{section}**")
            for evidence_id, claim in entries:
                st.text(f"{claim} [{evidence_id}]")

st.markdown("[Where I caught the AI](https://github.com/aidanklebenow/VISA-Research-NEW/blob/capstone-v2/Capstone/docs/where-i-caught-the-ai.md)")


st.header("5. Committee Decision", anchor="committee-decision")
# REQ[CAP-05]: Committee judgments belong to Aidan.
for heading, decision in committee_decisions:
    with st.expander(heading):
        st.markdown(decision)
