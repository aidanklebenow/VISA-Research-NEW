"""QA-only Streamlit entry point for exercising the real agent UI without API calls."""
from datetime import date
import json
from pathlib import Path
import runpy
import sys

CAPSTONE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CAPSTONE))

import studio_agent
from portfolio_agent import Evidence, run_agent

TRANSCRIPT = json.loads((CAPSTONE / "evidence/agent-smoke/purdue-transcript.json").read_text())
REPLAY = TRANSCRIPT["targeted_recheck_offline_replay"]
FIXTURES = {
    "Overview": ("get_app_state", {"tab": "Overview"},
                 "The reference case estimates 7.50% annual return and 6.80% annual volatility. "
                 "These are historical estimates for the proposed allocation."),
    "Projections": ("run_what_if", {"changes": {"withdrawal": 6000}},
                    "This comparison reruns your balance illustration with the higher withdrawal. "
                    "The original inputs stay in place."),
}


def answer(question, tab, provider, result, inputs, catalog, **kwargs):
    if tab == "Valuation":
        return {
            "claims": REPLAY["claims"], "evidence": {k: Evidence(**v) for k, v in REPLAY["evidence"].items()},
            "audit": [{"tool": "explain_number", "inputs": {"id": "valuation.wacc"},
                       "result": "Verified offline replay of recorded Purdue answer"}],
            "effects": {}, "provider": "QA replay of Purdue answer", "model": "gpt-oss:120b",
            "date": date.today().isoformat(),
        }
    tool, arguments, final = FIXTURES[tab]
    returns = iter([
        json.dumps({"tool": tool, "arguments": arguments}),
        json.dumps({"answer": [{"text": final, "evidence": ["E1"]}]}),
    ])
    reply = run_agent(question, tab, provider, result, inputs, catalog, reply=lambda *args: next(returns))
    return reply | {"provider": "QA replay with mocked provider", "model": "local fixture"}


studio_agent.available_providers = lambda: ["Purdue GenAI Studio"]
studio_agent.run_agent = answer
runpy.run_path(str(CAPSTONE / "app.py"), run_name="__main__")
