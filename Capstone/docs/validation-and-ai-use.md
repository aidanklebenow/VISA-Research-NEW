# Validation And AI Use

## Sources And Interface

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

## Automated Checks

All 13 tests passed on December 6, 2026 using the fresh Python 3.14 environment outside iCloud. They cover the baseline, scaled sizing and ETF veto, missing and invalid inputs, synchronized allocation and risk, invalid sensitivity cells, issuer exposure arithmetic, AI guard behavior, and a key-free Streamlit scenario. Chrome rendered every section of the December 6 README cold clone with provider variables unset. The $165 and $220 prices and 100% ETF target are development cases. [Original tests](../tests/test_capstone.py) · [Integrated tests](../tests/test_v2.py) · [Reserved inputs](reserved-inputs.md)

## AI Use And Effective Challenge

OpenAI Codex assisted with architecture, code, tests, and class materials on December 1, 2026. The development tests accept the inherited numbers and reject a fabricated quote. The synthetic quote test demonstrates the guard on a known bad input.

The [manual AI evidence record](../evidence/ai-manual-review.json) preserves the exact prompt and unedited Codex response for the Visa FY2025 filing excerpt. The quote passed the automated check. Comparing it with the filing narrowed the use of the response. Incentives offset some revenue growth, but the short excerpt alone does not establish how accounting recognition maps to cash-payment timing. The response supplies a diligence question, with no adjustment to valuation or weights. The Purdue account route uses the same prompt and guard. Credentialed execution requires a Purdue key and an account model ID. [Visa FY2025 filing](https://www.sec.gov/Archives/edgar/data/1403161/000140316125000089/v-20250930.htm) · [Purdue GenAI Studio API](https://docs.rcac.purdue.edu/services/genai/api/)

## Locked Changed-Input Record

- [AIDAN TO DECIDE] Timestamp and starting code commit
- [AIDAN TO DECIDE] Input, unit, original and changed values
- [AIDAN TO DECIDE] Finance reasoning, predicted direction and decision effect
- [AIDAN TO DECIDE] Immutable pre-run GitHub commit
- [AIDAN TO DECIDE] AI-off execution evidence, actual results and decision effect
- [AIDAN TO DECIDE] Reconciliation and explanation
