# Capstone client experience rebuild

Work in the sibling v3 worktree on `capstone-v3`. Resume at the first unchecked phase. Test, commit and push each completed phase independently. Preserve the locked input file, prediction, changed-input record and seven committee decisions.

## Phase checklist

- [x] 0. Inventory the studio and lock the published outputs.
- [ ] 1. Explain numbers, expose the full bridge and terminal math, and verify browser interactions.
- [x] 2. Add client and analyst views, tab guides, chart captions and the glossary.
- [x] 3. Add sidebar presets, comparisons and reset.
- [x] 4. Research, cache, add and remove investments in session.
- [x] 5. Add the shared tool-using assistant and retain guarded Evidence Review.
- [x] 6. Independently recalculate and reconcile to filings.
- [ ] 7. Map rubric evidence and update the README, manifest and video paths.
- [x] 8. Verify a key-free clone, collect browser evidence and leave the app on port 8503.

## Existing number inventory

| Tab | Display and producer |
| --- | --- |
| Overview | Visa value, comparison price and ceiling from `decision.evaluate` → `src.visa_model.value` and `sleeve.valuation_cap`. ETF return and volatility from `model.run` → `portfolio.evaluate_mix`. |
| Valuation | Base, low, high and downside values and football field endpoints from `src.visa_model.run` with `scenario_inputs`. Comparison price from `studio_controls.controls`. WACC from `cost_of_capital`. Dates and year indices from model periods. Revenue, growth, EBIT, margin, taxes, NOPAT, D&A, capex, change in working capital, FCFF, discount factor, and PV from `studio_analysis.pro_forma` and `src.visa_model.advance`. Explicit PV, terminal PV, EV, equity, diluted shares and value per share from `discount`, `value` and `cost_of_capital`. The collapsed bridge is equity minus EV in `studio_tables.bridge_table`. Terminal PV share, price premium and mean annual growth from `valuation_signals`. Implied growth from `src.analysis.reverse_dcf`. WACC and terminal growth grid from `sleeve.sensitivity`. |
| Portfolio | Number of aligned months from controls and `portfolio.estimate_from_csv`. Weights from `lowest_risk_mix`. Dollars are weight times account size. Donut uses the same weights. Estimates and checks come from `model.evaluate` and `studio_tables.portfolio_flags` with active thresholds. The fixed VTI/IEF 60/40 mix is evaluated in `decision.evaluate`. Frontier coordinates come from `sleeve.frontier`. Stress returns, volatilities, return targets and volatility limits come from `model.stress_suite` and `sensitivity_grid`. |
| Add a Stock | Visa ceiling from `valuation_cap`, slider from the ceiling and preview from `app.set_preview`. Before/after weights, returns, volatility, reserve and sleeve chart from `sleeve.allocation`. Dollars are weight times account size. Threshold comparisons from `studio_pages.mix_checks`. Correlations from `sleeve.aligned_estimates`. The issuer limit is a committee rule. |
| Projections | Starting account, scheduled withdrawal and selected mix from controls and the allocation. Year, starting balance, return dollars, withdrawal, ending balance, low/high and plotted paths from `studio_analysis.project_balance`. The band uses the assumed lognormal spread. |
| Ask the AI | Live valuation, allocation, projection, check and glossary evidence from `studio_ai.analyst_facts` and `studio_catalog.build_catalog`. Guarded source review figures are from the excerpt and current rule checks. |
| Committee Decision | Fixed decision numbering and figures from `docs/decision-memo.md`. |
| Data & Methods | Dated evidence from `studio_sources.source_rows`. Window and allocation grid step from controls and `portfolio.grid_allocations`. Suite counts and run date from `verify.py` and `studio_validation.show_validation`. |
| Shared controls | Baseline account, withdrawal, thresholds, price, ceiling limit and history from `studio_controls.ORIGINAL`. Annual baseline assumptions from `pro_forma`. Fund inclusion, caps and scenario overrides are session inputs. |

## Existing capstone requirements

| Requirement | Where to verify |
| --- | --- |
| Guarded GenAI with a challenged response | Ask the AI → Evidence Review, `evidence_review.validate_response`, [saved challenge](where-i-caught-the-ai.md), [manual review](../evidence/ai-manual-review.json). |
| Locked Changed-Input Record | [Prediction and reconciliation](../lab/prediction.md), [validation record](validation-and-ai-use.md#locked-changed-input-record), and `tests/test_rebuild_reference.py`. |
| Cross-component test | `tests/test_capstone.py` checks that the ETF screen vetoes a favorable valuation. |
| Investment action and system-use vote | Committee Decision and [the seven committee decisions](decision-memo.md). |
| Two opening disclosures | [README](../README.md), [decision memo](decision-memo.md), [video plan](video-plan.md), [launch post](launch-post.md). |
| Visible executed output | [Base case](../evidence/base-case.json), live studio and [existing browser captures](../evidence/screenshots/ui-v4/). |
| Key-free operation | AppTest coverage in the existing suite and the verification command in the README. Repeat with a new clone in Phase 8. |
| README-only run | [Setup and launch](../README.md#start-the-app). |

## Phase 1 checkpoint

The full bridge, terminal schedule, financing assumptions, pro forma arithmetic, projection arithmetic, sensitivity cell calculations and major portfolio formulas are in the live app. Chrome checked 19 hover samples across Overview, Valuation, Portfolio, Add an Investment and Projections, and checked focus, Escape, click, touch and viewport bounds. Screenshots and the reproducible Playwright check are under `evidence/`.

Remaining before Phase 1 can be checked off. Extend calculation-level provenance beyond glossary or raw value disclosures to every remaining KPI, chart point, check, portfolio weight and source-table value. Verify coverage across every tab and confirm touch interactions and viewport bounds. Keep consistent source date and override attribution.

## Phase 2 checkpoint

Client view is the default. Analyst view expands the valuation schedules, frontier, historical stresses, correlations and projection rows. All eight tabs have a current-case reading guide and a suggested action. Methods has a searchable glossary shared with the evidence catalog. Overview now shows allocation dollars, first-year growth, withdrawals and the illustrative range.

Both views are verified in Chrome. Finish consistent card layouts across tabs and review the guides against sections added in later phases before checking off Phase 2.

## Phase 3 verification

All eleven presets use session controls. The market stress uses the existing 5% volatility ceiling. The rate preset uses a WACC shift and links to the separate exact locked run. The comparison supports two or three named cases. The suite verifies each preset, the original outputs and the in-memory rate override.

## Phase 4 checkpoint

Add an Investment researches the bundled window using adjusted Yahoo Finance data, with an explicit cache-only option and an atomic dated cache. Live SCHD research returned 60 aligned returns. Mock tests cover ETF and stock allocation, removal, reset and offline fallback. The added candidate uses the existing grid and caps a single stock by the lower of the trial maximum and the issuer ceiling.

The existing optimizer supports up to six investments. The current research screen compares one new USD investment alongside the five original funds. The resulting comparison appears on Add an Investment and Portfolio, and Projections includes an additional balance path. Adding multiple new funds simultaneously would require expanding the original optimizer’s supported universe.

## Phase 5 checkpoint

Ask AI opens a shared research dialog from the header or any tab guide. The full-page agent shares its history with the dialog. The existing guarded Evidence Review and original evidence browser are still available. Mock tests cover tool dispatch, numerical rejection and retry, in-memory valuation changes and dated-cache research. The fund screen has 40 dated Yahoo Finance price series. Missing expense data is excluded from fee screens.

The bounded Purdue smoke run used 15 requests. The initial seven questions were blocked or returned nonconforming responses. A targeted WACC retry returned a JSON array with supported numbers. The updated parser accepts that shape, and the same evidence guard verified the saved answer on replay. See `evidence/agent-smoke/purdue-transcript.json`. Live end-to-end answers for all seven prompts remain open. The app now accepts annual assumptions and fund caps in the sandbox, and the three-tab screenshots use labeled QA replays. SEC research needs a configured contact and was not exercised live.


## Phase 6 verification

Methods displays the independent recalculation result and a reconciliation to the original filing register. The separate test reconstructs the five-year cash flows from the valuation-date opening balances, discounts and bridges them, and derives portfolio risk directly from the monthly return series. It also checks the first-year balance and range to the cent. Source tests validate URL syntax and local targets from the published source ledger.

## Rubric evidence map

| Criterion | Where in the app | Evidence |
| --- | --- | --- |
| Problem definition and decision usefulness · 15% | Overview and Committee | [Decision memo](decision-memo.md), [Video 3 demo path](video-plan.md) |
| Data integrity and traceability · 15% | Methods source ledger and reconciliation, valuation calculation popovers, dated ETF cache | [Visa source register](../inputs/source_register.csv), [ETF manifest](../data/price-sources.json), [screening cache](../data/fund_universe.json) |
| Financial soundness · 20% | Valuation bridge and terminal schedule, Portfolio checks, direct Visa research ceiling | [Published baseline](../evidence/base-case.json), [reference regression](../tests/test_rebuild_reference.py) |
| Technical execution · 15% | Header, scenario controls, investment research, Ask AI and guarded Evidence Review | [Launch instructions](../README.md), [agent tests](../tests/test_portfolio_agent.py), [agent smoke](../evidence/agent-smoke/purdue-transcript.json) |
| Validation, sensitivity and reproducibility · 25% | Methods, Valuation grid, expanded Portfolio stress tests, scenario comparison | [Locked run](../lab/prediction.md), [independent test](../tests/test_independent_recalc.py), [test results](../evidence/test-results.json) |
| Communication · 10% | Tab guides, client summary and Committee | [Video scripts](video-plan.md), [submission manifest](manifest.md), [UI captures](../evidence/screenshots/ui-v5/) |

## Phase 7 checkpoint

README launch and cold-clone instructions, the feature tour, the rubric map, manifest and video demo paths target the v3 branch. The original authorship placeholder and locked record remain intact. Visual checks at the three requested widths are part of the final browser run.

## Phase 8 QA record

The key-free verification suite keeps the published valuation and allocation figures and the locked $226.91 value at 9.73% WACC. The final Chrome run in a separate clone without .env checks all eight tabs in both views, opens Ask AI on every tab, and checks desktop widths and the light palette. The separate provenance test checks 19 hover samples, focus, Escape, click, tap and viewport bounds. The added-fund evidence uses live-fetched SCHD data from the local dated cache.

The three agent UI captures demonstrate the same dialog across tabs. Valuation replays a verified recorded Purdue answer. Overview and Projections use clearly labeled provider fixtures and the real local tools. Live Purdue end-to-end verification remains open after the 15-request smoke cap.

### Resume priorities

1. Finish the provenance inventory for the remaining numeric labels, charts, and tables. Preserve the decision text verbatim.
2. Finish layout coverage for each tab and support more than one added investment if the eligible-set rules permit it.
3. Recheck the live Purdue tool loop with a fresh authorized call budget. Confirm SEC contact configuration and verify provider behavior before treating an agent demo as a live recording.


## December 9 follow-up and merge verification

- Part A · Question-specific evidence separates portfolio balances and Visa share values. The guard checks rounded figures, metric and case attribution, retries failed sentences, and preserves verified sentences. The final Purdue gpt-oss:120b evaluation scored 11/12 on manual review across 16 paced requests. The committee answer combined the price threshold for reopening research with conditions for a purchase. [Full evaluation](../evidence/agent-live-eval.md) · [Guard rejection log](../evidence/agent-guard-log.jsonl)
- Part B · The Ask AI drawer follows both palettes. Chrome verified it at 1280 pixels and confirmed that the comparison-price label sits above the plot at both 1280 and 1440 pixels. Every tab has Client-view cards in the reference case. Scenario comparisons, the projection band, frontier and sleeve point hovers, and added-investment amounts gained calculation disclosures. The six-asset search allows one addition at a time with the reference funds, and the Add an Investment screen says so. [Browser captures](../evidence/screenshots/ui-v5/)
- Part C · The published branch passed all 51 tests, including the original 49 and both independent recalculations, in a fresh clone without .env. Chrome rendered all eight tabs in both modes and opened Ask AI on every tab. The worktree app was restarted on port 8503. [Test results](../evidence/test-results.json) · [Chrome record](../evidence/screenshots/ui-v5/dec09/browser-checks.json)

### Remaining coverage

Phase 1 remains open. Some numeric references in narrative guides and fixed decision text lack individual interactive notes. Some source metadata, research correlations, and scenario comparison cells describe the method without showing every intermediate operand. The committee phrasing test remains a useful check of semantic accuracy beyond numeric attribution.
