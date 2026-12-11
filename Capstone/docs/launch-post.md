I used OpenAI Codex to build and test the software, Claude to plan, review and independently check my numbers and revise my draft of this post, and Purdue GenAI Studio (gpt-oss:120b) inside the app for source review. The analysis and the decisions are mine. This is education, not investment advice.

# Portfolio Trust: When a Great Company Isn't a Good Buy

Would you make room for Visa in a client's portfolio if the stock cost more than even your most optimistic valuation? That was the question behind my capstone for AI Finance Applications at Purdue University.

## The problem

I built Portfolio Trust for a hypothetical investment committee overseeing a $100,000 ETF-only account with a five-year horizon and $4,000 in annual withdrawals. The mandate targets a 7.5% annual return, caps annual volatility at 10%, keeps at least 10% in Treasury bills and limits exposure to any one company to 7%. A direct stock position would also require a mandate amendment.

The withdrawals make early losses especially costly. The client still needs cash when the account is down, so a bad first year can permanently shrink what's left.

## What I built

I combined my Project 1 Visa valuation and my Project 2 ETF portfolio in one web app. The valuation sets the maximum Visa weight eligible for research. The app then recalculates expected return, volatility and the Treasury-bill reserve as the weights change, and it checks every mix against the mandate before any decision.

Python handles all of the financial calculations. An Ask AI panel uses Purdue GenAI Studio's gpt-oss:120b model to explain the results in plain English and show its sources. It never changes a number. I tested a second Purdue model, Gemma, first, but it broke the required answer format and made up a motive that wasn't in the evidence, so I dropped it. Anyone can run the core app from the README on a Mac or Windows computer without an API key.

## What the results showed

My base case valued Visa at $267.46 per share, with a range of about $179 to $375. The October 16 reference close of $402.61 was about 50% above my base value and higher than even my high case. Holding my other assumptions fixed, that price implied about 19.5% annual growth, compared with about 9.8% in my base case. At that price, the ceiling for a direct Visa position was 0%.

The ETF mix of 55% SGOV, 30% VTI and 15% VXUS modeled a 7.50% annual return and 6.80% annual volatility, compared with 7.17% and 11.51% for a 60/40 benchmark. It earns slightly more with much less risk.

My decision was to keep the ETFs, put Visa on the watchlist and approve the app for research and screening only, not trading.

## How I checked the AI

During a live test, Ask AI described $267.46 as the portfolio's value per share. My guard blocked the answer, because that figure is Visa's value per share, not the portfolio's. The guard compares every number the model writes against the app's verified facts and rejects anything it can't trace.

I also tested my own judgment. With the AI tools closed, I committed a prediction to GitHub before raising the risk-free rate by one percentage point. I expected Visa's value to fall to about $232 with no change to the decision. The model returned $226.91, the Visa ceiling stayed at 0%, and the decision held. I got the direction and the decision right. I missed by about $5 because the terminal value reacted more than I expected.

The most useful check came from a person. My classmate Drew's cold run kept me from submitting a Windows launcher that failed on a fresh setup. The launcher had passed my local tests, but Drew's laptop didn't have the Python 3.14 version the app required. Once he installed it, PowerShell exposed a second problem by stripping quotes from the inline Python. We fixed the launcher to call a Python file directly, and Drew reached the Overview in about ten seconds on the same laptop. If I hadn't asked him to try it, I wouldn't have seen either failure.

That changed how I think about building with AI. Codex fixed the launcher quickly once I gave it Drew's error, but a passing test on my machine couldn't tell it what was on his. Someone had to follow the instructions on another computer. "Done" from an AI isn't proof. A test by a person is.

## What the system can support

The results have limits. The app fully values only Visa; other tickers can be screened but not valued. The ETF mix clears the return target by just 0.13 basis points, about $1.33 a year on the starting balance, and only 11 of 26 mixes in the narrowed allocation bands pass the modeled checks. I also can't yet verify the 7% single-company limit across funds without dated ETF holdings, so that is what I'd add next.

For now, I'd reopen Visa research at $267 or below, rebalance if volatility rises above 10% or SGOV falls below 10%, and recheck expected return every quarter.

## Try the project

You can run the app from the [GitHub repository and setup guide](https://github.com/aidanklebenow/VISA-Research-NEW/tree/capstone-v2/Capstone), and watch the three videos:

- [Video 1: How I built the AI](https://www.youtube.com/watch?v=q0WoXl5MfK4)
- [Video 2: Technical overview](https://www.youtube.com/watch?v=02FUeXcbsb8)
- [Video 3: Committee presentation](https://youtu.be/ECNLVa2lWjQ)
