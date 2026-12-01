# Integration Plan

The committee needs two answers. What should it do about a direct Visa position, and should it approve, revise, defer, or reject this system for decision use? Aidan supplies both decisions and the mandate.

| Design | Data flow and committee question | Strengths and limitations | Build time and tier fit |
| --- | --- | --- | --- |
| Valuation and portfolio gates | Send Visa's estimated value and reference price to an eligibility rule. Pass the resulting cap into the investment review alongside Portfolio Trust's risk check and a guarded AI evidence review. Decide whether to advance Visa for portfolio diligence or retain the ETF baseline and decide whether to authorize the system. | Clear causal path and easy failure test. A positive cap is permission to investigate. Sizing a trade still requires Visa's portfolio risk and overlapping holdings. | 2–4 hours for a first version. Strong evidence of integration if the AI challenge and closed-loop test are demonstrated. |
| Joint optimizer | Add aligned Visa returns to Portfolio Trust, constrain Visa by the valuation gap, and reoptimize all weights. Decide between the ETF baseline and a funded Visa overlay and vote on system use. | Can show opportunity cost and risk directly. Needs matched price history, look-through concentration, a defensible Visa return assumption, and more validation. | 6–10 hours plus sourcing. Strong potential evidence if data and assumptions survive challenge. |
| Downside budget | Translate a Visa downside value into a modeled loss per dollar invested. Limit the sleeve by the portfolio loss budget and check drawdown evidence. Decide whether to accept any modeled capital at risk and whether to authorize the system. | Easy to explain in dollars. A single issuer scenario only measures one part of portfolio downside and depends heavily on scenario design. | 4–6 hours plus downside validation. Strong potential if loss definitions and a cross-component stress are defensible. |

Use the first design. It creates a material, testable link without manufacturing expected returns or declaring a portfolio including Visa safe. The app reports a zero review cap when the price clears the valuation threshold in the wrong direction or the ETF case fails its risk checks. A favorable price enables review only within the user-entered maximum. A source-linked AI evidence review governs whether that positive-cap case can advance to portfolio diligence. An AI response has no write access to inputs, weights or prices. The local portfolio baseline stays intact.

The public repository does not provide the tier cutoffs. These assessments describe strength of evidence, without assigning a course rank.

```mermaid
flowchart LR
    V[Visa discounted cash flow] --> G[Price versus estimated value]
    G --> C[Maximum Visa weight for review]
    P[Portfolio Trust fund allocation and risk] --> C
    C --> D[Portfolio diligence gate]
    E[Dated public evidence] --> A[AI evidence review and output guard]
    A --> D
    D --> H[Committee action and system-use vote]
```

Project 1 source is the complete local copy under `/Users/aidanklebenow/Documents/Courses/FIN 43900 - AI Finance Applications /AidanKlebenow/Project-1/Project-1/`. It contains `src/visa_model.py` and `src/analysis.py`. Project 2 code and data come from the published readiness commit `bf1cd1b`. The five original exchange-traded funds and the 60/40 comparison stay available. Project 2's separate stress and sensitivity utilities carry over for development use.

A real-estate extension could compare a listed real estate investment trust sleeve against a direct Visa sleeve under the same committee rules. Keep it optional. Real estate exposure, interest-rate risk, and leverage should have their own evidence before a comparison.
