I used OpenAI Codex to build and test the software, Claude to plan, review and independently check my numbers, and Purdue GenAI Studio (gpt-oss:120b) inside the app for source review. The analysis and the decisions are mine. This is education, not investment advice.

# Investment Committee Memorandum

## Mandate background

My Lab 13 Project 2 mandate draft specifies a 7.5% net annualized return target over five years, a minimum 10% short-duration Treasury reserve and a 7% single-issuer cap. It asks for the withdrawal schedule. My Project 2 memo supplies the $100,000 opening account and $4,000 annual distribution, taken quarterly, and 10% annual volatility ceiling. It implements the minimum reserve in SGOV. The 7% cap applies on a look-through basis and requires dated fund holdings. [Lab 13 mandate draft](https://github.com/aidanklebenow/VISA-Research-NEW/blob/6062b639d81f38c1ee2f038e6c0f9e2199f46168/lab-13/Lab13_summary.md#7-project-2-client-mandate-draft) · [Project 2 decision memo](https://github.com/aidanklebenow/VISA-Research-NEW/blob/630cd0edd72ea67e226950c3d6a5beb65e4de91a/Project-2/docs/decision-memo.md)

A 10% annual volatility cap fits this client because taking $4,000 a year ($1,000 quarterly) creates sequence-of-returns risk where large early drawdowns permanently impair principal. At 10% volatility, a 1-in-40 bad year (expected return minus two standard deviations) limits the drop to roughly 12.5% (leaving about $83,500 after the $4,000 withdrawal), whereas taking 60/40 risk (11.5% volatility) exposes the client to roughly a 15.9% drop (~$80,150 remaining) for a lower 7.2% expected return.

## Edition A/B boundary

My pre-Capstone baseline consists of my completed Project 1 Visa DCF valuation and Project 2 client ETF portfolio work (each with its own disclosed AI use), while all Capstone-specific AI-assisted development begins with the Capstone application build using OpenAI Codex, Claude, and Purdue's GenAI Studio. I did not create a separate Edition A app during the Nov 19–24 window—when I emailed Dr. Z to check whether Edition A was a separate submission, he replied referencing the prior night's lecture clarifying how the project structure works. Per the Capstone brief ("Edition A and Edition B are yours to keep and compare; neither is submitted"), neither edition is submitted, and this statement documents the exact boundary between my prior baseline work and the AI-assisted Capstone build.

## Committee Decision

### 2. Investment action: Keep the ETFs and place Visa on the watchlist

I would keep the 55% SGOV / 30% VTI / 15% VXUS allocation and place Visa on the watchlist. At the project's reference price of approximately $403, Visa trades about 50% above my $267 base valuation and above the $375 upper valuation estimate. The app assigns Visa a 0% allocation at that price, consistent with Project 1's "Do Not Initiate" conclusion. The ETF portfolio has an estimated 7.50% return and 6.8% volatility, with all currently implemented checks passing. Those estimates support retaining the allocation, although the return estimate barely meets the target.

### 3. System-use vote: Approve for research and screening

I vote to approve the app for research and screening use only. The app connects valuation to portfolio sizing, runs from the README without keys, and has passed all automated tests. These results support its usefulness as a research tool, but they do not establish that its financial assumptions are correct or that every client constraint is fully verified. In particular, the app cannot yet measure single-company exposure through the ETFs, and its portfolio estimates rely on historical returns. Before considering approval for trade decisions, I would require dated ETF holdings data, a tested look-through exposure check, and review of the portfolio's sensitivity to less favorable return assumptions. Direct Visa ownership would also require a mandate change.

### 1. Mandate: Visa as a research scenario only

I choose (b): Visa as a research scenario only. The Project 2 client has an ETF-only mandate, so adding a direct Visa position would require a separate change to that mandate. The app can demonstrate how Visa would affect portfolio return and risk, but a passing scenario does not authorize a purchase. I will retain the existing requirements: a 10% volatility limit, at least 10% in SGOV, a 7% single-company exposure cap including ETF holdings, and $4,000 in annual withdrawals. The $100,000 account size, $4,000 annual ($1,000 quarterly) withdrawal, and 10% volatility ceiling come from my Project 2 client memo, while the 7.5% return target, ≥10% Treasury bill reserve, and 7% single-issuer cap come from my Lab 13 mandate specification.

### 4. Decision range: Maintain the ETF bands and a conditional research ceiling

I will use $179–$375 per share as Visa's valuation range, $267 as the base estimate, and $129 as the downside stress case. Visa's allocation remains 0% today. For research scenarios, I would allow a ceiling of up to 5% only when the app's valuation rule makes Visa eligible and every portfolio constraint can be verified. The demonstration of 5% at $165 illustrates that conditional outcome; it does not establish that every price below $267 permits a 5% allocation. Approved allocation bands are narrowed to SGOV 50%–55%, VTI 30%–45%, VXUS 0%–15%, IEF 0%–5%, and LQD 0%–5%, and any proposed mix inside those ranges must also pass the ≥7.5% expected return, ≤10% volatility, and ≥10% T-bill reserve checks because no mix above 55% SGOV can reach 7.5% and 15 of the 26 combinations inside the narrowed bands still fall short of the return target. Any actual Visa purchase would still require explicit permission to move beyond the ETF-only mandate.

### 5. Key risks: Valuation uncertainty, a thin return cushion, and incomplete exposure checks

My three principal risks are valuation uncertainty, the portfolio's thin expected-return cushion, and incomplete look-through exposure measurement. First, the gap between Visa's $403 reference price and my $267 base value is substantial, but the valuation depends on assumptions that could be wrong; it does not prove that the market price will fall. Second, the portfolio's 7.50% estimated return only meets the 7.5% target and draws on the project's strong 2021–2026 stock-return period, so weaker future performance could produce a shortfall. Third, without dated ETF holdings, the app cannot confirm whether a hypothetical direct Visa position plus indirect ETF exposure would remain below the 7% company cap. This missing check limits what the committee can conclude from a passing scenario.

### 6. Reversal trigger: A measurable price threshold and verified portfolio compliance

I would reopen Visa research if its price reaches $267 or below, using updated financial information to confirm that the base valuation remains defensible. That threshold triggers a review rather than an automatic purchase. I would consider a hypothetical position of up to 5% only if the app permits it, dated holdings data confirms total Visa exposure stays within 7%, and the portfolio passes every other requirement. An actual investment would additionally require a mandate amendment. Visa trading at or below $267 reopens research; portfolio volatility rising above 10% triggers trimming equity exposure within the narrowed Decision 4 bands (shifting toward IEF/LQD up to 5% or SGOV up to its 55% ceiling) and escalating a mandate review to the committee if no compliant mix holds volatility ≤10% and return ≥7.5%, while SGOV falling below 10% triggers an immediate rebalance to restore the mandate's cash reserve floor. If re-estimated expected portfolio return falls below 7.50% (eliminating our thin 0.13 bp buffer inside the app's "Within 25 bp" cushion monitor), checked quarterly alongside each $1,000 withdrawal, I will re-optimize weights within the narrowed Decision 4 bands subject to passing the ≥7.5% return, ≤10% volatility, and ≥10% T-bill reserve checks, and bring a mandate-review memo to the committee if no compliant mix reaches 7.50%.

### 7. Committee ask: Approve the allocation, watchlist, and research scope

I ask the committee to approve the 55% SGOV / 30% VTI / 15% VXUS allocation, the narrowed allocation bands (50%–55% SGOV ceiling) with mandatory return, volatility, and reserve pass checks, keeping the ETF-only mandate with Visa on the watchlist at a 0% ceiling until price reaches $267 or below, approving the app strictly for committee research and screening rather than trading, the quarterly return-shortfall and risk triggers, and collecting underlying ETF holdings data to verify the 7% single-issuer cap.

## Model Evidence

The October 19 Visa model estimates $267.46 per share versus the October 16 reference close of $402.61. At that comparison price the direct Visa review cap is zero. The October 30 ETF case selects 55% SGOV, 30% VTI and 15% VXUS, with 7.50% estimated annual return and 6.80% estimated annual volatility. Trial Visa allocations change the weights proportionally and recalculate historical portfolio risk using 60 common months of Visa and ETF returns. Five-year compounded growth, withdrawal sustainability and full issuer look-through clearance remain unverified. [Executed baseline](../evidence/base-case.json) · [Data card](data-card.md)
