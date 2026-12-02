# Data Card

The ETF snapshot contains USD adjusted closing prices from September 2021 through September 2026. Visa uses Yahoo Finance USD monthly adjusted close downloaded December 1, 2026. Prices are matched by calendar month with no imputation. The app uses bundled data and does not fetch prices on launch. [ETF provenance](../data/price-sources.json) · [Visa source](https://query1.finance.yahoo.com/v8/finance/chart/V?interval=1mo&range=10y) · [Aligned prices](../data/prices-with-visa.csv)

Annual return is 12 times the historical arithmetic monthly average. Sample covariance is annualized by multiplying by 12, and portfolio volatility is the square root of the weighted covariance sum. Taxes, transaction costs and changes in correlations are outside the calculation. Full issuer clearance needs dated, mapped holdings across the funds.

SGOV holds short Treasury bills. IEF holds intermediate Treasuries. LQD holds investment-grade corporate bonds. VTI holds broad U.S. stocks. VXUS holds broad non-U.S. stocks. Visa represents one payments-network issuer.
