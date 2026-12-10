# Capstone pre-recording audit

## Say these numbers

> Start with **Reset to Original Inputs**. For the original case, the comparison price is **$402.61** and the direct Visa research ceiling is **0.0%**. The base case is **$267.46 per Visa share**. Keep a direct WACC shift separate from the locked risk-free-rate test.

| Say on camera | Where to show it |
| --- | --- |
| Visa **$267.46 base**, **$179.08 low**, **$374.73 high**, **$128.79 downside**. Comparison price **$402.61**. | **Valuation** → valuation cases and football field. |
| **8.74% WACC**, **76.1%** of enterprise value from terminal present value, **19.50%** implied annual net-revenue growth. | **Analyst view → Valuation** → WACC card, Valuation signals and Reverse DCF. |
| **0.0%** Visa ceiling. **$267 or below** reopens research under the committee's rule. | **Overview** → Visa ceiling. **Committee** → Decision 6. |
| **55% SGOV / 30% VTI / 15% VXUS**, **7.50%** historical estimated return, **6.80%** historical estimated volatility. Policy screens are **7.50%** return, **10%** volatility and **10%** Treasury-bill reserve. | **Overview** → reference figures and allocation dollars. **Portfolio** → allocation and mandate checks. |
| **60% VTI / 40% IEF**, **7.17%** estimated return and **11.51%** estimated volatility. | **Portfolio** → 60/40 comparison. |
| Prior bands **85 inside / 11 pass**. Approved bands **26 inside / 11 pass / 15 fail**. Cushion **+0.133 bp**. | **Analyst view → Portfolio** → Allocation band check and Return shortfall monitor. |
| **$226.69** after a direct **+1 percentage-point WACC shift**. **$258.01** after adding **+3 percentage points of revenue growth while keeping that WACC shift**. Revenue growth alone gives **$304.81**. | Sidebar → **Visa Valuation** → **WACC shift (%)** and then **Revenue growth shift (%)**. Read the base value in **Overview**. Reset afterward. |
| Locked risk-free input **5.09% → 6.09%**. Actual **$226.91** per share and **9.73%** WACC. | **Methods** → Locked Changed-Input Record link. Use the actual result in the record, not the pre-run prediction. |
| At **$250,000**, holdings are **$137,500 SGOV / $75,000 VTI / $37,500 VXUS**. A **60%** SGOV minimum leaves no qualifying mix. | Sidebar → **Client & Mandate** → Portfolio size, then **Portfolio**. Reset before testing **Portfolio → SGOV minimum (%)** in the sidebar. |

## Requirements and rubric

Reviewed both the course-spec checkout at `bb73c5f` and the public GitHub copy. The public copy updates the Purdue API guide link. The requirements otherwise match. The supplied Brightspace rubric provides the exact criteria, descriptors and tier thresholds. [Rubric self-check](rubric-self-check.md) records the Decision-ready wording and links to the evidence. This audit makes no scoring claim. [Capstone brief](https://github.com/CinderZhang/FIN43900-Fall2026/blob/main/projects/capstone-integrated-financial-analysis-system.md) · [Student checklist](https://github.com/CinderZhang/FIN43900-Fall2026/blob/main/projects/major-project-student-checklist.md) · [Submission architecture](https://github.com/CinderZhang/FIN43900-Fall2026/blob/main/PROJECT-SUBMISSION-ARCHITECTURE.md)

| Required deliverable or criterion | Course wording | Where to check | Status |
| --- | --- | --- | --- |
| Decision, user, mandate and five-year horizon | “one committee decision” | [README mandate](../README.md#mandate-background), [memo](decision-memo.md#mandate-background), Overview. | PASS |
| P1 and P2 reuse and a shared input | “Reuse and repair” and “Do not build a new third system from scratch.” | [README](../README.md#built-on), [requirements map](requirements-map.md), [decision integration](../decision.py). Existing Visa value and comparison price enter the portfolio's direct-research ceiling. | PASS |
| Runnable Python web app, dependency file, Mac and Windows | “A Python web app a stranger starts from your README” | [Mac and Windows start](../README.md#start-the-app), [app](../app.py), [requirements](../requirements.txt), [PowerShell launcher](../run_app.ps1). | PASS |
| Dated sources, data card, licensing, revisions and privacy | “sources/as-of boundary” (checklist) | [Data card](data-card.md#licensing-revisions-and-privacy), [source register](../inputs/source_register.csv), Methods. | PASS |
| Visa DCF, scenarios, reverse DCF and sensitivity | “corporate component (valuation, operating drivers, credit or downside)” | Analyst Valuation. The summary table above gives the exact click path. | PASS |
| ETF mandate, 60/40, bands and withdrawal illustration | “investment component (mandate, allocation, signal, scenario risk or monitoring)” | Analyst Portfolio and Projections, [allocation-band validation](validation-and-ai-use.md#allocation-band-check). Issuer clearance and guaranteed withdrawals remain outside the supported conclusions. | PASS |
| Visible executed output | “visible executed output” (checklist) | [Executed baseline](../evidence/base-case.json), Overview, Portfolio and Committee. | PASS |
| Locked AI-off prediction, pre-run commit, actual, reconciliation and decision effect | “One Locked Changed-Input Record” | [Locked record](validation-and-ai-use.md#locked-changed-input-record), [prediction and audit](../lab/prediction.md). | PASS |
| Cross-component test | “One cross-component test” | [Contradiction, shared input and veto tests](../tests/test_capstone.py). | PASS |
| Load-bearing AI, guard, manual path and challenged output | “load-bearing generative-AI component” | [Evidence Review](../evidence_review.py) functions `request_studio_review` and `validate_response`, [portfolio agent and numeric guard](../portfolio_agent.py), [challenged outputs](where-i-caught-the-ai.md), manifest. | PASS |
| Two systems compared, material tools/models/dates, key prompts and human reflection | “exposed tool/model/version and interaction date” (checklist) | [AI tools, models and dates](validation-and-ai-use.md#ai-tools-models-and-dates), [key prompts](validation-and-ai-use.md#key-prompts-i-gave-the-ai), [comparison](validation-and-ai-use.md#two-independent-ai-systems-compared), [reflection](validation-and-ai-use.md#my-reflection-what-the-ai-did-well-and-where-it-struggled). | PASS |
| Independent cold run | “record first failure and resolution/limitation” (checklist) | [Drew's two Windows runs](cold-run-record.md), first launch failure and passing rerun with screenshot. | PASS |
| Edition A/B boundary | “neither is submitted” | [Boundary and email](edition-a-status.md), [README boundary](../README.md#edition-ab-boundary), memo. | PASS |
| Seven memo decisions, action, system-use vote, limits and triggers | “The two-part recommendation” | [Committee decision](decision-memo.md#committee-decision) and Committee tab. | PASS |
| Opening AI-use, ownership and educational disclosure | “Two statements open your README, your memo, each video and the launch-post draft” | README, memo and launch draft have the disclosure. [Video plan](video-plan.md) includes it for all three recordings. | NEEDS AIDAN |
| Video 1, build with AI | “6:00 at most” | [Video plan](video-plan.md#video-1--build-with-ai--up-to-600) and manifest slot. Record AI-output check. | NEEDS AIDAN |
| Video 2, technical walkthrough | “10:00 at most” | [Video plan](video-plan.md#video-2--technical-overview--up-to-1000) and manifest slot. Reproduce the result and show a failure mode. | NEEDS AIDAN |
| Video 3, committee pitch | “opening with your system running live” and “8:00 at most” | [Video plan](video-plan.md) and manifest slot. All three videos need face on screen, YouTube Unlisted or Public, and enabled captions. | NEEDS AIDAN |
| Three corrected timestamped transcripts | “Attach the transcripts, or link them in your repo.” | [Manifest transcript slots](manifest.md) and [checker](../tools/check_transcripts.py). Current files are placeholders. | NEEDS AIDAN |
| Launch post | “a draft of about 800 words” | [Launch-post scaffold](launch-post.md). Publishing is optional. | NEEDS AIDAN |
| Manifest, stable links, AI file/function, timestamp indices, frozen files and access | “every location a GitHub link, except the videos” | [Manifest](manifest.md) with timestamp slots and [link inventory below](#manifest-links-to-freeze). Pin after final authorship edits and confirm access. | NEEDS AIDAN |
| Matching Brightspace package | “Attach the same `.md` files” | [Manifest](manifest.md). Submit matching files and links and keep the receipt. | NEEDS AIDAN |
| Credentials and secret scan | “No password, key, token, credential, private data, or `.env` is committed/submitted.” (checklist) | [Scanner](../tools/scan_secrets.py), [tests](../tests/test_no_secrets.py), filename history and ignore checks. | PASS |
| Problem definition and decision usefulness · 60 | “Intended user, action, horizon, constraints, Edition A/B boundary, and committee ask are explicit; analysis changes a real decision.” (Brightspace) | [Mandate](../README.md#mandate-background), [two decisions](decision-memo.md#committee-decision), Overview. | PASS |
| Data integrity and traceability · 60 | “Material inputs have source, as-of date, definitions, transformations, exclusions, and reproducible lineage; revisions/licensing/privacy are handled.” (Brightspace) | [Data card](data-card.md), valuation sources and dated ETF history. | PASS |
| Financial soundness and judgment · 80 | “Conventions, units, bridges, benchmarks, constraints, and scenarios are correct; recommendation is a defensible range/action with risks and reversal triggers.” (Brightspace) | [Baseline](../evidence/base-case.json), live valuation, risk, benchmark, and [memo](decision-memo.md). | PASS |
| Technical execution and usability · 60 | “Clean user can reproduce the visible result; architecture/data flow are coherent; errors, credentials, dependencies, and output are handled safely.” (Brightspace) | Launch instructions, independent rerun, [tests](../evidence/test-results.json) and live UI. Fixed literal dollar rendering. Video 2 is pending. | FIXED |
| Validation, sensitivity, and reproducibility · 100 | “Known answers, a complete Locked Changed-Input Record with a human-authored AI-off prediction plus predicted and actual decision effect, robustness/failure tests, AI-output checks, and cold-run evidence target the highest-risk claims; limitations drive action.” (Brightspace) | [Locked result, model comparisons and validation](validation-and-ai-use.md), automated regressions and [independent recomputation](../tests/test_independent_recalc.py). Video evidence is pending. | PASS |
| Professional communication · 40 | “Memo/deck, README, manifest, transcripts, and three distinct videos are accurate, concise, internally consistent, accessible, and fit their audiences.” (Brightspace) | [Memo](decision-memo.md), [recording plan](video-plan.md), [manifest](manifest.md). Videos, transcripts and launch post pending. | NEEDS AIDAN |

## Number and wording checks

- Original-case figures in the first six rows of the cheat sheet were checked against Chrome's visible values. The valuation sensitivity row label may round the base WACC to 8.7%, and compact portfolio cards may show 7.5% and 6.8%. The reference estimate cards and comparison text supply 8.74%, 7.50% and 6.80%. The full-precision review snapshot has the same result. [Review snapshot](review-pass-1.md#first-review) · [Executed baseline](../evidence/base-case.json)
- The locked prediction's “roughly 9.74%” is a pre-run expectation. Actual WACC was 9.73%. The separate direct WACC shock reaches 9.74% by construction. [Locked record](validation-and-ai-use.md#locked-changed-input-record)
- Rounded benchmark figures **7.2%** and **11.5%** in the author passage agree with **7.17%** and **11.51%**. The original and approved allocation-band counts agree with the app. No conflicting actual reference-case number was found in the author decisions or recording plan.
- **Author confirmation:** `README.md:13` and `docs/decision-memo.md:9` give 1-in-40 drawdown examples that the app does not calculate or source. If $80,150 is exact it implies a 15.85% loss before withdrawal, which rounds to 15.9%. Present the example as approximate and separate from the app's year-end withdrawal illustration. No author wording changed.
- **Deliberately distinct inputs:** the **$267** review rule is a committee threshold. The model's base estimate is **$267.46**. The date-stamped **$402.61** comparison is a model input. [Decision 6](decision-memo.md#6-reversal-trigger-a-measurable-price-threshold-and-verified-portfolio-compliance)
- The repo has a video plan and title/timestamp placeholders. It has no completed narration or corrected transcript against which to check spoken numbers.

## Manifest links to freeze

The manifest presently contains these distinct internal targets. All resolve to existing paths. Branch links and relative targets are handled by the freezer's link rewrite, which preserves fragments. Repeated links to the same destination are shown once.

| Current form | Targets |
| --- | --- |
| GitHub `blob/capstone-v3/Capstone/` | `README.md`, `evidence/base-case.json`, `docs/decision-memo.md#committee-decision`, `docs/validation-and-ai-use.md`, `lab/prediction.md`, `evidence_review.py`, `docs/launch-post.md`. |
| Relative to `docs/` | `cold-run-record.md`, `../app.py`, `../requirements.txt`, `../.env.example`, `data-card.md`, `../tests/test_capstone.py`, `../portfolio_agent.py`, `../evidence/agent-smoke/purdue-transcript.json`, `transcript-video-1.txt`, `transcript-video-2.txt`, `transcript-video-3.txt`, `pre-recording-audit.md#manifest-links-to-freeze`. |
| External | YouTube links pending. They stay as YouTube links. |

The production freeze command was left for the final submission. The committed diagnostic log stays eligible for hashing. A locally appended, unstaged diagnostic log no longer blocks the freeze, and staged changes still do. Checking the link rewrite in isolation pinned 23 manifest links and 53 requirements-map links to a test SHA without writing either file.

## Link and browser audit

- Local file targets, heading fragments and line anchors in the README and documentation resolved. Course repository paths were checked against the course checkout. The public brief and Purdue API documentation resolved. The direct probe for the Yahoo chart endpoint was rate-limited (429). The SEC crawler initially returned 403, while both the SEC reuse-policy page and the Visa EDGAR filing resolved through browser search. The data-card links to the dated local snapshots were verified.
- Chrome screenshots at 1280 px are under the ignored `evidence/pre-recording/` folder. The tab checks covered eight tabs × two views × two themes.

- The scenario checks showed $226.69 with WACC +1 point, $258.01 after also adding 3 points of revenue growth, $304.81 with only the growth change, the three allocations for $250,000, and the no-mix warning at the 60% SGOV minimum. Both reset controls restored their expected inputs. The two-dollar banner showed all four literal amounts and no rendered math. The app now states the Visa-only valuation limit in Methods and the README.
- Chrome found no exceptions, off-viewport charts, visible author placeholders or raw tool objects on the 32 tab/view/theme checks. Visual review found clipping at the top of the football field, so the chart now reserves space for all four case labels. Three live replies passed: “Why is so much in SGOV?”, “Why is the Visa ceiling 0%?”, and “How sensitive is Visa's value to the discount rate (WACC) and long-term growth?” Calls were spaced over four seconds apart. The question and both answer headings were readable, the charts fit the panel, and each superscript opened its numbered source. The source-navigation fix activates the disclosure even when it starts collapsed.
- The read-only browser checks covered the default view of each tab. The optional AI Evidence Review still accepts a JSON paste for its documented manual protocol. Ordinary Ask AI replies use formatted prose and numbered sources.
- **Automated verification:** 72 tests passed with keys unset, including the original-case regressions, the locked-input regression and the new two-dollar banner test.
- **Transcript checker:** all three placeholder files fail as expected with four issues each. No valid first timestamp or opening disclosure is present. Actual captions and transcript text remain pending.
- **Secret scan:** no credential-shaped matches reported. No tracked or historically committed `.env` path was found. New audit screenshots and local credentials are ignored, and the working guard log was excluded from the commit.

## Handoff

**NEEDS AIDAN:** Record three videos with disclosures, add durations, timestamps and corrected transcripts, complete the launch-post draft, verify logged-out access, freeze the manifest and submit the matching Brightspace bundle.

**MISSING:** No rubric wording is missing. Submission work is listed above.

**Human-written text:** No conflicting actual reference-case figure found. The 1-in-40 stress examples in the README and memo need a source or method before presenting them as model findings. The allocation-band screen is an eligibility check. The decisions describe re-optimizing as a committee response.
