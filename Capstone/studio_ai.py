"""Guarded answers and evidence review for the current studio case."""
import json
import os
from datetime import date
from pathlib import Path

import streamlit as st

from analyst import PROVIDERS, request_analysis, select_facts
from evidence_review import advancement, build_prompt, request_studio_review, validate_response
from help_text import help_for
from studio_ui import pct, share


SUGGESTIONS = {
    "Why is the Visa ceiling 0% today?": ("visa.price_cases", "visa.ceiling", "visa.rule"),
    "What price would make Visa worth reviewing?": ("visa.discount", "visa.review_trigger", "visa.rule"),
    "How does the portfolio compare to 60/40?": ("etf.return", "etf.risk", "benchmark.6040"),
    "What are the biggest risks?": ("visa.price_cases", "etf.risk", "mandate.issuer"),
}
KEY_HELP = "AI unavailable. To enable live Purdue answers, add GENAI_API_KEY to .env, set GENAI_MODEL, and reload the app."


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


def analyst_facts(result, inputs, after):
    price, low, base, high = (result[key] for key in ("price", "low", "value", "high"))
    discount = inputs["discount"] / 100
    position = ("above the high case" if price > high else "at the high case" if price == high else
                "below the low case" if price < low else "within the low-to-high range")
    facts = {
        "visa.price_cases": f"The {share(price)} comparison price is {position}, with low, base, and high cases of {share(low)}, {share(base)}, and {share(high)}.",
        "visa.discount": f"The {pct(discount)} minimum discount and high-case hurdle require a price strictly below the cutoff of about {share(min(high, base * (1 - discount)))}.",
        "visa.ceiling": f"The calculated Visa ceiling is {pct(result['cap'])}, and the selected trial maximum is {pct(inputs['maximum'] / 100)}.",
        "visa.rule": "The ETF screen and price hurdles must pass, then the modeled discount scales the trial maximum unless the price is below the low case, where the full trial maximum applies up to 7.0%.",
        "visa.review_trigger": "Aidan's committee decision calls for renewed research at $267.00 or below, subject to refreshed analysis and portfolio evidence.",
        "mandate.issuer": "Direct Visa ownership requires a mandate change, and checking the 7.0% issuer exposure limit requires dated ETF holdings.",
        "benchmark.6040": f"The fixed 60/40 VTI–IEF benchmark estimates {pct(result['benchmark']['expected_return'])} return and {pct(result['benchmark']['volatility'])} volatility.",
    }
    candidate = result["candidate"]
    if not candidate:
        facts["etf.return"] = "The current ETF search has no candidate that meets the return hurdle and allocation constraints."
        facts["etf.risk"] = "The volatility test is unavailable without a candidate ETF allocation."
        return facts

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


def suggested_answer(question, facts):
    question = question.strip().rstrip("?").casefold()
    if question == "why is the ceiling 0%":
        question = "why is the visa ceiling 0% today"
    ids = next((ids for title, ids in SUGGESTIONS.items() if title.rstrip("?").casefold() == question), None)
    if ids:
        return select_facts(json.dumps({"Answer": ids}), facts, {"Answer": list(facts)}, answer_minimum=2)
    return None


def ask_analyst(facts, *, scope, report=True):
    with st.container(border=True, key=f"{scope}_analyst_card"):
        st.subheader("Ask the Analyst", anchor=f"{scope}-analyst")
        purdue_ready = bool(os.environ.get("GENAI_API_KEY") and os.environ.get("GENAI_MODEL"))
        choices = ["No AI", *PROVIDERS]
        provider = st.selectbox(
            "AI provider", choices, index=choices.index("Purdue GenAI Studio") if purdue_ready else 0,
            key=f"{scope}_provider", help=help_for("provider"),
        )
        if purdue_ready:
            st.caption(f"Purdue GenAI Studio available · {os.environ['GENAI_MODEL']}")
        elif provider != "OpenAI API" or not os.environ.get("OPENAI_API_KEY"):
            st.info(KEY_HELP)

        job = st.radio("Output", ["Question", "Committee report"], horizontal=True,
                       key=f"{scope}_output", help=help_for("output")) if report else "Question"
        question_key = f"{scope}_question"
        question = ""
        if job == "Question":
            for index, title in enumerate(SUGGESTIONS):
                if index % 2 == 0:
                    columns = st.columns(2)
                columns[index % 2].button(title, key=f"{scope}_suggestion_{index}", width="stretch",
                                          on_click=st.session_state.update, args=({question_key: title},))
            question = st.text_input("Question about this case", key=question_key, max_chars=500,
                                     help=help_for("question"))
        cache_key = (provider, job, question, tuple(facts.items()))
        result_key = f"{scope}_answer"
        if st.button("Generate", key=f"{scope}_generate", disabled=job == "Question" and not question.strip()):
            st.session_state.pop(result_key, None)
            sections = suggested_answer(question, facts) if job == "Question" else None
            label = f"Studio facts · {date.today().isoformat()}"
            if sections is None:
                if provider == "No AI":
                    st.info("Choose a configured provider for a custom answer, or try a suggested question.")
                else:
                    _, key_name, model_name, default_model = PROVIDERS[provider]
                    key = os.environ.get(key_name)
                    if not key:
                        st.warning(KEY_HELP if provider == "Purdue GenAI Studio"
                                   else "AI unavailable. Add OPENAI_API_KEY to .env or select another provider.")
                    else:
                        model = os.environ.get(model_name) or default_model
                        allowed = ({"Answer": list(facts)} if job == "Question" else {
                            "Strengths": ["etf.return", "benchmark.6040"],
                            "Weaknesses and risks": [item for item in ("etf.risk", "sleeve.risk", "visa.price_cases")
                                                    if item in facts],
                            "Mandate assessment": ["mandate.issuer", "visa.rule", "visa.ceiling"],
                        })
                        try:
                            with st.spinner("Checking the current case facts…"):
                                sections = request_analysis(provider, model, key, question, facts, allowed)
                        except ValueError as error:
                            st.warning(str(error))
                        else:
                            label = f"{provider} · {model} · {date.today().isoformat()} · AI-generated, not verified"
            if sections:
                st.session_state[result_key] = (cache_key, label, sections)
        cached = st.session_state.get(result_key)
        if cached and cached[0] == cache_key:
            st.caption(cached[1])
            for section, entries in cached[2].items():
                if job == "Committee report":
                    st.write(f"**{section}**")
                st.write(" ".join(f"{claim} [{evidence_id}]" for evidence_id, claim in entries))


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
    st.subheader("Evidence Review")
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
        st.caption(f"OpenAI Codex · Exact model unrecorded · {example['date']} · AI-generated, not verified")
        st.write(example["validated_fields"]["mechanism"])
        st.write(example["validated_fields"]["question"])
        st.write(example["challenge"])
        st.code(example["raw_response"], language="json")
    with st.expander("Where I caught the AI"):
        st.write("The Codex example linked incentives to volume. The excerpt gave no cash-payment timing, so the cash effect remained a diligence question.")
        st.write("Purdue gpt-oss:120b passed the exact-quote and JSON guard in 2.39 seconds. Gemma4:26b-a4b returned in 1.28 seconds, but Markdown fences caused rejection. Its market-share motive was unsupported by the excerpt.")
        st.markdown("[Exact prompt and raw outputs](https://github.com/aidanklebenow/VISA-Research-NEW/blob/capstone-v2/Capstone/docs/validation-and-ai-use.md#model-comparison)")
