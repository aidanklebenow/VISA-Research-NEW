I used OpenAI Codex to build and test the software, Claude to plan, review and independently check my numbers, and Purdue GenAI Studio (gpt-oss:120b) inside the app for source review. The analysis and the decisions are mine. This is education, not investment advice.

# Validation And AI Use

## Sources And Interface

[Licensing, revisions and privacy](data-card.md#licensing-revisions-and-privacy) documents the data vintages, reuse terms and credential handling.

| Claim | Source and date | Component and convention | Evidence and reversal |
| --- | --- | --- | --- |
| Visa base value $267.46 versus reference $402.61 | Project 1 source register, Oct 19 valuation anchor and Oct 16 close | Five years of company cash flows, USD per share at a fixed financing basis | Known-answer test. Recheck after a material price, business or financing change. |
| 55% SGOV, 30% VTI, 15% VXUS | Project 2 price archive, Oct 30 snapshot | Annual historical estimates and 5-point search grid, long-only and fully invested | Known-answer test reproduces 7.50% return and 6.80% volatility. Recheck with refreshed common history. |
| A favorable price can open review, with an investment veto | Output of both models | `sleeve.valuation_cap` uses the DCF cases, comparison price, discount floor, ETF checks and the trial maximum capped at 7% | Development price-flow and contradiction tests. A failed ETF gate restores a zero cap. |
| A trial Visa weight changes historical portfolio risk | Bundled aligned Visa and ETF adjusted closes, September 2021 through September 2026 | Proportional funding and annualized covariance over 60 common monthly returns | Synchronized before/after and hand-calculated risk tests. Refresh the aligned prices before relying on the estimate. |
| Qualitative evidence can clear a diligence step | Dated public excerpt and the AI output | An exact quote, verified interpretation and passing trial portfolio checks are needed to advance. AI does not size the position. | Guard tests cover a failing portfolio and clear the response and verification when source or excerpt changes. |

The sidebar price is an independent scenario comparison. Project 1 retains its October 16 financing-price assumption. The valuation and portfolio have separately labeled as-of dates. The review cap bounds a trial Visa weight. The six-asset comparison estimates historical return and volatility. It leaves five-year compounded growth, withdrawal sustainability and issuer look-through clearance unresolved.

## Three Failure Modes

| Priority | Failure | Consequence | Check before use |
| --- | --- | --- | --- |
| 1 | Stale or inconsistent Visa reference price or valuation | Eligibility could change | Reconcile the price, valuation date, USD per share and share basis. |
| 2 | ETF holdings already include Visa | Direct and indirect exposure could exceed a concentration limit | Obtain dated holdings and calculate total Visa exposure and portfolio risk. |
| 3 | An AI response makes a plausible claim from an exact but incomplete quote | A case could move forward on weak evidence | Check the full filing context and separate an open question from a verified financial fact. |

Drew Scheiderer’s first independent Windows run on December 10 failed first because Python 3.14 was missing, then because PowerShell 5.1 stripped quotes from the inline Python after dependencies installed. Fix [`e8e2953`](https://github.com/aidanklebenow/VISA-Research-NEW/commit/e8e29535eaf6a2e8b7615e5ddde3470e45d668a9) moved the code into a Python file. On the same Windows 11 laptop at 3:37 PM ET, Run 2 passed in about 10 seconds and displayed $267.46 / 0.0% / 7.50% / 6.80%. [Cold-run record and screenshot](cold-run-record.md#run-2-after-fix)

## Automated Checks

All 13 tests passed on December 6, 2026 using the fresh Python 3.14 environment outside iCloud. They cover the baseline, scaled sizing and ETF veto, missing and invalid inputs, synchronized allocation and risk, invalid sensitivity cells, issuer exposure arithmetic, AI guard behavior, and a key-free Streamlit scenario. Chrome rendered every section of the December 6 README cold clone with provider variables unset. The $165 and $220 prices and 100% ETF target are development cases. [Original tests](../tests/test_capstone.py) · [Integrated tests](../tests/test_v2.py) · [Reserved inputs](reserved-inputs.md)

## AI Use And Effective Challenge

OpenAI Codex assisted with architecture, code, tests, and class materials on December 1, 2026. The development tests accept the inherited numbers and reject a fabricated quote. The synthetic quote test demonstrates the guard on a known bad input.

The [manual AI evidence record](../evidence/ai-manual-review.json) preserves the exact prompt and unedited Codex response for the Visa FY2025 filing excerpt. The quote passed the automated check. Comparing it with the filing narrowed the use of the response. Incentives offset some revenue growth, but the short excerpt alone does not establish how accounting recognition maps to cash-payment timing. The response supplies a diligence question, with no adjustment to valuation or weights. The Purdue account route uses the same prompt and guard. Credentialed execution requires a Purdue key and an account model ID. [Visa FY2025 filing](https://www.sec.gov/Archives/edgar/data/1403161/000140316125000089/v-20250930.htm) · [Purdue GenAI Studio API](https://docs.rcac.purdue.edu/services/genai/api/)

I used Claude to review the consistency of my committee decision wording. [Decision memo](decision-memo.md#committee-decision)

## AI tools, models and dates

Codex launch times below identify local December 2026 rollout files in `~/.codex/sessions`. The model ID and session CLI build come from their metadata. The installed CLI reported 0.175.0 on December 9, while the feedback rollout metadata recorded 0.174.0. Historical commit dates below use local time.

| Tool | Exposed model/version | Date(s) | What it did | How I verified it |
| --- | --- | --- | --- | --- |
| OpenAI Codex | GPT-6 (Codex) | Dec 10, 2026 | Checked both branches and the eight app tabs, drafted launch-post wording in chat, and assembled the submission manifest | Compared GitHub branch tips, checked one Ask AI response in Chrome, matched video timestamps to the author’s transcripts, and ran the transcript checker and key-free verification. |
| OpenAI Codex | GPT-6 (Codex) | Dec 10, 2026 | Inserted my specified 1-in-40 method wording and recorded my reported logged-out access and video settings | Compared both sentences with the previous commit, checked the access cells, and ran key-free verification before re-freezing the manifest. |
| OpenAI Codex | `gpt-6.2-sol` · CLI 0.172.0 | Dec 1, 15:14:33 rollout | Built the integrated app and a key-free evidence-review example | Build `d612981`, example `b8934b2`, [saved prompt and quote check](../evidence/ai-manual-review.json) |
| OpenAI Codex | `gpt-6.2-sol` · CLI 0.174.0 | Dec 6, 13:20:23 rollout; follow-up commits through Dec 7 | Redesigned the studio and fixed the cleared-input crash | Commits `ef3a7e6`, `bdc0fe0`, `4d8c443` and the browser and regression evidence below |
| OpenAI Codex | `gpt-6.2-sol` · CLI 0.174.0 | Dec 8, 19:32:23 rollout | Copied the locked record into the validation document | Commit `11cf9f1` and the [original locked record](../lab/prediction.md) |
| OpenAI Codex | `gpt-6.2-sol` · CLI 0.174.0 | Dec 8, 20:27:37 rollout | Checked recording readiness | Compared the readiness report with the README and regression outputs |
| OpenAI Codex | `gpt-6.2-sol` · CLI 0.174.0 | Dec 8, 20:41:51 rollout | Rebuilt v3 | Commits `c6c0e06` through `84cd2ce` and [reference regressions](../tests/test_rebuild_reference.py) |
| OpenAI Codex | `gpt-6.2-sol` · CLI 0.174.0 | Dec 8–9, same rollout | Repaired the grounded agent and rechecked the UI | Commit `75731a6` and [12-question live review](../evidence/agent-live-eval.md) |
| OpenAI Codex | `gpt-6.2-sol` · CLI 0.174.0 in the rollout | Dec 9, 21:33:24 rollout | Applied the Project 2 feedback | [Part-by-part checklist](p2-feedback-fixes.md) and [test record](../evidence/test-results.json) |
| Claude on claude.ai | Claude Opus 5.5 | Dec 6–9, 2026, author-provided dates | Planned work, drafted Codex prompts, and reviewed decision wording | Compared changes with the [committee memo](decision-memo.md) and the task scope |
| Claude on claude.ai | Claude Opus 5.5 | Dec 6–9, 2026, author-provided dates | Independently recalculated the DCF and audited recording readiness | Compared the reference and locked outputs with the app and tested the live agent on Dec 8 |
| Purdue GenAI Studio | `gpt-oss:120b` | Dec 6, 8 and 9, 2026 | In-app Evidence Review and portfolio agent | [Evidence Review comparison](#model-comparison), [Dec 8 smoke record](../evidence/agent-smoke/purdue-transcript.json) and [Dec 9 live evaluation](../evidence/agent-live-eval.md) |
| Purdue GenAI Studio | `gemma4:26b-a4b` | Dec 6, 2026 | Ran the same Evidence Review prompt | [Raw reply and exact-quote guard result](#model-comparison) |
| Purdue GenAI Studio | `gpt-oss:120b` | Dec 9, 2026, live demo check | Answered “Why is so much in SGOV?” and “Why is the Visa ceiling 0%?” in the running app | The Streamlit response identified the provider and model and returned 3 citation panels for the first answer and 6 across both answers. Neither answer used the local fallback. |
| Purdue GenAI Studio | `gpt-oss:120b` | Dec 10, 2026 | Answered five recording-demo questions in the live Ask AI panel | Rechecked directness, figure citations, committee triggers and the visible reply layout in Chrome. [Live replies](../evidence/agent-final-check.md) · [Browser captures](../evidence/screenshots/ui-final/) |
| OpenAI Codex | GPT-6.2-Sol | Dec 10, 2026 | Added topic routing and verified explanations for the short Ask AI answer | Forced guard rejection and provider failure in tests, checked the existing financial regressions and reviewed the replies in Chrome. [Reliability check](../evidence/agent-reliability-check.md) |
| Purdue GenAI Studio | `gpt-oss:120b` | Dec 10, 2026 | Generated supporting detail for the agent reliability check | Asked two versions of each of eight questions in Chrome and checked the visible Answer, In depth and Sources. [Questions and answers](../evidence/agent-reliability-check.md) |
| OpenAI Codex | GPT-6.2-Sol | Dec 10, 2026 | Polished the Ask AI panel and rewrote the common questions in client language | Tested the new and legacy question routes, checked citation navigation, and inspected both themes at 1280 and 1440 pixels. [Chrome captures](../evidence/screenshots/ask-ai-polish/) |
| Purdue GenAI Studio | `gpt-oss:120b` | Dec 10, 2026 | Generated supporting detail for “How sensitive is Visa's value to the discount rate (WACC) and long-term growth?” | Opened the numbered citation in Chrome and verified the answer presentation and provider footer at both widths and in both themes. [Chrome captures](../evidence/screenshots/ask-ai-polish/) |
| OpenAI Codex | GPT-6.2-Sol | Dec 10, 2026 | Audited the assignment evidence, repaired literal currency in the app and fixed citation navigation | Compared the local and public course instructions, exercised both themes and views in Chrome, and ran key-free verification. [Pre-recording audit](pre-recording-audit.md) |
| Purdue GenAI Studio | `gpt-oss:120b` | Dec 10, 2026 | Returned live Ask AI detail for the SGOV reserve, the Visa ceiling and valuation sensitivity | Checked three spaced responses, their mini charts and their source links in Chrome. [Exact questions and checks](pre-recording-audit.md#link-and-browser-audit) |

## Key prompts I gave the AI

| Date | Verbatim excerpt | Output and verification |
| --- | --- | --- |
| Dec 6, 2026 | “REDESIGN THE CAPSTONE APP. Make it look and feel like a premium financial product, not a project report.” | Eight-tab studio. Checked both themes in the browser and reviewed the captures. |
| Dec 6, 2026 | “1. CRASH ON CLEARED INPUT (top priority)” | Handled cleared controls in `bdc0fe0`. Checked the invalid and cleared input paths in the [studio tests](../tests/test_studio.py). |
| Dec 8, 2026 | “You are rebuilding the user experience of my FIN 43900 Capstone app (Purdue, Dr. Xinde Zhang).” | Rebuilt v3 for client and analyst views. Compared it with the [locked and reference cases](../tests/test_rebuild_reference.py). |
| Dec 8–9, 2026 | “PART A — MAKE THE LIVE AGENT ACTUALLY ANSWER (top priority)” | Added labeled evidence, numerical checks and targeted repair. Reviewed the [12-question Purdue run](../evidence/agent-live-eval.md). |
| Dec 8, 2026 | “with a summary copied EXACTLY from lab/prediction.md (no rewording)” | Copied the changed-input record in `11cf9f1`. Compared with the [locked source](../lab/prediction.md). |
| Dec 9, 2026 | “Apply my Project 2 grading feedback to my FIN 43900 Capstone, finish any unfinished agent work, protect my API key, and make sure these mistakes can't come back.” | Applied the feedback and added repeatable checks. Evidence is in the [checklist](p2-feedback-fixes.md) and [test record](../evidence/test-results.json). |

## My reflection: what the AI did well and where it struggled

AI was strongest at accelerating boilerplate UI builds, wiring deterministic Python tests, and cross-checking calculations—for instance, Claude's independent recalculation matched every DCF and portfolio figure, and Codex rapidly refactored layout and test coverage across 59 automated checks. However, AI struggled with boundary discipline and domain nuance: Gemma failed structured evidence extraction by wrapping output in Markdown fences and fabricating a market-share motive, early builds had a cleared-input crash and misleading status text, and the Ask AI agent initially misread the $267 research trigger as a buy signal while my output guard caught and blocked an ungrounded response claiming "the portfolio is worth $267.46 per share." I caught these failures through adversarial live testing, locking a manual pre-run prediction (risk_free 5.09% to 6.09%) with AI closed, and building automated guards that reject uncited or misattributed numbers. That changed my workflow from trusting single-pass generation to enforcing deterministic Python checks, source citations on every metric, and model comparison (gpt-oss:120b over Gemma). I would never let AI independently set investment policy, override client risk constraints, or approve a trade without human verification.

## Two independent AI systems compared

| Check | First output | Independent output | What followed |
| --- | --- | --- | --- |
| Same filing prompt, Dec 6 | Purdue `gpt-oss:120b` returned valid JSON and described how incentives could offset volume growth. | `gemma4:26b-a4b` fenced its JSON and attributed incentives to defending market share, a motive missing from the excerpt. | [Exact prompt, raw replies and guard results](#model-comparison) |
| Agent readiness, Dec 8 | Codex Phase 5 checkpoint: “Live end-to-end answers for all seven prompts remain open.” | Claude's live test returned a draft the evidence guard rejected: “The current model values the portfolio at $267.46 per share, and over the next five years it could range from roughly $103,369 on the low end to $140,092 on the high end.” | $267.46 is Visa's value per share. The agent gained labeled evidence for individual numbers and sentence-level repair. [Phase 5 checkpoint](rebuild-plan.md#phase-5-checkpoint) · [Dec 9 Purdue live run, 11/12 manually passed](../evidence/agent-live-eval.md) |
| Reference DCF | Codex app: $267.46 base, $179.08 low, $374.73 high, $128.79 downside, 8.74% WACC, $519,167m EV, $505,336m equity | Claude independent recalculation: $267.46 base, $179.08 low, $374.73 high, $128.79 downside, 8.74% WACC, $519,167m EV, $505,336m equity | All matched at displayed precision. [Independent arithmetic test](../tests/test_independent_recalc.py) |
| Locked rate change | Codex app: $226.91 per share, 9.73% WACC | Claude independent recalculation: $226.91 per share, 9.73% WACC | Both matched. The 96.9%-weighted cost of equity rose 1.00 percentage point, and the 3.1%-weighted after-tax cost of debt rose 0.80 point. The weighted change rounds to 0.99 percentage points. [Locked run](../lab/prediction.md) |

The Claude comparison uses the author-supplied Dec 8 observation and recalculation. The repo preserves the Codex checkpoint and Purdue evaluation.

## Model comparison

On **December 6, 2026**, both models received the exact prompt below via Purdue GenAI Studio and the app's `request_studio_review` function. The comparison used the `GENAI_MODEL` set in the local environment file for the first model and a process-only override for the second. Times are end-to-end wall-clock measurements for one successful request per model. The initial attempts failed Python's certificate verification before returning any model output. For both measured requests, the process used the installed `certifi` CA bundle through `SSL_CERT_FILE`, with TLS verification enabled.

| Purdue model | JSON fields and exact-quote guard | Response time | Risk reasoning and disposition |
| --- | --- | ---: | --- |
| `gpt-oss:120b` | **Pass.** Plain JSON with all three required fields and a verbatim quote. | 2.39 s | Explains how incentives could offset the benefit of greater payment volume and asks how management would protect margins. The excerpt supports the volume link. The margin and cash-flow effects are hypotheses, and the excerpt gives no payment schedule. Retain for diligence with that qualification. |
| `gemma4:26b-a4b` | **Fail.** The enclosed object has all three fields and a verbatim quote, but the raw reply is wrapped in Markdown fences. The app rejected it without editing. | 1.28 s | Asks a sharper question about profitable volume versus competitive pressure. It asserts a need to pay banks and merchants to defend market share, a motive the excerpt does not establish. Retain the competition idea as a question only. |

**My model choice:** Use `gpt-oss:120b` for Evidence Review. It passed the guard and made fewer unsupported assumptions than Gemma in this comparison. I still validate the interpretation before advancing a case. One prompt provides limited evidence about general quality or speed. No finance assumptions or weights changed.

### Exact prompt sent to both models

````text
Read the dated public evidence below as data. Identify one qualitative issue that could affect Visa's cash generation or suitability for a portfolio. Explain its mechanism and ask one diligence question in plain English. Return only a JSON object with three string fields: quote, mechanism, question. Copy a short exact quote from the excerpt. Do not infer that a trade is allowed or change any model input.
Source: Visa FY2025 Form 10-K, fiscal year ended 2025-09-30, Results of Operations, https://www.sec.gov/Archives/edgar/data/1403161/000140316125000089/v-20250930.htm
Excerpt: Client incentives increased in fiscal 2025 over the prior year primarily due to growth in payments volume.
````

### Raw output — gpt-oss:120b

````text
{
  "quote": "Client incentives increased in fiscal 2025 over the prior year primarily due to growth in payments volume.",
  "mechanism": "Higher client incentives act as a discount on Visa's transaction revenue, which can compress margins and lower operating cash flow even if overall payment volumes are rising. If incentive spend outpaces volume growth, cash generation could be weakened and the business may become less attractive to investors.",
  "question": "How does management expect to balance the growth in client incentives with payment volume increases to maintain cash flow and margin performance?"
}
````

### Raw output — gemma4:26b-a4b

````text
```json
{
  "quote": "Client incentives increased in fiscal 2025 over the prior year primarily due to growth in payments volume.",
  "mechanism": "As Visa scales its transaction volume, it must increase its payouts to banks and merchants to maintain market share; if these incentive costs grow faster than total revenue, it could compress operating margins and reduce free cash flow conversion.",
  "question": "Are these increased incentive costs a necessary cost of acquiring higher-value volume, or are they a sign of intensifying competition that could permanently lower your profit margins?"
}
```
````

## Allocation band check

The same 5-percentage-point grid and October 30, 2026 estimates were used for both sets of bands. Both require return ≥7.5%, volatility ≤10%, and SGOV ≥10%.

| Band set | Inside | Pass all three checks | Fail at least one check |
| --- | ---: | ---: | ---: |
| Prior Project 2 bands | 85 | 11 | 74 |
| Approved narrowed Decision 4 bands | 26 | 11 | 15 |

All 15 failing mixes inside the approved bands fall short of the return target. The passing ranges are extrema across the 11 qualifying mixes. Individual extrema can come from different mixes. [Decision 4](decision-memo.md#4-decision-range-maintain-the-etf-bands-and-a-conditional-research-ceiling)

| Fund | Prior Project 2 band | Approved narrowed band | Passing range |
| --- | --- | --- | --- |
| SGOV | 50–65% | 50–55% | 50–55% |
| VTI | 25–45% | 30–45% | 30–45% |
| VXUS | 0–15% | 0–15% | 0–15% |
| IEF | 0–10% | 0–5% | 0–5% |
| LQD | 0–10% | 0–5% | 0–5% |

The 55/30/15 mix estimates **7.50133%** against the 7.5% target, a **0.1333 bp** cushion before display rounding. **55% SGOV** is the highest weight reaching 7.5% across the full five-fund grid. The return shortfall monitor shows **Within 25 bp** for the reference mix. It flags estimates below 7.5% as **Below**, estimates from the target through 25 bp above as **Within 25 bp**, and estimates more than 25 bp above as **Above**. [Bundled price provenance](../data/price-sources.json) · [Band computation](../allocation_bands.py)

Passes the implemented checks (return, volatility, reserve). Five-year compounded growth and withdrawal sustainability are not established by this model — an open limitation, not a failed check. Issuer exposure requires dated fund holdings.

## Projection band display

Each year's deterministic after-withdrawal ending balance is the median of the display illustration. The lower and upper bounds are that median multiplied by `exp(−σ√t)` and `exp(+σ√t)`, respectively. The app uses historical annual portfolio volatility as a proxy for log-space σ, and t is the number of years. Both bounds stay at zero when the illustrated balance is exhausted. The chart starts at $0 and the table uses the same bounds. The approximate two-in-three coverage comes from the assumed lognormal model.

This is a display-only change. It preserves the central projection and does not change valuation, optimization, covariance, or position sizing.

## Studio v4 verification

- Controls use one even outline and theme-matched clear and chip controls.
- Tables, charts and KPIs display their units and links to documented sources. Methods lists the source, date and use.
- The pro forma, equity bridge and sensitivity grid use shared row definitions. The highlights are conditional readings of the computed results. At the reference price, Visa is above the high case. The bridge groups non-operating adjustments so the reserved input is not shown as its own line.
- **Ask the AI** contains the common-question menu, chat history and guarded source review. Responses cite existing facts, and evidence cards preserve the data used for their inline views. Mocked-provider tests cover glossary routing, out-of-case handling, evidence links and rejection of invented values.
- The Methods validation panel reads [the generated key-free test result](../evidence/test-results.json). It links the cross-component test and the saved quotation guard demo, and reads the locked-record status from `lab/prediction.md`.

The December 7 key-free run passed all 34 tests. Chrome verified all eight tabs in both themes at 1280 and 1440 pixels and followed a chat evidence card to the valuation chart. [32 browser captures](../evidence/screenshots/ui-v4/)

These changes concern presentation, evidence access and the analyst workflow. The valuation, optimizer, covariance, sizing and projection calculations are unchanged. All seven committee decisions remain verbatim. The reserved inputs and locked prediction record were left untouched.

## Locked Changed-Input Record

Lock timestamp: 2026-12-08 19:33:39 EST
Starting commit: `4d8c443e72f2cef28ec698d9683f8d67123e07a0`
Pre-run GitHub commit: `0e28f19ed39552f854b3db95dce6501cd8a1f64e`

Input: `risk_free` 0.0509 → 0.0609 (decimal, = 5.09% → 6.09%)

[Full prediction record](../lab/prediction.md)

### Before Running With AI Off

I will change risk_free from 0.0509 to 0.0609.

I think Visa's value per share will go down from $267.46 to about $232.00.

Why: Stress-testing a 100-basis-point rate shock above the 5.09% baseline risk-free rate increases WACC from 8.74% to roughly 9.74%, which discounts both the 5-year explicit free cash flows and the terminal value (76.1% of total PV) at a higher rate and lowers intrinsic equity value.

I think the Visa ceiling will stay at 0% because Visa already trades at $402.61 (+50.5% above the $267.46 base value), so lowering the intrinsic value further keeps Visa well outside the allocation threshold.

I think the committee decision won't change because the portfolio remains anchored in 55% SGOV / 30% VTI / 15% VXUS and Visa stays on the watchlist rather than entering the portfolio.

How sure I am: high, because the risk-free rate flows directly into WACC in the DCF engine and a +100 bps higher discount rate mathematically reduces present value while keeping Visa's valuation below its market price.

### After Running With AI Off

Execution evidence:

The prediction was pushed before the isolated input was changed at 19:34:38 EST and Streamlit reported starting on port 8502 at 19:35:29 EST. The audit reproduced the figures below directly through the local valuation and portfolio engines without calling an AI service. Codex transcribed the supplied prediction and launched Streamlit. The available record does not verify whether AI was closed during the original session.

Actual results and decision effect:

| Metric | Baseline | +100 bp risk-free rate |
| --- | ---: | ---: |
| WACC | 8.74% | 9.73% |
| Visa base value per share | $267.46 | $226.91 |
| Visa low value per share | $179.08 | $156.83 |
| Visa high value per share | $374.73 | $305.23 |
| Visa downside value per share | $128.79 | $114.60 |
| Enterprise value | $519,167m | $442,550m |
| Equity value | $505,336m | $428,720m |
| Visa ceiling | 0.0% | 0.0% |
| Estimated ETF return | 7.50% | 7.50% |
| Estimated ETF volatility | 6.80% | 6.80% |

The committee decision stayed the same. The modeled portfolio retained 55% SGOV / 30% VTI / 15% VXUS, and Visa stayed on the watchlist with no direct allocation. The same implemented ETF screens passed in both cases. Visa remained above its modeled intrinsic value at the $402.61 reference price.

Reconciliation:

Base value fell $40.55 per share, $5.09 more than the predicted $35.46 decline. Terminal value represented 76.1% of baseline enterprise value. With terminal growth fixed at 3.00%, the higher WACC widened the `WACC - g` spread from 5.74% to 6.73%, reducing undiscounted terminal value. The higher WACC then reduced its present value through five years of discounting and also reduced the present value of the explicit cash flows. These two effects on terminal value explain the model's sensitivity to the shock.

#### AI-Off attestation

I self-report that I completed my initial prediction thinking without external AI assistance. Codex was used only to transcribe and format text, run local Streamlit and audit commands, document audit results, and manage Git commits and pushes. The original run itself is not independently verified by system logs beyond those recorded outputs.


## V3 reference checks and portfolio-agent verification

The original committee case and the changed risk-free-rate run are covered by the rebuild regression. A separate test independently reconstructs five-year operating cash flows from the valuation-date opening balances and computes terminal reinvestment, WACC, the equity bridge, portfolio risk and year-one balance. Methods displays the saved test count and the filing reconciliation. [Reference regression](../tests/test_rebuild_reference.py) · [Independent recalculation](../tests/test_independent_recalc.py) · [Test record](../evidence/test-results.json)

The new portfolio agent calls bounded tools before returning cited claims. It distinguishes a simulated input change from an action the user applies. The Purdue smoke transcript preserves blocked outputs and a verified offline replay of the recorded WACC answer. The guarded filing excerpt review and original challenged output remain available from the Ask the AI tab. [Agent smoke transcript](../evidence/agent-smoke/purdue-transcript.json) · [Original AI challenge](where-i-caught-the-ai.md)


## December 9 live evaluation and retest

Purdue GenAI Studio gpt-oss:120b answered the twelve acceptance questions using the app’s labeled outputs and research tools. The final run sent sixteen requests with at least four seconds between request starts. All twelve responses passed automated coverage checks. Manual review scored eleven as correct and cited. The committee response combined the threshold for renewed research with the requirements for considering a purchase. [Live evaluation](../evidence/agent-live-eval.md)

The app checks that each number appears in its cited evidence with compatible units and context. It supports equivalent precision and explicitly approximate rounding. The repair loop sends the failed sentence, number, and reason back to the model. Verified sentences survive an unsuccessful repair. The redacted rejection log records examples for review. [Guard log](../evidence/agent-guard-log.jsonl) · [Regression tests](../tests/test_agent_evidence_repair.py)

A key-free clone passed all 51 tests and rendered all eight tabs in both views using headless Chrome. The protected valuation inputs, prediction, committee memo, and pre-existing validation record were checked against the previous branch state. [Test results](../evidence/test-results.json) · [Browser checks](../evidence/screenshots/ui-v5/dec09/browser-checks.json)
