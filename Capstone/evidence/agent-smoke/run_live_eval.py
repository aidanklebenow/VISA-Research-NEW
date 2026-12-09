"""Run the published question bank against Purdue, with paced requests."""
from datetime import date
from pathlib import Path
import sys
from time import monotonic, sleep

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from decision import evaluate
from portfolio_agent import provider_model, request_reply, run_agent
from sleeve import aligned_estimates, allocation
from studio_ai import analyst_facts
from studio_catalog import build_catalog

QUESTIONS = (
    ("Overview", "Explain my portfolio like I'm new to investing", ("sgov", "vti")),
    ("Valuation", "Why is the Visa ceiling 0%?", ("visa", "ceiling", "price")),
    ("Committee", "What price would make Visa worth reviewing?", ("$267", "below")),
    ("Projections", "What if I withdraw $6,000 a year?", ("$6,000", "lower", "upper")),
    ("Valuation", "What if interest rates rise 1%?", ("visa", "$226.91")),
    ("Portfolio", "How does my portfolio compare to 60/40?", ("60/40", "portfolio", "volatility")),
    ("Committee", "What are the biggest risks?", ("uncertainty", "cushion", "look-through")),
    ("Valuation", "What does WACC mean and how does it affect Visa's value?", ("wacc", "cash", "lower")),
    ("Portfolio", "Why is so much in SGOV?", ("sgov", "reserve")),
    ("Add an Investment", "Research SCHD and tell me if it fits", ("schd", "eligible")),
    ("Portfolio", "Find a cheap bond ETF that lowers risk", ("volatility", "etf")),
    ("Committee", "What would change the committee's decision?", ("valuation", "mandate", "holdings")),
)


def main():
    provider = "Purdue GenAI Studio"
    model = provider_model(provider)
    last_call, calls = 0., 0

    def paced(*args):
        nonlocal last_call, calls
        sleep(max(0., last_call + 4.1 - monotonic()))
        last_call = monotonic()
        calls += 1
        return request_reply(*args)

    result = evaluate()
    inputs = dict(size=100000., withdrawal=4000., discount=0., maximum=0., target=7.5, reserve=10.,
                  price=402.61, volatility_limit=10., history_months=60, overrides={}, fund_limits=None,
                  scenario="Original committee case")
    aligned = aligned_estimates()
    mix = allocation(result["candidate"]["weights"], 0, aligned)
    memo = (ROOT / "docs/decision-memo.md").read_text()
    section = memo.split("## Committee Decision\n", 1)[1].split("\n## Model Evidence", 1)[0]
    decisions = [entry.strip().split("\n\n", 1) for entry in section.split("### ")[1:]]
    catalog = build_catalog(result, inputs, mix, aligned, decisions, analyst_facts(result, inputs, mix), before=mix)
    results = []
    for tab, question, expected in QUESTIONS:
        lines = [f"## {question}"]
        live = passed = False
        try:
            answer = run_agent(question, tab, provider, result, inputs, catalog, reply=paced)
        except ValueError as error:
            lines.append(str(error))
        else:
            claims = answer["claims"]
            joined = " ".join(claim["text"] for claim in claims).casefold().replace("‑", "-").replace("–", "-")
            missing = [term for term in expected if term not in joined]
            passed = bool(claims) and not missing and all(claim["evidence"] for claim in claims)
            live = passed and not answer["fallback"]
            lines += [f"- {claim['text']} [{', '.join(claim['evidence'])}]" for claim in claims]
            lines += ["", "### Cited evidence"]
            for ref in dict.fromkeys(ref for claim in claims for ref in claim["evidence"]):
                item = answer["evidence"][ref]
                lines.append(f"- {ref} · {item.text} ({item.source}, {item.date})")
            lines += ["", "### Tool steps"]
            lines += [f"- {step['tool']} · {step['result']}" for step in answer["audit"]]
            if missing:
                lines += ["", "Missing expected coverage · " + ", ".join(missing)]
            if answer["fallback"]:
                lines += ["", "The answer was rendered from verified local evidence after provider repair failed."]
        lines.insert(1, f"\n{'PASS' if passed else 'FAIL'} · {'provider answer' if live else 'fallback or failed'}\n")
        results.append((passed, live, "\n".join(lines)))
        print(f"{len(results)}/12 · {'PASS' if passed else 'FAIL'} · {'provider' if live else 'fallback or failed'}", flush=True)
        header = (f"# Purdue live agent evaluation\n\n{date.today().isoformat()} · {model}\n\n"
                  f"User-visible score **{sum(row[0] for row in results)}/12**. "
                  f"Verified provider answers **{sum(row[1] for row in results)}/12**. Requests sent **{calls}**.\n\n")
        (ROOT / "evidence/agent-live-eval.md").write_text(header + "\n\n".join(row[2] for row in results) + "\n")


if __name__ == "__main__":
    main()
