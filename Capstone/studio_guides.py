"""Plain-language introductions for the studio tabs."""
import streamlit as st

from studio_analysis import project_balance
from studio_controls import go_to_tab
from studio_ui import money, share


GUIDES = {
    "Overview": (
        "What would the committee do with this account today?",
        {"Allocation in dollars": "See how much of the account goes into each fund.",
         "Annual return and withdrawal": "Compare the illustrated gain with the scheduled cash payment.",
         "Visa verdict": "See whether the current price clears the research screen.",
         "How this app works": "Follow the steps from price and cash flows to the portfolio decision."},
        "Change the account size and see how the dollars move with the same allocation.",
    ),
    "Valuation": (
        "What might one Visa share be worth, and what is the comparison price assuming?",
        {"DCF cases": "Compare the four modeled values with the dotted price line.",
         "Operating pro forma": "Follow revenue through costs, investment and annual cash flow.",
         "Enterprise-to-equity bridge": "See which assets and claims move the business value to shareholder value.",
         "Terminal value": "See how the model values cash flow after the explicit forecast.",
         "Valuation signals and reverse DCF": "Compare the market-implied sales growth with the model's own growth.",
         "Financing assumptions and WACC × terminal growth": "See how financing inputs and long-run expectations change fair value."},
        "Raise the WACC shift by one percentage point and watch the base value and research ceiling.",
    ),
    "Portfolio": (
        "How would the account be invested under the current return and risk rules?",
        {"Allocation donut and table": "Each slice and row shows a fund's share of the account.",
         "ETF model checks": "Compare each estimate with the mandate's limit.",
         "60/40 comparison": "Compare the candidate against a fixed stock and Treasury mix.",
         "Efficient frontier": "Read risk left to right and estimated return bottom to top.",
         "Project 2 stresses and sensitivity grid": "Find which assumptions turn a passing screen into a stop."},
        "Raise the Treasury bill minimum and watch what happens to estimated return and risk.",
    ),
    "Add an Investment": (
        "How would an additional fund or stock change the account?",
        {"Fund or stock research": "Look up a profile, historical results and how the asset moved with each existing fund.",
         "ETF-only and With Visa": "Compare dollar allocations after funding Visa proportionally from the ETFs.",
         "Risk and return along the sleeve": "See how the two estimates move as the trial weight rises.",
         "Return correlations": "Higher values mean the assets moved more closely together in the same history.",
         "Valuation ceiling": "Read the conditions the trial must clear before the slider becomes available."},
        "Use the $165 preview and compare the trial allocation with the ETF-only mix.",
    ),
    "Projections": (
        "How could the account balance change while paying annual withdrawals?",
        {"Balance chart": "The line shows the central illustration and the shaded band shows an assumed range.",
         "Year-by-year balances": "Read each row from starting balance through gains and withdrawals to ending balance."},
        "Raise the annual withdrawal to $6,000 and compare the ending balance and lower range.",
    ),
    "Ask the AI": (
        "How can I check an explanation against the model and its evidence?",
        {"Ask the Analyst": "Open the evidence for an answer to see the figures it uses.",
         "Evidence Review": "Check whether the AI quoted the supplied public excerpt accurately."},
        "Ask why the Visa ceiling is zero and open the evidence for the answer.",
    ),
    "Committee": (
        "What action did the committee recommend, and what would reopen the decision?",
        {"Investment action and system-use vote": "Read the two recommendations first.",
         "Mandate, decision range, risks, reversal and evidence": "Open the remaining decisions for the conditions and supporting judgment."},
        "Try the $165 Visa preview and compare the case with the conditions in decision 4.",
    ),
    "Methods": (
        "Where did the model inputs come from, and how can I check the work?",
        {"Sources": "Open the dated record for an input or market observation.",
         "Glossary": "Search for a term or acronym used in the app.",
         "Assumptions and limits": "See which conditions the model can verify.",
         "Validation and reproduction": "Inspect the test record and reproduce the published run."},
        "Find the locked risk-free-rate example and compare it with a WACC shift in Valuation.",
    ),
}


def guide(tab, result, inputs, *, trial=None):
    from studio_agent import open_agent
    question, sections, suggestion = GUIDES[tab]
    candidate = result["candidate"]
    mix = trial if trial and trial["weights"][-1] else candidate
    base, price = share(result["value"]), share(result["price"])
    ceiling = f"{result['cap']:.2%}"
    fit = (f"The current ETF mix estimates {candidate['expected_return']:.2%} return "
           f"and {candidate['volatility']:.2%} volatility.") if candidate else "No ETF mix clears the current return target and fund limits."
    verdict = f"The Visa model estimates {base} against a {price} comparison price, with a {ceiling} research ceiling."
    if candidate:
        year = project_balance(inputs["size"], mix["expected_return"], mix["volatility"], inputs["withdrawal"])[-1]
        outlook = (f"The year-five central illustration ends at {money(year['Ending balance'])}. "
                   f"Its illustrative range is {money(year['Low'])} to {money(year['High'])}.")
    else:
        outlook = "The current case has no eligible allocation. The balance illustration needs a candidate mix."
    current = {
        "Overview": f"{fit} {verdict}",
        "Valuation": f"{verdict} Cash flows after the explicit forecast account for {result['visa']['valuation']['terminal_share']:.1%} of the modeled business value.",
        "Portfolio": f"{fit} The fixed benchmark estimates {result['benchmark']['volatility']:.2%} volatility on the selected history.",
        "Add an Investment": f"{verdict} The trial is funded from the ETF holdings if the screen permits it.",
        "Projections": outlook,
        "Ask the AI": f"{fit} The comparison price supplied to the model is {price}.",
        "Committee": f"{verdict} The decisions below describe the original committee case.",
        "Methods": f"The portfolio uses {inputs['history_months']} monthly returns. The current Visa valuation uses a {result['wacc']:.2%} discount rate.",
    }[tab]
    with st.container(border=True):
        st.markdown(f"**What this tab shows**  \n{question}\n\n"
                    f"**What this means for the portfolio right now**  \n{current}\n\n"
                    f"**Try this**  \n{suggestion}")
        with st.expander("How to read each section"):
            st.markdown("\n".join(f"- **{section}** · {instruction}" for section, instruction in sections.items()))
        ask, glossary = st.columns([1, 5])
        ask.button("Ask about this tab", key=f"ask_{tab}", on_click=open_agent, args=(tab,))
        if tab != "Methods":
            glossary.button("Open glossary", key=f"glossary_link_{tab}",
                            on_click=go_to_tab, args=("Methods", "glossary"))
