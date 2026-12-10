"""Question routing, session chat and linked evidence cards."""
from datetime import date
import json
import os
import re

import plotly.graph_objects as go
import streamlit as st

from analyst import BlockedAnswer, PROVIDERS, UNAVAILABLE, request_analysis, select_facts
from help_text import GLOSSARY, help_for
from studio_ai import KEY_HELP, question_facts
from studio_catalog import slug
from studio_controls import go_to_tab
from studio_sources import view_attribution
from studio_ui import PALETTES, chart, line, table


COMMON_QUESTIONS = {
    "Valuation": {
        "What is Visa worth and why?": ("valuation.base", "bridge.enterprise-value", "valuation.terminal-pv-share"),
        "How sensitive is Visa's value to the discount rate (WACC) and long-term growth?": ("valuation.wacc", "valuation.terminal-growth", "grid.low-high", "grid.high-low"),
        "What growth does Visa's current share price assume?": ("valuation.reverse-dcf-growth", "valuation.average-modeled-growth"),
        "How much cash could Visa's business generate over the next five years?": ("proforma.fcff.year-1", "proforma.fcff.year-5", "glossary.fcff"),
        "How do we get from the value of Visa's business to what shareholders own?": ("bridge.enterprise-value", "bridge.net-non-operating-adjustments", "bridge.equity-value"),
    },
    "Visa decision": {
        "Why can't the portfolio buy Visa right now?": ("visa.price_cases", "visa.ceiling", "visa.rule"),
        "At what price would Visa be worth a closer look?": ("visa.review_trigger", "visa.discount"),
        "Is Visa a good fit for my portfolio today?": ("committee.action", "visa.ceiling", "visa.rule"),
        "What would make the committee change its decision?": ("visa.review_trigger", "committee.reversal"),
    },
    "Portfolio & allocation": {
        "Why is so much of my money in Treasury bills (SGOV)?": ("etf.reserve", "etf.weights", "etf.return"),
        "How much of my money is set aside in Treasury bills (SGOV)?": ("etf.reserve", "etf.weights"),
        "How much of my money is in each fund?": ("etf.weights", "etf.reserve"),
        "What rules determine how my money is split across the funds?": ("etf.reserve", "etf.return", "etf.risk"),
    },
    "Risk": {
        "What are the biggest risks to my plan?": ("risk.valuation", "etf.return", "mandate.issuer"),
        "What happened in the hardest scenario you tested?": ("stress.stops", "etf.risk"),
        "How do you estimate how much my portfolio could swing in a year?": ("glossary.volatility", "glossary.correlation", "etf.risk"),
    },
    "Projections & withdrawals": {
        "Can I keep withdrawing $4,000 a year?": ("projection.withdrawal", "projection.limit", "projection.etf-only.year-5"),
        "What could my balance look like after five years?": ("projection.etf-only.year-1", "projection.etf-only.year-5", "projection.limit"),
        "How should I read the range of possible ending balances?": ("glossary.lognormal-range", "projection.etf-only.year-5"),
    },
    "Benchmark": {
        "How does my portfolio compare with a standard 60% stock / 40% bond mix?": ("benchmark.6040", "etf.return", "etf.risk"),
        "Which funds are in the 60% stock / 40% bond comparison?": ("benchmark.6040", "glossary.60-40"),
        "Does the comparison portfolio follow the same rules as mine?": ("checks.benchmark-policy", "benchmark.6040"),
    },
    "Method & assumptions": {
        "What does the weighted average cost of capital (WACC) mean for me?": ("glossary.wacc", "valuation.wacc"),
        "Which assumptions have the biggest effect on the results?": ("method.inputs", "valuation.terminal-pv-share", "etf.return"),
        "What do you assume about growth after the forecast ends?": ("glossary.terminal-growth-g", "valuation.terminal-growth"),
        "How do you check whether different funds own too much of the same company?": ("glossary.issuer-look-through", "mandate.issuer"),
    },
    "AI & limitations": {
        "What important things can't this model tell me?": ("mandate.issuer", "projection.limit", "method.scope"),
        "How does the assistant check the numbers it gives me?": ("ai.guard", "ai.answer"),
        "Can this assistant tell me what stocks to buy?": ("method.scope", "method.outside"),
    },
}
QUESTION_OPTIONS = tuple((category, question) for category, questions in COMMON_QUESTIONS.items() for question in questions)
OUTSIDE = ("method.scope", "method.outside")


def scoped_reply(catalog):
    return {"Answer": [(key, catalog.facts[key].text) for key in OUTSIDE]}


def context_for(question, catalog):
    """Find a small, case-bound set of relevant facts for the provider."""
    query = question.casefold()
    if re.search(r"\b(stock tips?|unrelated compan\w*|bitcoin|tesla|apple|nvidia|nvda|aapl|msft|tsla)\b", query):
        return {}, OUTSIDE
    facts = {key: fact.text for key, fact in catalog.facts.items()}
    for questions in COMMON_QUESTIONS.values():
        for title, ids in questions.items():
            if query.rstrip("?") == title.casefold().rstrip("?"):
                required = tuple(key for key in ids if key in facts)
                if len(required) < 2:
                    required += ("method.scope",)
                return {key: facts[key] for key in required}, required

    if re.search(r"\b(what is|define|meaning of|what does .* stand for)\b", query):
        for term in sorted(GLOSSARY, key=len, reverse=True):
            if re.search(r"(?<!\w)" + re.escape(term.casefold()) + r"(?!\w)", query):
                key = "glossary." + slug(term)
                support = {"WACC": "valuation.wacc", "FCFF": "proforma.fcff.year-1"}.get(term, "method.scope")
                return {item: facts[item] for item in (key, support)}, (key,)

    relevant, required = question_facts(question, facts)
    if required:
        return relevant, required

    tokens = set(re.findall(r"[a-z0-9]+", query))
    keywords = {"visa", "etf", "sgov", "vti", "vxus", "ief", "lqd", "wacc", "dcf", "cash", "income",
                "valuation", "terminal", "growth", "fcff", "nopat", "capex", "nwc", "depreciation",
                "return", "risk", "volatility", "reserve", "withdrawal", "withdrawals", "projection",
                "committee", "decision", "decisions", "mandate", "allocation", "stress", "benchmark", "margin", "price",
                "portfolio", "frontier", "correlation", "evidence", "model", "ai", "guard", "revenue"}
    if not tokens & keywords:
        return {}, OUTSIDE
    stop = {"what", "which", "show", "does", "the", "a", "an", "this", "why", "has", "is", "how",
            "will", "for", "in", "so", "me", "of", "can", "to", "with", "was", "did", "are", "do"}
    query_terms = tokens - stop
    ranked = sorted(
        facts,
        key=lambda key: (len(query_terms & set(re.findall(r"[a-z0-9]+", key.casefold()))),
                         len(query_terms & set(re.findall(r"[a-z0-9]+", facts[key].casefold())))),
        reverse=True,
    )
    return {key: facts[key] for key in ranked[:12]}, ()


def evidence_cards(sections, catalog):
    return [(identifier, catalog.facts[identifier]) for entries in sections.values() for identifier, _ in entries]


def _miniature(view, rows, theme, key):
    if view == "visa-cases":
        price = rows[-1]["USD per share"]
        p = PALETTES[theme]
        fig = go.Figure()
        for row in rows[:-1]:
            value, case = row["USD per share"], row["Case"]
            fig.add_trace(go.Scatter(x=[0, value], y=[case, case], mode="lines+markers",
                                     line_color=p["gold"] if case == "Base" else p["muted"],
                                     showlegend=False, hovertemplate="$%{x:,.2f}<extra></extra>"))
        fig.add_vline(x=price, line_dash="dot", line_color=p["gold"])
        chart(fig, theme, key, height=190, x_title="USD/share · dotted line = comparison price", source_key=view)
    elif view == "frontier":
        fig = go.Figure()
        for index, name in enumerate(dict.fromkeys(row["Universe"] for row in rows)):
            selected = [row for row in rows if row["Universe"] == name]
            fig.add_trace(line([r["Volatility (%)"] for r in selected], [r["Return (%)"] for r in selected],
                               name, theme, secondary=bool(index)))
        chart(fig, theme, key, height=200, x_title="Volatility (%)", y_title="Return (%)", source_key=view)
    elif view == "projection-chart":
        fig = go.Figure()
        for index, case in enumerate(rows):
            x = [0] + [row["Year"] for row in case["rows"]]
            for bound in ("Low", "High"):
                fig.add_trace(go.Scatter(x=x, y=[case["start"]] + [row[bound] for row in case["rows"]],
                                         mode="lines", line_width=0, showlegend=False,
                                         fill="tonexty" if bound == "High" else None,
                                         fillcolor="rgba(173,131,52,.17)", hoverinfo="skip"))
            fig.add_trace(line(x, [case["start"]] + [r["Ending balance"] for r in case["rows"]],
                               case["name"], theme, secondary=bool(index)))
        maximum = max([case["start"] for case in rows] + [r["High"] for case in rows for r in case["rows"]])
        fig.update_yaxes(range=[0, maximum * 1.04], tickprefix="$", tickformat=",.0f")
        chart(fig, theme, key, height=205, x_title="Year", y_title="Balance (USD)", source_key=view)
    else:
        table(rows, {}, key=key, row_help={}, source_key=view)


def _make_reply(question, job, provider, catalog):
    relevant, required = context_for(question, catalog)
    today = date.today().isoformat()
    local_label = f"Studio · local facts · {today} · check the evidence"
    if required == OUTSIDE and job == "Question":
        return scoped_reply(catalog), local_label

    _, key_name, model_name, default_model = PROVIDERS.get(provider, ("", "", "", ""))
    key = os.environ.get(key_name) if key_name else None
    if not key:
        if any(os.environ.get(config[1]) for config in PROVIDERS.values()):
            raise ValueError(UNAVAILABLE if provider != "No AI" else "Select a configured provider to generate a live answer.")
        if job == "Question":
            ids = required or tuple(relevant)[:2]
            response = select_facts(json.dumps({"Answer": ids}), relevant, {"Answer": list(relevant)}, answer_minimum=2)
            return response, f"Pre-written fact summary (no AI) · Studio · {today} · check the evidence"
        raise ValueError(UNAVAILABLE)

    if job == "Question":
        allowed = {"Answer": list(relevant)}
    else:
        relevant = {identifier: entry.text for identifier, entry in catalog.facts.items()}
        required = ()
        allowed = {
            "Strengths": ["etf.return", "benchmark.6040", "etf.weights"],
            "Weaknesses and risks": [key for key in ("etf.risk", "sleeve.risk", "risk.valuation") if key in relevant],
            "Mandate assessment": ["mandate.issuer", "visa.ceiling", "etf.reserve"],
        }
    model = os.environ.get(model_name) or default_model
    with st.spinner("Checking the current case facts…"):
        response = request_analysis(provider, model, key, question, relevant, allowed, required=required)
    return response, f"{provider} · {model} · {today} · AI-generated, check the evidence"


def _enqueue_common_question():
    picked = st.session_state.pop("common_question", None)
    if picked:
        st.session_state["pending_studio_question"] = picked[1]


def clear_chat():
    for key in ("studio_chat", "pending_studio_question", "common_question"):
        st.session_state.pop(key, None)


def show_chat(catalog, theme):
    st.subheader("Ask the Analyst", anchor="ask-the-analyst")
    purdue_ready = bool(os.environ.get("GENAI_API_KEY") and os.environ.get("GENAI_MODEL"))
    providers = ["No AI", *PROVIDERS]
    provider = st.selectbox("AI provider", providers,
                            index=providers.index("Purdue GenAI Studio") if purdue_ready else 0,
                            key="analyst_provider", help=help_for("provider"))
    if purdue_ready:
        st.caption(f"Purdue GenAI Studio available · {os.environ['GENAI_MODEL']}")
    elif not os.environ.get("OPENAI_API_KEY"):
        st.info(KEY_HELP)
    job = st.radio("Output", ("Question", "Committee report"), horizontal=True, help=help_for("output"))
    st.button("Clear chat", on_click=clear_chat)
    st.selectbox("Common questions", QUESTION_OPTIONS, index=None, key="common_question",
                 placeholder="Choose a question", format_func=lambda pair: f"{pair[0]} · {pair[1]}",
                 on_change=_enqueue_common_question, help=help_for("question"))
    question = st.chat_input("Ask any question about this case", key="analyst_chat_input", max_chars=500)
    question = question or st.session_state.pop("pending_studio_question", None)

    history = st.session_state.setdefault("studio_chat", [])
    if question:
        entry = {"question": question, "job": job}
        try:
            sections, label = _make_reply(question, job, provider, catalog)
        except BlockedAnswer as error:
            entry.update(error=str(error), rejected=error.replies)
        except ValueError as error:
            entry.update(error=str(error))
        else:
            cards = evidence_cards(sections, catalog)
            entry.update(label=label, sections=sections, cards=cards,
                         visuals={fact.view: catalog.visuals[fact.view] for _, fact in cards if catalog.visuals.get(fact.view)})
        history.append(entry)

    for index, entry in enumerate(history):
        with st.chat_message("user"):
            st.text(entry["question"])
        with st.chat_message("assistant"):
            if "error" in entry:
                st.warning(entry["error"])
                if "rejected" in entry:
                    with st.expander("Rejected AI reply"):
                        for reply in entry["rejected"]:
                            st.code(reply, language="text")
                continue
            st.caption(entry["label"])
            for section, claims in entry["sections"].items():
                if entry["job"] == "Committee report":
                    st.write(f"**{section}**")
                for identifier, claim in claims:
                    st.write(f"{claim} [{identifier}]")
            for card_index, (identifier, fact) in enumerate(entry["cards"]):
                with st.container(border=True):
                    st.caption(f"Evidence · {identifier} · {fact.tab} / {fact.title}")
                    st.write(fact.text)
                    st.caption(view_attribution(fact.view))
                    data = entry["visuals"].get(fact.view)
                    if data:
                        with st.expander("Inline evidence"):
                            _miniature(fact.view, data, theme, f"evidence-{index}-{card_index}")
                    label = "Go to chart" if fact.view in ("visa-cases", "frontier", "projection-chart") else "Go to tab"
                    st.button(label, key=f"goto_{index}_{card_index}", type="tertiary",
                              on_click=go_to_tab, args=(fact.tab, fact.view))
