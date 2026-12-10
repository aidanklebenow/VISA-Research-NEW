"""Compact, model-backed introductions for the studio tabs."""
from html import escape

import streamlit as st

from studio_analysis import project_balance
from studio_controls import apply_preset, go_to_tab
from studio_ui import money, share


GUIDES = {
    "Overview": ("What would the committee do today?", "Compare with the 60/40 benchmark.",
                 ("Portfolio", "benchmark"),
                 {"Allocation": "See each fund's dollar amount.", "Withdrawals": "Compare growth with cash withdrawals.",
                  "Visa verdict": "Check if Visa clears the research screen."}),
    "Valuation": ("How does Visa's price compare with its modeled value?", "See what higher rates do to Visa.",
                  ("Rates up 1%",),
                  {"DCF cases": "Compare the modeled values with the price line.",
                   "Cash flow": "Follow revenue through costs and investment.",
                   "Valuation signals": "Compare the market's implied growth with modeled growth."}),
    "Portfolio": ("How is the account invested today?", "Compare the mix with 60/40.",
                  ("Portfolio", "benchmark"),
                  {"Allocation": "See each fund's share of the account.", "Model checks": "Compare estimates with mandate limits.",
                   "Frontier": "Read risk across and return up.", "Stress tests": "See which changes break the rules."}),
    "Add an Investment": ("How could a new investment change the mix?", "Try the Visa on sale scenario.",
                          ("Visa on sale",),
                          {"Research": "Look up a fund or stock.", "With Visa": "Compare the original and trial allocations.",
                           "Correlations": "See which assets moved together.", "Ceiling": "Check when the trial slider opens."}),
    "Projections": ("How could withdrawals change the account balance?", "Open the five-year balance chart.",
                    ("Projections", "projection-chart"),
                    {"Balance chart": "The line shows the middle path. Shading shows the likely range.",
                     "Annual balances": "Follow each year's growth, withdrawal and ending balance."}),
    "Ask the AI": ("How can I check an AI answer?", "Open the guarded source review.",
                   ("Ask the AI", "ai-evidence"),
                   {"Portfolio agent": "Open a citation to check the underlying figures.",
                    "Evidence Review": "Check the quote against the supplied source."}),
    "Committee": ("What did the committee decide?", "Open the committee's seven decisions.",
                  ("Committee", "committee"),
                  {"Recommendations": "Read the investment action and the use vote.",
                   "Mandate and risks": "Check the limits and when decisions reopen."}),
    "Methods": ("Where did the numbers come from?", "Look up an unfamiliar term.",
                ("Methods", "glossary"),
                {"Sources": "Open the dated input records.", "Glossary": "Look up terms and acronyms.",
                 "Validation": "Review the tests and rerun the reference case."}),
}

ROW_ICONS = {
    "question": '<path d="M8 8a4 4 0 1 1 5 3.9c-.7.2-1 1-1 2.1m0 4h.01"/>',
    "now": '<path d="M4 17l5-5 4 3 7-8m-5 0h5v5"/>',
    "try": '<path d="M5 12h14m-6-6 6 6-6 6"/>',
}


def _row(kind, label, content):
    icon = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ROW_ICONS[kind]}</svg>')
    return (f'<div class="studio-guide-row studio-guide-{kind}"><div class="studio-guide-label">{icon}{label}</div>'
            f'<div class="studio-guide-content">{content}</div></div>')


def _snapshot(tab, result, inputs, trial):
    candidate = result["candidate"]
    fit = ([f"Return: {candidate['expected_return']:.2%}",
            f"Volatility: {candidate['volatility']:.2%}"] if candidate else [])
    ceiling = f"Visa ceiling: {result['cap']:.1%}"
    valuation = [f"Visa value: {share(result['value'])}", f"Price: {share(result['price'])}"]
    if tab == "Projections":
        if not candidate:
            return [f"Starting balance: {money(inputs['size'])}",
                    f"Annual withdrawal: {money(inputs['withdrawal'])}"], "A qualifying mix is needed to project balances."
        mix = trial if trial and trial["weights"][-1] else candidate
        year = project_balance(inputs["size"], mix["expected_return"], mix["volatility"], inputs["withdrawal"])[-1]

        def compact(value):
            return f"${value / 1_000:,.0f}K" if value >= 1_000 else money(value)

        return [f"Year 5: {money(year['Ending balance'])}",
                f"Range: {compact(year['Low'])}–{compact(year['High'])}"], (
                    f"Likely balance after five years of {money(inputs['withdrawal'])} annual withdrawals.")
    benchmark = result["benchmark"]
    benchmark_risk = f"60/40 risk: {benchmark['volatility']:.2%}"
    return {
        "Overview": ([*fit, ceiling] if candidate else [*valuation, ceiling],
                     "See the ETF estimates and Visa research limit." if candidate else "No ETF mix clears the current screen."),
        "Valuation": (valuation + [f"WACC: {result['wacc']:.2%}"], "Compare modeled value with the selected price."),
        "Portfolio": ([*fit, benchmark_risk] if candidate else [f"60/40 return: {benchmark['expected_return']:.2%}", benchmark_risk],
                      "Compare the current mix with the benchmark." if candidate else "No mix clears the current screen."),
        "Add an Investment": ([ceiling, f"Price: {share(result['price'])}"],
                              "ETF holdings fund any permitted Visa trial."),
        "Ask the AI": (valuation, "Ask about the case, then check the evidence."),
        "Committee": ([ceiling, f"Price: {share(result['price'])}"], "The decisions below use the original case."),
        "Methods": ([f"History: {inputs['history_months']} months", f"WACC: {result['wacc']:.2%}"],
                    "Trace the inputs back to dated sources."),
    }[tab]


def guide(tab, result, inputs, *, trial=None):
    from studio_agent import open_agent

    question, suggestion, action, sections = GUIDES[tab]
    chips, takeaway = _snapshot(tab, result, inputs, trial)
    chip_markup = ('<div class="studio-guide-chips">' + "".join(
        f'<strong>{escape(chip)}</strong>' for chip in chips) + '</div>') if chips else ""
    slug = tab.lower().replace(" ", "-")
    with st.container(key=f"guide-{slug}"):
        st.html(_row("question", "The question", f"<p>{escape(question)}</p>")
                + _row("now", "Right now", chip_markup + f"<p>{escape(takeaway)}</p>"))
        with st.container(key=f"guide-action-{slug}", horizontal=True, vertical_alignment="center", gap="xsmall"):
            st.html(_row("try", "Try this", f"<p>{escape(suggestion)}</p>"))
            st.button("→", key=f"guide-try-{slug}", help=suggestion,
                      on_click=apply_preset if len(action) == 1 else go_to_tab, args=action)
        with st.container(key=f"guide-tools-{slug}", horizontal=True, gap="xsmall"):
            with st.popover("How to read each section", type="tertiary"):
                st.markdown("\n".join(f"- **{section}** · {instruction}" for section, instruction in sections.items()))
            st.button("Ask about this tab", key=f"ask_{tab}", type="tertiary", on_click=open_agent, args=(tab,))
            st.button("Open glossary", key=f"glossary_link_{tab}", type="tertiary",
                      on_click=go_to_tab, args=("Methods", "glossary"))
