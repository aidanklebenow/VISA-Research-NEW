# Locked Changed-Input Record

Lock timestamp: 2026-12-08 19:33:39 EST
Starting commit: `4d8c443e72f2cef28ec698d9683f8d67123e07a0`
Pre-run GitHub commit: `0e28f19ed39552f854b3db95dce6501cd8a1f64e`

## Before Running With AI Off

I will change risk_free from 0.0509 to 0.0609.

I think Visa's value per share will go down from $267.46 to about $232.00.

Why: Stress-testing a 100-basis-point rate shock above the 5.09% baseline risk-free rate increases WACC from 8.74% to roughly 9.74%, which discounts both the 5-year explicit free cash flows and the terminal value (76.1% of total PV) at a higher rate and lowers intrinsic equity value.

I think the Visa ceiling will stay at 0% because Visa already trades at $402.61 (+50.5% above the $267.46 base value), so lowering the intrinsic value further keeps Visa well outside the allocation threshold.

I think the committee decision won't change because the portfolio remains anchored in 55% SGOV / 30% VTI / 15% VXUS and Visa stays on the watchlist rather than entering the portfolio.

How sure I am: high, because the risk-free rate flows directly into WACC in the DCF engine and a +100 bps higher discount rate mathematically reduces present value while keeping Visa's valuation below its market price.

## After Running With AI Off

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

### AI-Off attestation

I self-report that I completed my initial prediction thinking without external AI assistance. Codex assistance was limited to transcribing and formatting text, running the local Streamlit and audit commands, verifying and documenting the audit results, and managing Git commits and pushes. This attestation covers my initial prediction thinking. The available evidence does not independently verify the AI state during the original run.
