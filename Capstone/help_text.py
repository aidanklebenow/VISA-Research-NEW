"""Plain-English widget help shared across the studio."""

HELP = {
    "portfolio_size": ("starting dollars available for the portfolio", "larger dollar allocations and projected balances", "smaller dollar allocations and projected balances", "$100,000 (Project 2 client case)"),
    "withdrawal": ("dollars taken out at each year-end in Projections", "less money left invested", "more money left invested", "$4,000 (Project 2 client case)"),
    "price": ("the Visa share price you are testing, separate from the financing price", "a smaller discount to value can lower or close the Visa ceiling", "a wider discount can make Visa eligible if the portfolio screen passes", "$402.61 (October 16, 2026 reference close)"),
    "growth_shift": ("extra percentage points added to Visa's activity and other revenue growth every forecast year", "higher cash flows and valuation can open the Visa ceiling", "lower cash flows and valuation can close it", "{default} (Project 1 base case)"),
    "cash_expense_shift": ("extra percentage points added to the cash operating expense ratio", "lower operating margins and valuation can shrink the Visa ceiling", "higher margins and valuation can widen it", "{default} (Project 1 base case)"),
    "wacc_shift": ("extra percentage points added to the discount rate for future cash flows", "positive cash flows are worth less today, which can shrink the Visa ceiling", "positive cash flows are worth more today", "{default} (Project 1 base case)"),
    "terminal_growth": ("assumed growth after Year 5, below the discount rate", "can increase the value of later cash flows", "can reduce the value of later cash flows", "{default} (Project 1 base case)"),
    "annual_growth": ("net revenue growth override for this year", "higher revenue can lift this year's cash flow and the DCF", "lower revenue can reduce both", "{default} (Project 1 year-specific base case)"),
    "annual_margin": ("operating income as a share of net revenue for this year", "more operating income can lift the year's cash flow and valuation", "less operating income can lower both", "{default} (Project 1 year-specific base case)"),
    "maximum": ("the maximum direct Visa weight you are willing to examine", "allows a larger trial if valuation and ETF checks permit it, up to the model's 7% cap", "caps the trial more tightly or disables it at zero", "0.0% (original research case)"),
    "discount": ("minimum price discount to the Visa base valuation", "a more demanding price hurdle can close the Visa ceiling", "a less demanding hurdle can open it", "0.0% (original research case)"),
    "target": ("minimum annual return estimate required for the ETF search", "can change the mix or rule out every portfolio", "can admit lower-return mixes and reopen the Visa review", "7.5% (Project 2 client case)"),
    "volatility_limit": ("maximum annual variation the case allows", "more volatile portfolios can pass", "fewer portfolios pass and the Visa ceiling can close", "10.0% (Project 2 client case)"),
    "reserve": ("minimum weight in SGOV, the Treasury bill reserve", "requires more short-term Treasury bills and can rule out some mixes", "lets the search use less SGOV", "10.0% (Project 2 client case)"),
    "history_months": ("number of monthly returns used for the ETF and Visa estimates", "includes more market history", "emphasizes more recent returns and can change risk, weights, and projections", "60 months (bundled price history)"),
    "funds": ("ETFs the optimizer can use", "include more ETFs to give the search more choices", "exclude an ETF to force its weight to zero while keeping the 60/40 benchmark fixed", "all five ETFs (Project 2 universe)"),
    "fund_cap": ("maximum weight the ETF search allows for this fund", "lets the search put more in the fund", "limits its concentration and can make some mixes infeasible", "100.0% per fund (unrestricted studio search)"),
    "appearance": ("the interface and chart palette", "choose Light for ivory surfaces", "choose Dark for charcoal surfaces", "Dark (studio design)"),
    "sleeve": ("the trial weight funded proportionally from the ETFs", "changes the mixed portfolio's return, volatility, reserve, and illustrated balances", "brings the results closer to the ETF-only case", "0.0% (original ETF-only case)"),
    "provider": ("the service that selects supported facts in Ask the Analyst", "choose an available Purdue or OpenAI provider to generate answers", "choose No AI for the built-in suggested answers", "Purdue if configured, otherwise No AI (local environment)"),
    "output": ("the form of the analyst response", "choose Committee report for strengths, risks, and mandate coverage", "choose Question for two to four cited sentences", "Question (studio view)"),
    "question": ("the question about the current studio case", "add detail to focus the answer on a specific result", "use a suggested question for a quick cited answer", "blank (studio view)"),
    "source": ("the public source name, date, and link", "add enough detail to identify the filing or release", "shorten the label while keeping it identifiable; edits clear verification", "blank (Evidence Review)"),
    "excerpt": ("an exact passage for the quote check", "add relevant public context to improve the review", "use a shorter verbatim passage; edits clear the prior review", "blank (Evidence Review)"),
    "response": ("the raw JSON from the evidence model", "include the quote, mechanism, and diligence question fields", "remove formatting added outside the JSON; edits clear verification", "blank (Evidence Review)"),
    "verified": ("your confirmation that the source supports the interpretation", "check it after reviewing both the quote and the mechanism", "uncheck it if the inference needs more evidence", "unchecked (Evidence Review)"),
}


def help_for(key, default=None):
    what, raise_it, lower_it, source = HELP[key]
    return f"What it is: {what}. Raise it: {raise_it}. Lower it: {lower_it}. Default: {source.format(default=default)}."

# The valuation tables and analyst use the same glossary.
GLOSSARY = {
    "Revenue": "Net revenue equals payments and service revenues less incentives. It is the starting point for operating profit and the cash flows valued in the DCF.",
    "Growth": "Year-over-year change in modeled net revenue. It changes the revenue base for future cash flows.",
    "Operating income": "Revenue less operating expenses, before interest and tax. It is the starting point for unlevered after-tax operating profit.",
    "Margin": "Operating income divided by net revenue. Higher margin at the same revenue raises NOPAT and can lift the DCF.",
    "Taxes": "Modeled unlevered cash tax on operating income. It reduces NOPAT.",
    "NOPAT": "Operating income less modeled unlevered tax. It is the after-tax operating profit used to calculate FCFF.",
    "D&A": "Depreciation and amortization recognized in operating income. The DCF adds it back because it is noncash in the period.",
    "Capex": "Capital expenditures. Cash reinvestment is deducted when calculating FCFF.",
    "Change in NWC": "Change in net working capital from the prior period. It is subtracted from FCFF, so a negative value releases cash.",
    "FCFF": "Free cash flow to the firm equals NOPAT plus D&A minus Capex minus the change in NWC. It is discounted at WACC to calculate enterprise value.",
    "Discount factor": "One divided by (1 + WACC) to the power of the period. It converts that year's FCFF into today's dollars.",
    "PV": "FCFF multiplied by the discount factor. Explicit-period PV plus terminal PV equals enterprise value.",
    "Enterprise value": "Present value of the explicit operating cash flows and terminal value. It is the starting point for the equity bridge.",
    "Net non-operating adjustments": "The combined effect of excess cash and eligible securities less debt and other claims. It converts enterprise value to equity value.",
    "Equity value": "Enterprise value plus net non-operating adjustments. This is the amount attributable to equity holders.",
    "Diluted economic shares": "The economic share count used as the denominator in the per-share calculation.",
    "Value per share": "Equity value divided by diluted economic shares. It is the price comparison point in the sleeve screen.",
    "WACC": "Weighted average cost of capital. It discounts the firm's cash flows to present value. A higher WACC generally reduces the value of positive cash flows.",
    "Terminal growth (g)": "The cash flow growth assumption after Year 5. It must be below WACC for the perpetuity formula to be valid.",
    "Terminal PV share": "Present value of terminal cash flows divided by enterprise value. It measures how much of the valuation depends on the years after the explicit forecast.",
    "Price premium to base": "Comparison price divided by base DCF value, less one. It shows how far price sits above or below base value.",
    "Reverse DCF growth": "Annual net revenue growth implied by the comparison price when the other modeled assumptions stay fixed.",
    "Average modeled growth": "Arithmetic mean of the five annual pro forma revenue growth rates. It provides context for the growth implied by price.",
    "Volatility": "Annualized standard deviation of modeled portfolio returns from the selected historical window. It measures the size of typical swings in the input history.",
    "Correlation": "A unitless measure of how monthly returns move together. It is used with volatility to estimate covariance and portfolio risk.",
    "60/40": "The fixed benchmark holds 60% VTI and 40% IEF and uses the same historical window as the ETF search.",
    "ETF": "An exchange-traded fund holds a basket of investments. Portfolio weights describe allocations to the funds.",
    "Lognormal range": "The projected ending balance multiplied by exp(± historical annual volatility × square root of the elapsed years). It is an illustration under a distribution assumption.",
    "Issuer look-through": "Adds direct exposure to the same issuer’s exposure inside funds. The studio requires dated ETF holdings to verify this constraint.",
}
