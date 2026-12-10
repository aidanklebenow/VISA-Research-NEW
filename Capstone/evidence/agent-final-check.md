# Live Ask AI verification

December 10, 2026 · Purdue GenAI Studio · `gpt-oss:120b` · Chrome on localhost:8501.

The provider calls were paced by the app at a minimum four-second interval. The recorded examples are the accepted browser replies. [Screenshots](screenshots/final-qa/)

## Why is so much in SGOV?

**Answer**

SGOV makes up the bulk of the portfolio. It provides cash for the scheduled $4,000 withdrawal and reduces reliance on selling stocks.

**In depth**

SGOV accounts for 55.00% [E3] of the portfolio. It holds short‑term Treasury bills that serve as a reserve for the planned $4,000.00 [E5] annual withdrawal. The reserve lets the portfolio meet withdrawals without selling equities, which helps keep volatility low. The optimizer therefore chose the mix with the lowest estimated volatility (6.80% [E8]) while still targeting a 7.50% annual return.

Sources (3)

## Why is the Visa ceiling 0%?

**Answer**

Visa's comparison price is above what the model says a share is worth, so the price screen blocks a trial. The selected trial limit is also zero, a separate input from the price screen.

**In depth**

The Visa research allocation ceiling is 0.00% [E3]. The comparison price per share is $402.61, above the modeled base value of $267.46. Since the comparison price exceeds the base value, the price screen blocks the trial. The active Visa trial maximum is set to zero, a separate input that prevents any allocation.

Sources (1)

## Explain my portfolio like I'm new to investing.

**Answer**

Your portfolio starts with $100,000, split 55% into a Treasury‑bill fund, 30% into a US‑stock fund, and 15% into an international‑stock fund. It aims for about 7.5% annual return and expects modest volatility of 6.8%. It plans a $4,000 yearly withdrawal and projects a five‑year ending balance between $103,368.78 and $140,092.10.

**In depth**

The Treasury‑bill reserve (SGOV) holds short‑term Treasuries, which help fund withdrawals and soften market swings. [E4] VTI holds US stocks, giving you growth exposure to the domestic market. VXUS holds stocks outside the US, providing international diversification. Assuming a 7.5% [E10] annual return with 6.8% volatility, after a $4,000 [E9] yearly withdrawal the portfolio’s five‑year ending balance is estimated between $103,368.78 and $140,092.10.

Sources (3)

## How sensitive is Visa's value to WACC and g?

**Answer**

Visa’s modeled share price rises when WACC falls and/or terminal growth (g) rises, and falls when WACC rises and/or g falls. Dropping WACC from 10.7% to 6.7% while keeping g at 2% raises Visa’s value per share from $183.63 to $347.48.

**In depth**

At a WACC of 6.7% [E7] and g of 2.00%, the model values Visa at $347.48 per share. If g is increased to 4.00% while WACC stays at 6.7%, the value jumps to $529.43 per share. Conversely, a higher WACC of 10.7% with g at 2.00% reduces the value to $183.63 per share. Raising g to 4.00% at the same 10.7% WACC modestly lifts the price to $212.95 per share. These outcomes follow the principle that a higher WACC lowers Visa’s worth (E1, E27) and a higher terminal growth rate raises it (E2, E24). The model currently uses a WACC of 8.74%.

Sources (1)

## What would change the committee's decision?

**Answer**

The committee would review the ETF mandate if rebalancing cannot produce a mix that meets its return and risk limits. A lower Visa price reopens research, and an actual purchase still needs a separate mandate amendment.

**In depth**

Visa trading at or below $267 [E3] reopens research. An actual Visa purchase still needs a separate amendment to the ETF-only mandate. Portfolio volatility above 10% calls for trimming equity within the approved bands. SGOV below 10% triggers immediate rebalancing to restore the cash reserve. Estimated return below 7.50% calls for re-optimizing the mix within the approved bands. If no mix meets the return and risk checks, the committee reviews the mandate after receiving a mandate-review memo.

Sources (1)

## Help me understand the current case on the Portfolio tab.

**Answer**

The portfolio is 55% SGOV, 30% VTI, and 15% VXUS. It targets a 7.5% annual return with about 6.8% volatility.

**In depth**

VTI makes up 30% [E2] for broad U.S. market growth potential. VXUS contributes 15% to provide international diversification. Overall the mix is projected to earn 7.5% [E4] per year. The expected volatility is 6.8%, though past performance does not guarantee future results. SGOV accounts for 55.00% of the portfolio.

Sources (2)

## Help me understand the current case on the Valuation tab.

**Answer**

The model estimates what each Visa share could be worth from future cash flows. The selected comparison price is above the modeled value, so the price screen blocks a research trial.

**In depth**

The base case valuation is $267.46 [E3] per share. The low‑case estimate is $179.08 and the high‑case estimate is $374.73. Visa's comparison price is $402.61 per share. Visa's WACC is 8.74%.

Sources (1)

The seven distinct checks used ten submitted browser prompts including the focused corrections. The app spaces Purdue requests by at least four seconds. The provider may also receive a bounded repair request when a figure fails the guard.
