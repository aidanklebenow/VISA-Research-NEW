"""Guarded evidence review and analyst workspace."""
import json
import os
from datetime import date
from pathlib import Path

import streamlit as st

from analyst import PROVIDERS, request_analysis
from evidence_review import advancement, build_prompt, request_studio_review, validate_response


def clear_evidence_verification():
    for key in ("verified", "review_model", "review_date"):
        st.session_state.pop(key, None)


def clear_evidence_response():
    clear_evidence_verification()
    st.session_state.pop("response", None)


def ai_analyst(result, after, current_portfolio_passes):
    cap, candidate = result["cap"], result["candidate"]
    st.header("AI Analyst")
    st.subheader("Evidence Review")
    st.markdown("1. Enter a dated public source and paste an exact excerpt.\n"
                "2. Run Purdue GenAI Studio or paste its raw JSON reply.\n"
                "3. The guard requires exactly three fields and a verbatim quote of at least four words.\n"
                "4. Compare the mechanism and question with the source, then verify your interpretation.")
    st.write("Use a dated public source to identify a risk or diligence question the financial models cannot read.")
    source = st.text_input("Source link and date", key="source", on_change=clear_evidence_response,
                           help="Identifies the public evidence and its date. Changing it clears the prior response and verification.")
    excerpt = st.text_area("Exact source excerpt", key="excerpt", on_change=clear_evidence_response,
                           help="Paste a short verbatim excerpt. The guard checks the returned quote against this text.")
    checked = None
    if source.strip() and excerpt.strip():
        prompt = build_prompt(source, excerpt)
        st.code(prompt, language=None)
        api_key = os.environ.get("GENAI_API_KEY")
        model_id = os.environ.get("GENAI_MODEL")
        if api_key and model_id and st.button("Run Purdue GenAI Studio Review", help="Send this exact prompt to the configured Purdue model."):
            st.session_state.pop("verified", None)
            try:
                st.session_state["response"] = request_studio_review(prompt, api_key, model_id)
                st.session_state["review_model"] = model_id
                st.session_state["review_date"] = date.today().isoformat()
            except ValueError as error:
                st.session_state.pop("response", None)
                st.warning(str(error))
        raw = st.text_area("Paste the model’s JSON response", key="response",
                           on_change=clear_evidence_verification,
                           help="Paste the unchanged reply. Editing it clears the prior verification.")
        if raw.strip():
            model_label = st.session_state.get("review_model")
            if model_label:
                st.caption(f"Purdue GenAI Studio · {model_label} · {st.session_state['review_date']} · AI-generated, not verified")
            else:
                st.caption("Manual response · provider, model and date belong in your validation record · AI-generated, not verified")
            try:
                feedback = validate_response(excerpt, raw)
            except ValueError as error:
                st.warning(str(error))
            else:
                st.write(f"Quoted evidence: {feedback['quote']}")
                st.write(f"Mechanism: {feedback['mechanism']}")
                st.write(f"Diligence question: {feedback['question']}")
                if st.checkbox("I checked the source, mechanism and question.", key="verified",
                               help="Confirm that the source supports the interpretation. A passing case can advance to diligence."):
                    checked = feedback
    st.write(advancement(cap, checked, current_portfolio_passes))
    if not (os.environ.get("GENAI_API_KEY") and os.environ.get("GENAI_MODEL")):
        st.info("AI unavailable. The saved example and manual review are available without keys.")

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
                            index=provider_options.index("Purdue GenAI Studio") if purdue_available else 0,
                            help="Choose a configured provider or turn off live AI. Portfolio calculations are independent.")
    if purdue_available:
        st.caption(f"Purdue GenAI Studio available · {os.environ['GENAI_MODEL']}")
    job = st.radio("Output", ["Question", "Committee report"], horizontal=True,
                   help="Ask for a bounded answer or a report built from current app facts.")
    question = st.text_input("Question about this case", max_chars=500,
                             help="Ask about the value, ceiling, portfolio estimates or issuer rule.") if job == "Question" else ""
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
        st.caption("Choose a configured provider to generate a response.")
    else:
        _, key_name, model_name, default_model = PROVIDERS[provider]
        model = os.environ.get(model_name) or default_model
        cache_key = (provider, model, job, question, tuple(facts.items()))
        cached = st.session_state.get("analyst_result")
        if st.button("Generate", disabled=job == "Question" and not question.strip(),
                     help="Ask the selected model to choose from computed facts for this case.") and (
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
                    st.write(f"{claim} [{evidence_id}]")

    with st.expander("Where I caught the AI"):
        st.write("The Codex example linked incentives to volume. The excerpt gave no cash-payment timing, so the cash effect remained a diligence question.")
        st.write("Purdue gpt-oss:120b passed the exact-quote and JSON guard in 2.39 seconds. Gemma4:26b-a4b returned in 1.28 seconds, but Markdown fences caused rejection. Its market-share motive was unsupported by the excerpt.")
        st.markdown("[Exact prompt and raw outputs](https://github.com/aidanklebenow/VISA-Research-NEW/blob/capstone-v2/Capstone/docs/validation-and-ai-use.md#model-comparison)")
