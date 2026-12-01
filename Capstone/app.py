"""Visa and Portfolio Trust in one committee review workflow."""
import os

import streamlit as st

from decision import evaluate
from evidence_review import advancement, build_prompt, request_studio_review, validate_response
from src.analysis import cases, reverse_dcf
from src.visa_model import load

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
    for key in (*reserved, "source", "excerpt", "response", "verified"):
        st.session_state.pop(key, None)


def evaluation_error(message):
    st.error(message)
    st.stop()


# REQ[CAP-01]: Streamlit is the README launch entry point.
with st.sidebar:
    st.header("Model Inputs")
    theme = st.radio("Appearance", ["Light", "Dark"], horizontal=True)
    st.button("Reset", on_click=reset)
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
        for label, key in reserved.items():
            old = baseline[key]
            scale = 1 if key == "debt_principal" else 100
            unit = "$ millions" if scale == 1 else "%"
            new = st.number_input(f"{label} ({unit})", value=float(old * scale),
                                  format="%.4f", key=label)
            if new != old * scale:
                overrides[key] = new / scale

if theme == "Dark":
    st.html("""<style>
        .stApp, [data-testid="stHeader"], [data-testid="stSidebar"] {
            background: #101925; color: #edf4f9;
        }
        .stApp :is(h1,h2,h3,p,label,small,li,th,td),
        .stApp [data-testid="stMetricValue"] {color: #edf4f9;}
        .stApp :is(input,textarea,button,summary), .stApp code {
            background: #203044; color: #edf4f9;
        }
        .stApp [data-testid="stAlert"] {background: #263c52;}
    </style>""")
st.title("Visa Portfolio Review")
try:
    result = evaluate(price, maximum / 100, target / 100, overrides)
    inputs = baseline | overrides
    values = cases(inputs, history)
    implied = reverse_dcf(inputs, history, price=price)
except (ValueError, ArithmeticError) as error:
    evaluation_error(str(error))

if overrides or (price, maximum, target) != tuple(defaults.values()):
    st.info("Modified case. Reset restores the original inputs.")

st.header("Bottom Line", anchor="bottom-line")
st.write("Visa’s estimated value and the ETF portfolio’s risk checks determine how much "
         "direct Visa exposure can be considered for further review.")
first, second, third = st.columns(3)
first.metric("Visa Estimated Value", f"${result['value']:.2f}")
second.metric("Comparison Price", f"${price:.2f}")
third.metric("Maximum Weight for Review", f"{result['cap']:.1%}")
if price >= result["value"]:
    st.write("The comparison price meets or exceeds the estimated value, so the review cap is zero.")
elif not result["portfolio_passes"]:
    st.write("The ETF case fails its portfolio checks, so the review cap is zero.")
elif not maximum:
    st.write("The trial maximum is zero.")
else:
    st.write("Both screens clear. The cap equals the trial maximum. A source check is required to advance.")

st.header("Visa Valuation", anchor="visa-valuation")
low, high = (values[scenario]["valuation"]["per_share"] for scenario in ("low", "high"))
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

st.header("Portfolio Trust", anchor="portfolio-trust")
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

st.header("AI Evidence Review", anchor="ai-evidence-review")
st.write("Use a dated public source to identify a risk or diligence question the financial models cannot read.")
source = st.text_input("Source link and date", key="source", on_change=lambda: st.session_state.pop("verified", None))
excerpt = st.text_area("Exact source excerpt", key="excerpt", on_change=lambda: st.session_state.pop("verified", None))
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
st.write(advancement(result["cap"], checked))

st.header("Committee Decision", anchor="committee-decision")
# REQ[CAP-05]: Committee judgments belong to Aidan.
for title in ("Mandate Choices", "Recommendation and System-Use Vote", "Decision Range",
              "Risks", "Reversal Trigger", "Committee Ask"):
    st.info(f"[AIDAN TO DECIDE] {title}")
