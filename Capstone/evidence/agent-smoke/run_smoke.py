"""Run the seven Purdue agent smoke questions with an aggregate request cap."""
from dataclasses import asdict
import json
from pathlib import Path
import sys

CAPSTONE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CAPSTONE))

from decision import evaluate
from portfolio_agent import AgentGuardError, request_reply, run_agent
from sleeve import aligned_estimates, allocation
from studio_ai import analyst_facts
from studio_catalog import build_catalog

QUESTIONS = (
    ("Overview", "Explain my portfolio like I'm new to investing"),
    ("Valuation", "Why is Visa at 0%?"),
    ("Projections", "What if I withdraw $6,000 a year?"),
    ("Valuation", "What if interest rates rise 1%?"),
    ("Add an Investment", "Research SCHD and tell me if it fits"),
    ("Portfolio", "Find a cheap bond ETF that lowers risk"),
    ("Valuation", "What does WACC mean and how does it affect Visa's value?"),
)


def main():
    calls = 0

    def call(provider, model, messages):
        nonlocal calls
        if calls >= 15:
            raise ValueError("Configured smoke request limit reached.")
        calls += 1
        return request_reply(provider, model, messages)

    result = evaluate()
    inputs = dict(size=100000., withdrawal=4000., discount=0., maximum=0., target=7.5, reserve=10.,
                  price=402.61, volatility_limit=10., history_months=60, overrides={}, fund_limits=None,
                  scenario="Original committee case")
    aligned = aligned_estimates()
    mix = allocation(result["candidate"]["weights"], 0, aligned)
    text = (CAPSTONE / "docs/decision-memo.md").read_text()
    section = text.split("## Committee Decision\n", 1)[1].split("\n## Model Evidence", 1)[0]
    decisions = [entry.strip().split("\n\n", 1) for entry in section.split("### ")[1:]]
    catalog = build_catalog(result, inputs, mix, aligned, decisions, analyst_facts(result, inputs, mix), before=mix)
    entries = []
    for tab, question in QUESTIONS:
        row = {"tab": tab, "question": question}
        try:
            reply = run_agent(question + " Use one best tool, then answer.",
                              tab, "Purdue GenAI Studio", result, inputs, catalog, reply=call, max_steps=2)
        except AgentGuardError as error:
            row.update(error=str(error), rejected=error.rejected)
        except ValueError as error:
            row.update(error=str(error))
        else:
            refs = {ref for claim in reply["claims"] for ref in claim["evidence"]}
            row.update({key: reply[key] for key in ("provider", "model", "date", "claims", "audit")})
            row["evidence"] = {ref: asdict(reply["evidence"][ref]) for ref in refs}
        entries.append(row)
        print(tab, "guarded answer" if "claims" in row else row["error"], flush=True)
        (Path(__file__).with_name("purdue-transcript.json")).write_text(
            json.dumps({"requests": calls, "questions": entries}, indent=2) + "\n"
        )


if __name__ == "__main__":
    main()
