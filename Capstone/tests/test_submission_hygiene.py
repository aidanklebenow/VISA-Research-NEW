import json
import re
import sys
import unittest
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from allocation_bands import APPROVED_BANDS, band_check, shortfall_status
from decision import evaluate
from model import OPEN_MANDATE_LIMITATION

DISCLOSURE = (
    "I used OpenAI Codex to build and test the software, Claude to plan, review and "
    "independently check my numbers, and Purdue GenAI Studio (gpt-oss:120b) inside the "
    "app for source review. The analysis and the decisions are mine. This is education, "
    "not investment advice."
)
MANIFEST = ROOT / "docs" / "manifest.md"
VALIDATION = ROOT / "docs" / "validation-and-ai-use.md"
THIRD_PERSON = re.compile(r"\b(?:Aidan|Klebenow|the student|his decisions)\b", re.I)
COMPANY = r"Visa|Mastercard|Apple|Microsoft|Nvidia|Alphabet|Amazon|Meta|Tesla|Broadcom"
EXPOSURE = re.compile(
    rf"(?i)(?=.*\b(?:{COMPANY})\b)(?=.*\d(?:\.\d+)?\s*%)(?=.*\b(?:exposure|holdings|look-through)\b)"
)
SOURCE_LINK = re.compile(r"\]\([^)]*\)|https?://\S+")


def reviewed_files():
    return [ROOT / "README.md", *ROOT.glob("docs/*.md"), *ROOT.glob("*.py"),
            *ROOT.glob("src/**/*.py")]


def normalize(line):
    line = re.sub(r"https?://[^\s)]+|`[^`]+`|/Users/[^\n`]+", "", line)
    line = re.sub(r"\[(?:TIME — )?AIDAN TO (?:WRITE|CONFIRM|ADD)[^]]*\]", "", line)
    return line.replace("Built by Aidan Klebenow · Purdue University · FIN 43900 Capstone", "")


class SubmissionHygieneTests(unittest.TestCase):
    def test_first_person_and_exposed_models(self):
        for path in reviewed_files():
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if re.match(r"^\s*author\s*[:=]", line, re.I):
                    continue
                # The supplied email and reply preserve both names verbatim.
                quoted_email_name = path == ROOT / "docs" / "edition-a-status.md" and line in {
                    "Aidan Klebenow", "Aidan,"
                }
                with self.subTest(file=path.name, line=number):
                    if not quoted_email_name:
                        wording = normalize(line)
                        if path == ROOT / "docs" / "pre-recording-audit.md":
                            wording = re.sub(r"\| NEEDS AIDAN \|$|^\*\*NEEDS AIDAN:\*\*", "", wording)
                        if path == ROOT / "docs" / "transcript-notes.md":
                            # A caption glossary lists names without referring to the author in third person.
                            wording = wording.replace("mishearings of names and terms (Klebenow,", "mishearings of names and terms (")
                        self.assertIsNone(THIRD_PERSON.search(wording))
                    self.assertIsNone(re.search(r"model\s+(?:unrecorded|not captured)", line, re.I))

    def test_disclosure_opens_submission_documents(self):
        for path in (ROOT / "README.md", ROOT / "docs" / "decision-memo.md", VALIDATION):
            with self.subTest(file=path.name):
                self.assertEqual(path.read_text(encoding="utf-8").splitlines()[0], DISCLOSURE)
        opening = (ROOT / "docs" / "launch-post.md").read_text(encoding="utf-8").splitlines()[0]
        self.assertRegex(
            opening,
            r"^I used OpenAI Codex to build and test the software, Claude to plan, review and "
            r"independently check my numbers(?: and revise my draft of this post)?, and "
            r"Purdue GenAI Studio \(gpt-oss:120b\) inside the app for source review\. "
            r"The analysis and the decisions are mine\. This is education, not investment advice\.$",
        )

    def test_frozen_manifest_uses_commit_links(self):
        text = MANIFEST.read_text(encoding="utf-8")
        if "## Frozen-file checklist" not in text:
            self.assertIn("Access confirmation", text)
            return
        for url in re.findall(r"https://github\.com/[^\s)]+", text):
            parts = urlsplit(url).path.strip("/").split("/")
            if len(parts) >= 4 and parts[2] in {"blob", "tree"}:
                self.assertRegex(parts[3], r"^[0-9a-f]{40}$")

    def test_company_exposure_claims_include_sources(self):
        for path in reviewed_files():
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                for phrase in re.split(r"(?<=[.!?])\s+|[·|]", line):
                    phrase = re.sub(r"(?i)verify the \d+(?:\.\d+)?% single-issuer cap", "", phrase)
                    if not EXPOSURE.search(phrase):
                        continue
                    # Qualitative limitations and portfolio/Visa sizing rules do not
                    # assert the numerical weight of a company within a fund.
                    if not re.search(r"(?i)(?:\d(?:\.\d+)?\s*%\s+(?:of|in|exposure)|(?:exposure|holdings).{0,26}\d(?:\.\d+)?\s*%)", phrase):
                        continue
                    if re.search(r"(?i)\b(?:stay|remain)s? (?:below|within|under) (?:the )?\d+(?:\.\d+)?%", phrase):
                        continue
                    with self.subTest(file=path.name, line=number):
                        self.assertTrue(SOURCE_LINK.search(line), "Add the dated fund source")

    def test_validation_sections(self):
        text = VALIDATION.read_text(encoding="utf-8")
        for title in ("AI tools, models and dates", "Key prompts I gave the AI",
                      "Two independent AI systems compared",
                      "My reflection: what the AI did well and where it struggled"):
            self.assertIn(f"\n## {title}\n", text)

    def test_reference_band_and_verdict_evidence(self):
        result = evaluate()
        self.assertEqual(result["candidate"]["model_verdict"], "PASS")
        self.assertEqual(result["candidate"]["full_mandate_verdict"], OPEN_MANDATE_LIMITATION)
        inside, passed, ranges, cushion, max_sgov = band_check(result["estimates"])
        self.assertEqual((inside, passed, max_sgov), (85, 11, .55))
        self.assertEqual(ranges, {"SGOV": (.50, .55), "VTI": (.30, .45), "VXUS": (0, .15),
                                  "IEF": (0, .05), "LQD": (0, .05)})
        self.assertEqual(band_check(result["estimates"], APPROVED_BANDS),
                         (26, 11, ranges, cushion, max_sgov))
        self.assertAlmostEqual(cushion, .133298, places=6)
        self.assertEqual(shortfall_status(.0749), "Below")
        self.assertEqual(shortfall_status(.0775), "Within 25 bp")
        self.assertEqual(shortfall_status(.0776), "Above")

    def test_analyst_portfolio_renders_band_table(self):
        from streamlit.testing.v1 import AppTest

        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        app.radio(key="detail_level").set_value("Analyst view").run()
        self.assertFalse(app.exception)
        self.assertTrue(any(item.value == "Allocation band check" for item in app.subheader))
        rendered = {item.value for item in app.markdown}
        self.assertIn("Prior bands · 85 inside · 11 pass", rendered)
        self.assertIn("Approved narrowed bands · 26 inside · 11 pass · 15 fail", rendered)

    def test_committee_evidence_uses_revised_memo_verbatim(self):
        from studio_ai import analyst_facts, read_committee_decisions
        from studio_catalog import build_catalog

        decisions = read_committee_decisions()
        by_number = {heading.split(".", 1)[0]: text for heading, text in decisions}
        saved = json.loads((ROOT / "evidence" / "base-case.json").read_text())["updated_decisions"]
        self.assertEqual(saved, {number: by_number[number] for number in ("1", "4", "6", "7")})

        inputs = {"discount": 0., "maximum": 0., "target": 7.5, "volatility_limit": 10.,
                  "reserve": 10., "size": 100_000., "withdrawal": 4_000., "history_months": 60, "fund_limits": None}
        result = evaluate()
        facts = analyst_facts(result, inputs, None, decisions)
        catalog = build_catalog(result, inputs, None, None, decisions, facts)
        for number, text in saved.items():
            self.assertEqual(catalog.facts[f"committee.{number}"].text, text)
        self.assertEqual(facts["committee.action"], saved["7"])
        self.assertTrue(saved["6"].endswith(facts["committee.reversal"]))
        revised_trigger = "Visa trading at or below $267 reopens research; portfolio volatility rising above 10% triggers trimming equity exposure within the narrowed Decision 4 bands (shifting toward IEF/LQD up to 5% or SGOV up to its 55% ceiling) and escalating a mandate review to the committee if no compliant mix holds volatility ≤10% and return ≥7.5%, while SGOV falling below 10% triggers an immediate rebalance to restore the mandate's cash reserve floor."
        self.assertTrue(facts["committee.reversal"].startswith(revised_trigger + " "))
        for path in (ROOT / "README.md", ROOT / "docs" / "video-plan.md"):
            self.assertIn(revised_trigger, path.read_text(encoding="utf-8"))
