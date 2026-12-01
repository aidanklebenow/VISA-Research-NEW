# Validation And AI Use

## Sources And Interface

| Claim | Source and date | Component and convention | Evidence and reversal |
| --- | --- | --- | --- |
| Visa base value $267.46 versus reference $402.61 | Project 1 source register, Oct 19 valuation anchor and Oct 16 close | Five years of company cash flows, USD per share at a fixed financing basis | Known-answer test. Recheck after a material price, business or financing change. |
| 55% SGOV, 30% VTI, 15% VXUS | Project 2 price archive, Oct 30 snapshot | Annual historical estimates and 5-point search grid, long-only and fully invested | Known-answer test reproduces 7.50% return and 6.80% volatility. Recheck with refreshed common history. |
| A favorable price can open review, with an investment veto | Output of both models | Compare USD per economic share, then apply ETF constraints and the user-entered maximum weight | Development price-flow and contradiction tests. A failed portfolio gate restores a zero cap. |
| Qualitative evidence can clear a diligence step | Dated public excerpt and the AI output | Exact quote and manually verified interpretation; no AI-written sizing | Source check and guarded advancement test. Remove verification when the source or response changes. |

The price in the sidebar is an independent scenario comparison, with the October 16 price retained inside the Project 1 financing calculation. The model and portfolio use distinct as-of dates. Both are labeled, with no same-date or live-trading claim. The review cap is a portfolio percentage for investigation. The allocation engine calculates only the five-fund mix, and does not establish risk for those funds with a Visa sleeve.

## Three Failure Modes

| Priority | Failure | Consequence | Check before use |
| --- | --- | --- | --- |
| 1 | Stale or inconsistent Visa reference price or valuation | Eligibility could change | Reconcile the price, valuation date, USD per share and share basis. |
| 2 | ETF holdings already include Visa | Direct and indirect exposure could exceed a concentration limit | Obtain dated holdings and calculate total Visa exposure and portfolio risk. |
| 3 | An AI response makes a plausible claim from an exact but incomplete quote | A case could move forward on weak evidence | Check the full filing context and separate an open question from a verified financial fact. |

## Automated Checks

Seven checks cover the original Visa and ETF numbers, a price change through the portfolio gate, an ETF veto despite a favorable price, missing data, impossible requests, and the effect of a rejected AI response on advancement. The manually entered $220 scenario and a 100% ETF target are development cases. See [reserved input controls](reserved-inputs.md) for the untouched changed-input choices.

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
