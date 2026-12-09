"""Read validation evidence without running the locked prediction."""
import json
from pathlib import Path
import re

import streamlit as st

from studio_sources import CAPSTONE

ROOT = Path(__file__).resolve().parent


def read_test_results(path):
    try:
        evidence = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(evidence, dict):
            return None
        if any(type(evidence.get(name)) is not int or evidence[name] < 0
               for name in ("passed", "total")):
            return None
        if evidence["passed"] > evidence["total"] or not isinstance(evidence.get("run_date"), str):
            return None
        return evidence
    except (OSError, ValueError):
        return None


def locked_record_present(text):
    before, separator, after = text.partition("## After Running With AI Off")
    if not separator or not re.search(r"Pre-run GitHub commit:[ \t\n]+\S", before):
        return False
    sections = re.split(r"Execution evidence:|Actual results and decision effect:|Reconciliation:", after)
    return len(sections) == 4 and bool(sections[1].strip() and sections[2].strip())


def show_validation(root=ROOT):
    st.subheader("Validation", anchor="validation")
    evidence = read_test_results(root / "evidence" / "test-results.json")
    if evidence:
        st.write(f"**{evidence['passed']} of {evidence['total']} tests passed** · Run date: {evidence['run_date']}")
    else:
        st.caption("No generated test run is recorded yet.")
    if evidence and (independent := evidence.get("independent_recalculation")):
        st.write(f"**Independent recalculation:** {independent['passed']} of {independent['total']} tests passed.")
        st.markdown(f"[Hand-written recalculation]({CAPSTONE}tests/test_independent_recalc.py)")
    st.markdown(f"[Generated test results]({CAPSTONE}evidence/test-results.json)")
    st.write("**Cross-component test:** A favorable Visa valuation cannot override a failed ETF screen. The test raises the ETF return hurdle above feasible returns and confirms that the Visa ceiling closes.")
    st.markdown(f"[Cross-component test]({CAPSTONE}tests/test_capstone.py)")
    st.write("**Guard demo:** The saved review shows the source excerpt, exact-quote check, and why a cash timing claim needed more evidence.")
    st.markdown(f"[Saved evidence example]({CAPSTONE}evidence/ai-manual-review.json)")

    prediction = root / "lab" / "prediction.md"
    try:
        recorded = locked_record_present(prediction.read_text(encoding="utf-8"))
    except OSError:
        recorded = False
    label = ("Locked changed-input prediction — record available in lab/prediction.md" if recorded else
             "Locked changed-input prediction — recorded in lab/prediction.md after the locked run")
    st.markdown(f"[{label}]({CAPSTONE}lab/prediction.md)")
