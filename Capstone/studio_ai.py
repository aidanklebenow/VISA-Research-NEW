"""Guarded answers and evidence review for the current studio case."""
import json
import os
from datetime import date
from pathlib import Path

import streamlit as st

from analyst import UNAVAILABLE, select_facts
from evidence_review import advancement, build_prompt, request_studio_review, validate_response
from help_text import help_for
from studio_ui import money, pct, share


SUGGESTIONS = {
    "Why is the Visa ceiling 0% today?": ("visa.price_cases", "visa.ceiling", "visa.rule"),
    "What price would make Visa worth reviewing?": ("visa.discount", "visa.review_trigger", "visa.rule"),
    "How does the portfolio compare to 60/40?": ("etf.return", "etf.risk", "benchmark.6040"),
    "What are the biggest risks?": ("risk.valuation", "etf.return", "mandate.issuer"),
}
KEY_HELP = UNAVAILABLE + ". Set GENAI_MODEL and reload for live Purdue answers."


def ceiling_reasons(result, inputs):
    reasons = []
    if result["price"] >= result["high"]:
        comparison = "above" if result["price"] > result["high"] else "equal to"
        reasons.append(f"The {share(result['price'])} comparison price is {comparison} the {share(result['high'])} high case.")
    elif result["price"] >= result["value"] * (1 - inputs["discount"] / 100):
        reasons.append("The comparison price does not clear the minimum discount to base value.")
    if not result["portfolio_passes"]:
        reasons.append("The ETF portfolio screen is not passing.")
    if not inputs["maximum"]:
        reasons.append("The trial maximum is 0.0%.")
    return reasons


def _margin(gap):
    points = abs(gap) * 100
    if 0 < points < .1:
        return "by less than 0.1 percentage points"
    return f"by {points:.1f} percentage points" if points else "at the threshold"


def read_committee_decisions():
    memo = (Path(__file__).resolve().parent / "docs" / "decision-memo.md").read_text(encoding="utf-8")
    section = memo.split("## Committee Decision\n", 1)[1].split("\n## Model Evidence", 1)[0]
    return [entry.strip().split("\n\n", 1) for entry in section.split("### ")[1:]]


def analyst_facts(result, inputs, after, decisions=None):
    decisions = read_committee_decisions() if decisions is None else decisions
    by_number = {heading.split(".", 1)[0]: text for heading, text in decisions}
    reversal = by_number["6"]
    price, low, base, high = (result[key] for key in ("price", "low", "value", "high"))
    discount = inputs["discount"] / 100
    position = ("above the high case" if price > high else "at the high case" if price == high else
                "below the low case" if price < low else "within the low-to-high range")
    facts = {
        "visa.price_cases": f"The {share(price)} comparison price is {position}, with low, base, and high cases of {share(low)}, {share(base)}, and {share(high)}.",
        "visa.discount": f"The {pct(discount)} minimum discount and high-case hurdle require a price strictly below the cutoff of about {share(min(high, base * (1 - discount)))}.",
        "visa.ceiling": f"The calculated Visa ceiling is {pct(result['cap'])}, and the selected trial maximum is {pct(inputs['maximum'] / 100)}.",
        "visa.rule": "The ETF screen and price hurdles must pass, then the modeled discount scales the trial maximum unless the price is below the low case, where the full trial maximum applies up to 7.0%.",
        "visa.review_trigger": reversal.split(". ", 1)[0] + ".",
        "committee.action": by_number["7"],
        "committee.reversal": ". ".join(reversal.rsplit(". ", 2)[-2:]),
        "risk.valuation": "Visa's valuation is uncertain because its cash flows and discount rate are modeled, so the price-to-value gap does not establish that the price will fall.",
        "mandate.issuer": "Direct Visa ownership requires a mandate change, and checking the 7.0% issuer exposure limit requires dated ETF holdings.",
        "benchmark.6040": f"The fixed 60/40 VTI–IEF benchmark estimates {pct(result['benchmark']['expected_return'])} return and {pct(result['benchmark']['volatility'])} volatility.",
    }
    candidate = result["candidate"]
    if not candidate:
        facts["etf.weights"] = "There is no candidate ETF allocation under the current inputs."
        facts["etf.reserve"] = f"The SGOV minimum is {pct(inputs.get('reserve', 10.) / 100)}, and the current search has no candidate reserve to compare."
        facts["etf.return"] = "The current ETF search has no candidate that meets the return hurdle and allocation constraints."
        facts["etf.risk"] = "The volatility test is unavailable without a candidate ETF allocation."
        return facts

    weights = ", ".join(f"{ticker} {pct(weight)}" for ticker, weight in zip(result["tickers"], candidate["weights"]))
    facts["etf.weights"] = f"The current model allocation is {weights}."
    reserve, minimum = candidate["reserve_weight"], inputs.get("reserve", 10.) / 100
    reserve_amount = f" ({money(reserve * inputs['size'])})" if "size" in inputs else ""
    verdict = "passes" if candidate["rules"]["SGOV reserve meets minimum"] else "fails"
    facts["etf.reserve"] = f"The SGOV reserve is {pct(reserve)}{reserve_amount} vs the {pct(minimum)} minimum — {verdict} {_margin(reserve - minimum)}."
    # The report uses the same rule verdicts as the portfolio screen.
    for key, value_key, setting_key, setting_label, rule, higher_is_better in (
        ("return", "expected_return", "target", "target", "Return estimate proxy meets target", True),
        ("risk", "volatility", "volatility_limit", "limit", "Estimated volatility within proposed limit", False),
    ):
        value = candidate[value_key]
        threshold = inputs[setting_key] / 100
        gap = value - threshold if higher_is_better else threshold - value
        verdict = "passes" if candidate["rules"][rule] else "fails"
        metric = "return" if key == "return" else "volatility"
        facts[f"etf.{key}"] = f"ETF {metric} is {pct(value)} vs the {pct(threshold)} {setting_label} — {verdict} {_margin(gap)}."
    if after:
        limit = inputs["volatility_limit"] / 100
        gap = limit - after["volatility"]
        verdict = "passes" if gap >= 0 else "fails"
        facts["sleeve.risk"] = f"The trial mix is at {pct(after['volatility'])} volatility vs the {pct(limit)} limit — {verdict} {_margin(gap)}."
    return facts


def question_facts(question, facts):
    """Limit common questions to relevant facts and require their direct answer."""
    query = question.strip().rstrip("?").casefold()
    topics = (
        (("sgov", "reserve", "treasury bill"), ("etf.reserve", "etf.weights"), ("etf.return",)),
        (("60/40", "benchmark"), ("benchmark.6040", "etf.return", "etf.risk"), ("etf.weights",)),
        (("biggest risks", "main risks", "key risks"), ("risk.valuation", "etf.return", "mandate.issuer"), ("etf.risk",)),
        (("what would change", "reversal", "reverse the decision"), ("visa.review_trigger", "committee.reversal"), ("visa.rule", "mandate.issuer")),
        (("buy", "purchase", "initiate"), ("committee.action", "visa.ceiling", "visa.rule"), ("mandate.issuer", "visa.price_cases")),
        (("what price", "worth reviewing"), ("visa.review_trigger", "visa.discount"), ("visa.rule", "mandate.issuer")),
        (("why is the ceiling", "why is the visa ceiling"), ("visa.price_cases", "visa.ceiling"), ("visa.rule", "visa.discount")),
        (("weights", "allocation"), ("etf.weights", "etf.reserve"), ("etf.return", "etf.risk")),
    )
    for keywords, required, supporting in topics:
        if any(keyword in query for keyword in keywords):
            return {key: facts[key] for key in (*required, *supporting)}, required
    return facts, ()


def suggested_answer(question, facts):
    relevant, required = question_facts(question, facts)
    if required:
        ids = tuple(relevant)[:4]
        return select_facts(json.dumps({"Answer": ids}), facts, {"Answer": list(relevant)}, answer_minimum=2)
    return None


def clear_evidence_verification():
    for key in ("verified", "review_model", "review_date"):
        st.session_state.pop(key, None)


def clear_evidence_response():
    clear_evidence_verification()
    st.session_state.pop("response", None)


def load_saved_example(source, excerpt):
    clear_evidence_response()
    st.session_state.update(source=source, excerpt=excerpt)


def evidence_review(result, current_portfolio_passes):
    st.subheader("Evidence Review (guarded source check)", anchor="ai-evidence")
    example = json.loads((Path(__file__).parent / "evidence" / "ai-manual-review.json").read_text(encoding="utf-8"))
    _, source_line, excerpt_line = example["prompt"].splitlines()
    st.button("Load saved example", on_click=load_saved_example,
              args=(source_line.removeprefix("Source: "), excerpt_line.removeprefix("Excerpt: ")))
    st.markdown("1. Enter a dated public source and an exact excerpt.\n"
                "2. Run Purdue GenAI Studio or paste its raw JSON reply.\n"
                "3. The guard checks the three JSON fields and a verbatim quote.\n"
                "4. Verify that the source supports the interpretation.")
    source = st.text_input("Source link and date", key="source", on_change=clear_evidence_response, help=help_for("source"))
    excerpt = st.text_area("Exact source excerpt", key="excerpt", on_change=clear_evidence_response, help=help_for("excerpt"))
    key, model = os.environ.get("GENAI_API_KEY"), os.environ.get("GENAI_MODEL")
    if not (key and model):
        st.info(KEY_HELP + " Manual evidence review and the saved example are available.")
    if source.strip() and excerpt.strip():
        prompt = build_prompt(source, excerpt)
        with st.expander("Exact model prompt"):
            st.code(prompt, language=None)
        if key and model and st.button("Run Purdue GenAI Studio Review"):
            clear_evidence_verification()
            try:
                with st.spinner("Reviewing the public excerpt…"):
                    st.session_state["response"] = request_studio_review(prompt, key, model)
            except ValueError as error:
                st.session_state.pop("response", None)
                st.warning(str(error))
            else:
                st.session_state["review_model"] = model
                st.session_state["review_date"] = date.today().isoformat()
        raw = st.text_area("Paste the model’s JSON response", key="response",
                           on_change=clear_evidence_verification, help=help_for("response"))
        if raw.strip():
            if st.session_state.get("review_model"):
                st.caption(f"Purdue GenAI Studio · {st.session_state['review_model']} · "
                           f"{st.session_state['review_date']} · AI-generated, not verified")
            else:
                st.caption("Manual response · record provider, model and date · AI-generated, not verified")
            try:
                feedback = validate_response(excerpt, raw)
            except ValueError as error:
                st.warning(str(error))
            else:
                st.write(f"Quoted evidence: {feedback['quote']}")
                st.write(f"Mechanism: {feedback['mechanism']}")
                st.write(f"Diligence question: {feedback['question']}")
                checked = st.checkbox("I checked the source, mechanism and question.", key="verified", help=help_for("verified"))
                if result["cap"] <= 0 or not current_portfolio_passes:
                    st.caption("The quote and format passed. This case stays in evidence review while the financial screens are closed.")
                elif not checked:
                    st.caption("The quote and format passed. Confirm the interpretation when you’re ready.")
                else:
                    st.write(advancement(result["cap"], feedback, current_portfolio_passes))

    with st.expander("Saved AI Evidence Example"):
        st.caption(f"OpenAI Codex · GPT-6.2-Sol · CLI 0.172.0 · {example['date']} · AI-generated, not verified")
        st.write(example["validated_fields"]["mechanism"])
        st.write(example["validated_fields"]["question"])
        st.write(example["challenge"])
        st.code(example["raw_response"], language="json")
    with st.expander("Where I caught the AI"):
        st.write("The Codex example linked incentives to volume. The excerpt gave no cash-payment timing, so the cash effect remained a diligence question.")
        st.write("Purdue gpt-oss:120b passed the exact-quote and JSON guard in 2.39 seconds. Gemma4:26b-a4b returned in 1.28 seconds, but Markdown fences caused rejection. Its market-share motive was unsupported by the excerpt.")
        st.markdown("[Exact prompt and raw outputs](https://github.com/aidanklebenow/VISA-Research-NEW/blob/capstone-v2/Capstone/docs/validation-and-ai-use.md#model-comparison)")
