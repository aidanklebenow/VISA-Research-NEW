# Requirements Map

| Marker | Requirement | Code and evidence |
| --- | --- | --- |
| REQ[CAP-01] | Start and operate the Python web app from the README | [README](../README.md), `app.py`, `requirements.txt`, key-free studio captures under [UI evidence](../evidence/ui/) |
| REQ[CAP-02] | Pass corporate value into a portfolio review rule | `decision.evaluate` calls `sleeve.valuation_cap`. The price-flow, screen and contradiction tests cover the same rule. |
| REQ[CAP-03] | Refuse missing data and impossible inputs | `decision.evaluate`, missing-data and invalid-input tests |
| REQ[CAP-04] | Use AI to interpret source evidence and guard the response | `evidence_review.request_studio_review` and `validate_response`, evidence guard test and validation record |
| REQ[CAP-05] | Human-owned mandate, investment action and system-use vote | Committee Decision tab and [decision memo](decision-memo.md) |
| Locked changed-input record | Write with AI off, freeze on GitHub before running, record actual results and reconcile | Done. [Locked prediction and reconciliation](../lab/prediction.md) and [Validation record](validation-and-ai-use.md#locked-changed-input-record). |
| Cross-component test | Show the ETF veto of a favorable Visa case | [Price-flow and contradiction tests](../tests/test_capstone.py) and [integrated tests](../tests/test_v2.py) |
| Opening disclosures | Name AI and its purpose, establish ownership and educational use | [README](../README.md), [memo](decision-memo.md), [video plan](video-plan.md) and [launch-post scaffold](launch-post.md) |

## Studio pages and verification

| Page | Evidence |
| --- | --- |
| Overview | Live reference metrics and valuation-to-committee flow |
| Valuation | [Five-year rows](../studio_analysis.py), DCF bridge, sensitivity and reverse DCF |
| Portfolio | Allocations, fixed benchmark, frontier and Project 2 stress and sensitivity cases |
| Add an Investment | Proportional funding, current numerical checks and aligned correlations |
| Projections | [Five-year balance arithmetic](../studio_analysis.py) using annual historical estimates and year-end withdrawals |
| Ask the AI | Evidence guard, saved example, current facts and [model comparison](validation-and-ai-use.md#model-comparison) |
| Committee Decision | [My seven committee decisions](decision-memo.md) |
| Data & Methods | [Data card](data-card.md), as-of dates, sources and instructions |

[Regression tests](../tests/test_studio.py) check the reference numbers, pro forma and bridge ties, projection arithmetic, key-free rendering and reset. The [browser evidence](../evidence/ui/) includes both themes across all eight pages.

## Rubric evidence

| Criterion | Evidence and remaining work |
| --- | --- |
| Problem definition and decision usefulness | [Decision memo](decision-memo.md), live decision screen, Videos 1 and 3. Recordings pending. |
| Data integrity and traceability | [Data card](data-card.md), [Visa source register](../inputs/source_register.csv), [ETF provenance](../data/price-sources.json), [validation](validation-and-ai-use.md). Dated holdings pending for issuer clearance. |
| Financial soundness and judgment | [Sizing and risk](../sleeve.py), [baseline](../evidence/base-case.json), decision memo and Video 3. The memo records [mandate sources](decision-memo.md#1-mandate-visa-as-a-research-scenario-only), [approved allocation bands](decision-memo.md#4-decision-range-maintain-the-etf-bands-and-a-conditional-research-ceiling), [quarterly reversal triggers](decision-memo.md#6-reversal-trigger-a-measurable-price-threshold-and-verified-portfolio-compliance) and the [committee ask](decision-memo.md#7-committee-ask-approve-the-allocation-watchlist-and-research-scope). |
| Technical execution and usability | [README](../README.md), [app](../app.py), [executed baseline](../evidence/base-case.json) and Video 2. Video 2 recording pending. |
| Validation, sensitivity and reproducibility | [Validation record](validation-and-ai-use.md#locked-changed-input-record), [AI challenge](where-i-caught-the-ai.md), tests and sensitivity grid. Locked record done. See [Locked prediction and reconciliation](../lab/prediction.md). The validation record includes the live Purdue comparison. Videos 1 and 2 are pending. |
| Professional communication | [Memo](decision-memo.md), [launch-post outline](launch-post-draft.md), [video plan](video-plan.md) and [manifest](manifest.md). Final prose, recordings and transcripts pending. |

## Submission

| Deliverable | Location and status |
| --- | --- |
| Accessible GitHub repo, launch and environment | [README](../README.md), [dependencies](../requirements.txt), [credential template](../.env.example). Confirm grader access at submission. |
| Visible executed output | [Baseline](../evidence/base-case.json). Includes the committee action and system-use vote. |
| Decision memo | [`docs/decision-memo.md`](decision-memo.md). Contains all seven committee decisions. |
| Validation and locked record | Done. [Validation record](validation-and-ai-use.md#locked-changed-input-record) and [Locked prediction and reconciliation](../lab/prediction.md). |
| AI file, functions and evidence | [`evidence_review.py`](../evidence_review.py), `request_studio_review` and `validate_response`, [saved interaction](../evidence/ai-manual-review.json), [validation](validation-and-ai-use.md). |
| Video 1 and corrected transcript | Build with AI, ≤6:00. YouTube link and `docs/transcript-video-1.txt` pending. |
| Video 2 and corrected transcript | Technical overview, ≤10:00. YouTube link and `docs/transcript-video-2.txt` pending. |
| Video 3 and corrected transcript | Live opening and committee recommendation, ≤8:00. YouTube link and `docs/transcript-video-3.txt` pending. |
| Launch post | [`docs/launch-post.md`](launch-post.md) contains opening disclosures and headings. Article pending. |
| Fourteen-row manifest and Brightspace bundle | [Manifest](manifest.md). Freeze stable links and submit matching Markdown and transcript evidence per the assignment. |

[Capstone brief](https://github.com/CinderZhang/FIN43900-Fall2026/blob/main/projects/capstone-integrated-financial-analysis-system.md) · [Submission architecture and rubric criteria](https://github.com/CinderZhang/FIN43900-Fall2026/blob/main/PROJECT-SUBMISSION-ARCHITECTURE.md)


## V3 review

The [rebuild plan](rebuild-plan.md#rubric-evidence-map) maps each scoring criterion to the live app and evidence. Review the [Purdue smoke transcript](../evidence/agent-smoke/purdue-transcript.json) alongside the separate guarded filing example.
