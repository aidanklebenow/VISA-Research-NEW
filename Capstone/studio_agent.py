"""Shared app and dialog UI for the portfolio agent."""
from html import escape

import plotly.graph_objects as go
import streamlit as st

from investment_research import add_investment
from portfolio_agent import (
    AgentGuardError, NO_KEY, available_providers, matches_number, measurements, provider_model, run_agent,
)
from studio_chat import COMMON_QUESTIONS
from studio_controls import go_to_tab
from studio_scenarios import scenario_table
from studio_ui import PALETTES, chart

QUESTIONS = {
    **{category: tuple(questions) for category, questions in COMMON_QUESTIONS.items()},
    "Getting started": ("Explain my portfolio like I'm new to investing.", "Where do I find an explanation of a number?"),
    "Adding investments": ("Would the Schwab U.S. Dividend Equity fund (SCHD) fit my portfolio?", "Is there a low-cost bond fund that could lower my risk?",
                           "What would happen if we added Apple stock (AAPL)?"),
    "Scenarios": ("What if I withdraw $6,000 a year?", "What if interest rates rise 1%?",
                  "How would the plan change if I chose the Cautious retiree scenario?"),
}
QUESTION_CHOICES = tuple((group, question) for group, questions in QUESTIONS.items() for question in questions)


def open_agent(tab, *, prefill=True):
    st.session_state["open_agent_context"] = tab
    st.session_state["agent_question_dialog"] = (
        f"Help me understand the current case on the {tab} tab." if prefill else ""
    )


def clear_agent():
    st.session_state["portfolio_agent_history"] = []


def apply_proposal(record):
    add_investment(st.session_state, record)
    st.session_state["investment_research"] = record
    go_to_tab("Add an Investment")
    st.rerun()


def _paragraph(claims, evidence, citations=None, *, source_prefix=""):
    chips = set()
    numeric_sources = {
        citations[ref] for claim in claims for ref in claim["evidence"]
        if evidence[ref].number and any(matches_number(number.group(), evidence[ref].number, True)
                                        for number in measurements(claim["text"]))
    } if citations is not None else set()
    paragraphs = []
    for claim in claims:
        text = claim["text"]
        if citations is None:
            paragraphs.append(escape(text))
            continue
        parts, cursor = [], 0

        def cite(ref):
            canonical = citations[ref]
            if canonical in chips:
                return ""
            chips.add(canonical)
            return (f'<sup><a class="agent-citation" href="#{source_prefix}-{canonical}" '
                    f'aria-label="Source {canonical}">{canonical}</a></sup>')

        for number in measurements(text):
            parts.append(escape(text[cursor:number.start()]))
            parts.append(f'<strong class="agent-number">{escape(number.group())}</strong>')
            ref = next((ref for ref in claim["evidence"]
                        if evidence[ref].number and matches_number(number.group(), evidence[ref].number, True)), None)
            if ref:
                parts.append(cite(ref))
            cursor = number.end()
        parts.append(escape(text[cursor:]))
        parts.extend(cite(ref) for ref in claim["evidence"] if citations[ref] not in numeric_sources)
        paragraphs.append("".join(parts))
    return " ".join(paragraphs)


def _mini_chart(answer, key, theme):
    rows = answer.get("chart_data")
    selected = answer.get("chart")
    if not rows:
        return
    def display(fig, **kwargs):
        chart(fig, theme, key, show_attribution=False, **kwargs)

    palette = PALETTES[theme]
    if selected == "etf-allocation":
        weights = [(row["Fund"], float(row["Weight"].strip("%"))) for row in rows if float(row["Weight"].strip("%"))]
        fig = go.Figure(go.Bar(x=[weight for _, weight in weights], y=[fund for fund, _ in weights],
                               orientation="h", marker_color=palette["gold"]))
        fig.update_yaxes(autorange="reversed")
        display(fig, height=180, x_title="Allocation (%)", x_nonnegative=True)
    elif selected == "visa-cases":
        cases = [row for row in rows if row["Case"] != "Comparison price"]
        price = next(row["USD per share"] for row in rows if row["Case"] == "Comparison price")
        fig = go.Figure(go.Bar(x=[row["USD per share"] for row in cases],
                               y=[row["Case"] for row in cases], orientation="h", marker_color=palette["gold"]))
        fig.add_vline(x=price, line_dash="dot", line_color=palette["text"])
        display(fig, height=190, x_title="Visa value per share (USD) · dotted line is price", x_nonnegative=True)
    elif selected == "projection-chart":
        last = rows[0]["rows"][-1]
        fig = go.Figure(go.Scatter(x=[last["Low"], last["Ending balance"], last["High"]], y=[0, 0, 0],
                                   mode="lines+markers", line=dict(color=palette["gold"], width=3)))
        fig.update_yaxes(visible=False)
        display(fig, height=120, x_title="Year-five portfolio balance (USD)")
    elif selected == "visa-sensitivity":
        row = rows[len(rows) // 2]
        columns = [name for name in row if name != "WACC"]
        values = [row[name] for name in columns]
        z = [[float(value.replace("$", "").replace(",", "")) if value.startswith("$") else None for value in values]]
        fig = go.Figure(go.Heatmap(x=columns, y=[row["WACC"]], z=z, text=[values],
                                   texttemplate="%{text}", showscale=False,
                                   colorscale=[[0, palette["soft"]], [1, palette["gold"]]]))
        fig.update_xaxes(type="category")
        fig.update_yaxes(visible=False)
        display(fig, height=130, x_title=f"Terminal growth at {row['WACC']} WACC")


TOOL_LABELS = {
    "ground_question": "Checked the case facts", "get_app_state": "Checked the active case",
    "explain_number": "Checked the calculation", "glossary": "Looked up a glossary term",
    "run_what_if": "Compared a hypothetical case", "compare_scenarios": "Compared preset scenarios",
    "research_ticker": "Looked up the investment", "screen_funds": "Screened eligible funds",
    "calculate": "Checked the arithmetic", "sec_filing_facts": "Checked filing figures",
}


def show_reply(entry, key, theme):
    with st.chat_message("user"):
        st.html(f'<div class="agent-user-bubble">{escape(entry["question"])}</div>')
    with st.chat_message("assistant"):
        if "error" in entry:
            st.html('<div class="agent-answer"><h4>Quick answer</h4><p>I don’t have enough verified evidence to answer that question. Try a common question about the active portfolio or valuation.</p></div>')
            with st.expander("Sources (0)"):
                st.caption(entry["error"])
            st.caption("Education, not investment advice.")
            return
        answer = entry["answer"]
        evidence = answer["evidence"]
        simple = answer.get("answer_simple", answer["claims"][:2])
        detail = answer.get("answer_detail", answer["claims"][2:8])
        refs = dict.fromkeys(ref for claim in detail + simple for ref in claim["evidence"])
        sources, citations = {}, {}
        for ref in refs:
            item = evidence[ref]
            source = (item.source, item.date, item.url)
            citations[ref] = sources.setdefault(source, len(sources) + 1)
        provenance = ("<small class='agent-provenance'>Checked against the app's numbers</small>"
                      if answer.get("fallback") else "")
        st.html(f'<div class="agent-answer"><h4>Quick answer</h4>{provenance}<p>{_paragraph(simple, evidence)}</p></div>')
        detail_text = (_paragraph(detail, evidence, citations, source_prefix=key)
                       if detail else "No additional detail cleared the evidence check.")
        st.html(f'<div class="agent-detail"><h4>The details</h4><p>{detail_text}</p></div>')
        _mini_chart(answer, f"{key}_mini", theme)
        with st.expander(f"Sources ({len(sources)})"):
            for (source, date, _), number in sources.items():
                ref = next(ref for ref, index in citations.items() if index == number)
                item = evidence[ref]
                with st.container(horizontal=True, vertical_alignment="center", gap="xsmall"):
                    st.html(f'<small class="agent-source" tabindex="-1" id="{key}-{number}">{number} · {escape(source)} · {escape(date)}</small>')
                    if item.tab and st.button("Go to chart", key=f"{key}_{ref}_goto", type="tertiary"):
                        go_to_tab(item.tab, item.anchor)
                        st.rerun()
            for label in dict.fromkeys(TOOL_LABELS.get(step["tool"], "Checked supporting evidence")
                                       for step in answer["audit"]):
                st.caption(label)
            if answer.get("removed"):
                st.caption("Some sentences were omitted because their evidence could not be verified.")
            if answer.get("guard_note"):
                st.caption(answer["guard_note"])
            effects = answer["effects"]
            if effects.get("comparison"):
                scenario_table(effects["comparison"])
            if proposal := effects.get("proposal"):
                if st.button(f"Apply {proposal['ticker']} to the research portfolio", key=f"{key}_apply"):
                    apply_proposal(proposal)
            for index, (tab, anchor) in enumerate(effects.get("navigation", [])):
                if st.button(f"Go to {tab}", key=f"{key}_nav_{index}"):
                    go_to_tab(tab, anchor)
                    st.rerun()
        st.caption(f"{answer['provider']} · {answer['model']} · {answer['date']}")
        st.caption("Education, not investment advice.")


CITATION_NAVIGATION = """
<script>
if (!window.portfolioCitationNavigation) {
    window.portfolioCitationNavigation = true;
    document.addEventListener("click", event => {
        const citation = event.target.closest("a.agent-citation");
        if (!citation) return;
        const reply = citation.closest('[data-testid="stChatMessage"]');
        const id = citation.getAttribute("href").slice(1);
        const source = reply?.querySelector("#" + CSS.escape(id));
        if (!source) return;
        const disclosure = source.closest("details");
        event.preventDefault();
        if (disclosure && !disclosure.open) disclosure.querySelector("summary")?.click();
        requestAnimationFrame(() => {
            source.focus({preventScroll: true});
            source.scrollIntoView({block: "nearest"});
        });
    }, true);
}
</script>
"""


def show_agent(result, inputs, catalog, *, tab, surface):
    st.caption(f"Current context · {tab}")
    options = available_providers()
    if not options:
        st.html(f'<p class="agent-key-notice">{NO_KEY}</p>')
        return
    if len(options) == 1:
        provider = options[0]
        st.caption(f"Provider: {provider} · {provider_model(provider)}")
    else:
        provider = st.selectbox("Agent provider", options, key=f"agent_provider_{surface}")
        st.caption(f"Model · {provider_model(provider)}")
    st.html(CITATION_NAVIGATION, unsafe_allow_javascript=True)
    question = None
    selected = st.selectbox("Commonly Asked Portfolio Questions", QUESTION_CHOICES, index=None,
                            format_func=lambda pair: f"{pair[0]} · {pair[1]}",
                            key=f"agent_common_{surface}")
    if st.button("Ask this question", key=f"agent_ask_common_{surface}", disabled=selected is None):
        question = selected[1]
    history = st.session_state.setdefault("portfolio_agent_history", [])
    st.button("Clear agent history", on_click=clear_agent, key=f"agent_clear_{surface}", disabled=not history)
    if surface == "dialog":
        with st.form("agent_dialog_question", clear_on_submit=True):
            prompt = st.text_area("Or ask your own question", key="agent_question_dialog", max_chars=1500)
            if st.form_submit_button("Send"):
                question = prompt
    else:
        question = st.chat_input("Or ask your own question", key="portfolio_agent_input", max_chars=1500) or question
    responses = st.empty()
    if question and question.strip():
        responses.empty()
        entry = {"question": question.strip()}
        normalized = entry["question"].casefold().strip("?.! ")
        history[:] = [item for item in history
                      if item["question"].casefold().strip("?.! ") != normalized]
        previous = [{"question": item["question"], "answer": item.get("answer", {}).get("claims", [])}
                    for item in history[-4:]]
        try:
            with st.spinner("Checking the portfolio and its evidence"):
                entry["answer"] = run_agent(entry["question"], tab, provider, result, inputs, catalog, prior=previous)
        except AgentGuardError as error:
            entry.update(error=str(error), rejected=error.rejected)
        except ValueError as error:
            entry["error"] = str(error)
        history.append(entry)
    if history:
        with responses.container():
            for index, entry in enumerate(history):
                show_reply(entry, f"agent_{surface}_{index}", inputs.get("theme", "Dark"))


@st.dialog("Ask AI", width="medium", position="right")
def agent_dialog(result, inputs, catalog, tab):
    show_agent(result, inputs, catalog, tab=tab, surface="dialog")
