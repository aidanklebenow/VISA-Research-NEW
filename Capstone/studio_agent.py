"""Shared app and dialog UI for the portfolio agent."""
import streamlit as st

from investment_research import add_investment
from portfolio_agent import AgentGuardError, NO_KEY, available_providers, provider_model, run_agent
from studio_chat import COMMON_QUESTIONS
from studio_controls import go_to_tab
from studio_scenarios import scenario_table

QUESTIONS = {
    **{category: tuple(questions) for category, questions in COMMON_QUESTIONS.items()},
    "Getting started": ("Explain my portfolio like I'm new to investing.", "Where do I find an explanation of a number?"),
    "Adding investments": ("Research SCHD and tell me if it fits.", "Find a cheap bond ETF that might lower risk.",
                           "What would happen if we added AAPL?"),
    "Scenarios": ("What if I withdraw $6,000 a year?", "What if interest rates rise 1%?",
                  "Compare the original committee case with Cautious retiree."),
}
QUESTION_CHOICES = tuple((group, question) for group, questions in QUESTIONS.items() for question in questions)


def open_agent(tab, *, prefill=True):
    st.session_state["open_agent_context"] = tab
    st.session_state["agent_prefill"] = f"Help me understand the current case on the {tab} tab." if prefill else ""
    st.session_state.pop("agent_question_dialog", None)


def clear_agent():
    st.session_state["portfolio_agent_history"] = []


def apply_proposal(record):
    add_investment(st.session_state, record)
    st.session_state["investment_research"] = record
    go_to_tab("Add an Investment")
    st.rerun()


def show_reply(entry, key):
    with st.chat_message("user"):
        st.text(entry["question"])
    with st.chat_message("assistant"):
        if "error" in entry:
            st.warning(entry["error"])
            if entry.get("rejected"):
                with st.expander("Rejected draft"):
                    for draft in entry["rejected"]:
                        st.code(draft, language="json")
            return
        answer = entry["answer"]
        st.caption(f"{answer['provider']} · {answer['model']} · {answer['date']}")
        if answer.get("removed"):
            count = answer["removed"]
            label = "1 sentence removed — its number couldn’t be verified" if count == 1 else f"{count} sentences removed — their numbers couldn’t be verified"
            st.caption(label + " (see Rejected draft)")
        if answer.get("fallback"):
            st.caption("Verified facts from the app’s research tools.")
        if answer.get("rejected"):
            with st.expander("Rejected draft"):
                for draft in answer["rejected"]:
                    st.code(draft, language="json")
        for index, claim in enumerate(answer["claims"]):
            st.write(claim["text"])
            for evidence_index, evidence_id in enumerate(dict.fromkeys(claim["evidence"])):
                item = answer["evidence"][evidence_id]
                with st.expander(f"{evidence_id} · {item.source} · {item.date}"):
                    st.write(item.text)
                    if item.url:
                        st.link_button("Open source", item.url)
                    if item.tab:
                        st.button("Go to chart", key=f"{key}_{index}_{evidence_index}_goto",
                                  on_click=go_to_tab, args=(item.tab, item.anchor))
        st.caption("Education, not investment advice.")
        effects = answer["effects"]
        if effects.get("comparison"):
            scenario_table(effects["comparison"])
        if proposal := effects.get("proposal"):
            if st.button(f"Apply {proposal['ticker']} to the research portfolio", key=f"{key}_apply"):
                apply_proposal(proposal)
        for index, (tab, anchor) in enumerate(effects.get("navigation", [])):
            st.button(f"Go to {tab}", key=f"{key}_nav_{index}", on_click=go_to_tab, args=(tab, anchor))
        with st.expander("How I got this"):
            for step in answer["audit"]:
                st.text(f"{step['tool']} · {step['result']}")
                st.json(step["inputs"], expanded=False)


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
    question = None
    selected = st.selectbox("Agent common questions", QUESTION_CHOICES, index=None,
                            format_func=lambda pair: f"{pair[0]} · {pair[1]}",
                            key=f"agent_common_{surface}")
    if selected and st.button("Ask this question", key=f"agent_ask_common_{surface}"):
        question = selected[1]
    history = st.session_state.setdefault("portfolio_agent_history", [])
    if history:
        st.button("Clear agent history", on_click=clear_agent, key=f"agent_clear_{surface}")
    if surface == "dialog":
        with st.form("agent_dialog_question", clear_on_submit=True):
            prompt = st.text_area("Ask about this portfolio", key="agent_question_dialog",
                                  value=st.session_state.get("agent_prefill", ""), max_chars=1500)
            if st.form_submit_button("Send"):
                question = prompt
                st.session_state["agent_prefill"] = ""
    else:
        question = st.chat_input("Ask the portfolio agent", key="portfolio_agent_input", max_chars=1500) or question
    if question and question.strip():
        entry = {"question": question.strip()}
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
    for index, entry in enumerate(history):
        show_reply(entry, f"agent_{surface}_{index}")


@st.dialog("Ask AI", width="medium", position="right")
def agent_dialog(result, inputs, catalog, tab):
    show_agent(result, inputs, catalog, tab=tab, surface="dialog")
