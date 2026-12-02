# Visa Portfolio Review

The tool connects Visa's discounted cash flow to the decision to examine a direct Visa position. Project 1 supplies the financial statements, cash flows, cases and reverse DCF. Project 2 supplies the adjusted ETF prices, the five-fund search and the original mandate limits.

```mermaid
flowchart LR
    D[Visa DCF and comparison price] --> G[Valuation weight limit]
    E[ETF allocation engine] --> C[Portfolio comparison]
    G --> C
    C --> R[Return risk and mandate checks]
    R --> A[Evidence and committee review]
```

The base financing market price remains fixed when the comparison price changes. Growth, cash expense margin, WACC shift and terminal growth are separate scenario controls. The original underwriting inputs in the reserve list are protected for the AI-off record.

Borrowed from matvix90's MIT robo-advisor design: mandate intake, allocation checks and committee review. The finance engines remain the Project 1 and Project 2 engines. A real estate sleeve could test whether listed property diversifies the portfolio after accounting for existing ETF real-estate exposure. It would require a synchronized price series, holdings and a mandate decision.
