"""Question-specific evidence assembled from the active case and research tools."""
import re

import json
from pathlib import Path

from investment_research import added_candidate, research_ticker
from studio_analysis import project_balance

def dollars(value):
    return f"${value:,.2f}"


def initial_facts(question, result, inputs, catalog):
    # Import at call time because these tools use the grounding layer.
    from portfolio_agent import case_evidence, catalog_evidence, run_what_if, screen_funds

    q = question.casefold()
    if not result or not {"size", "withdrawal", "history_months"} <= inputs.keys():
        return [], []
    rows, steps = [], []
    candidate = result["candidate"]

    def add(text, tab="Portfolio", anchor="etf-allocation"):
        rows.append(case_evidence(text, tab, anchor))

    def portfolio(mix, label="Portfolio"):
        add(f"{label} estimated annual return is {mix['expected_return']:.2%}.", anchor="frontier")
        add(f"{label} estimated annual volatility is {mix['volatility']:.2%}.", anchor="frontier")

    def visa(text):
        add(text, "Valuation", "visa-cases")

    def committee(text):
        add(text, "Committee", "committee")

    def catalog_fact(key):
        if fact := catalog.facts.get(key):
            rows.append(catalog_evidence(fact))

    def balance(case, label, field, label_field):
        if case[field] is not None:
            add(f"{label} year-five projected ending balance, {label_field}, is {dollars(case[field])}.",
                "Projections", "projection-chart")

    def what_if(changes):
        steps.append({"tool": "run_what_if", "inputs": changes, "result": "Compared the active and hypothetical cases"})
        return run_what_if(result, inputs, changes)

    matched = True
    if "current case on the valuation tab" in q:
        visa("Plain-language framing: The model estimates what each Visa share could be worth from future cash flows.")
        if result["price"] > result["value"]:
            visa("Plain-language framing: The selected comparison price is above the modeled value, so the price screen blocks a research trial.")
        else:
            visa("Plain-language framing: The selected comparison price is one input to the research screen, and a trial still has to satisfy the other checks.")
        visa(f"Visa's modeled base value is {dollars(result['value'])} per share.")
        visa(f"Visa's comparison price is {dollars(result['price'])} per share.")
        visa(f"Visa's modeled low case is {dollars(result['low'])} per share.")
        visa(f"Visa's modeled high case is {dollars(result['high'])} per share.")
        visa(f"Visa's WACC is {result['wacc']:.2%}.")
        catalog_fact("visa.discount")
    elif "current case on the portfolio tab" in q and candidate:
        for ticker, weight in zip(result["tickers"], candidate["weights"]):
            if weight:
                add(f"The portfolio weight in {ticker} is {weight:.2%}.")
        portfolio(candidate)
        add("Historical return and volatility estimates do not guarantee future results.")
    elif "withdraw" in q and (amount := re.search(r"\$\s*([\d,]+)", q)) and "what if" in q:
        withdrawal = float(amount[1].replace(",", ""))
        cases = what_if({"withdrawal": withdrawal})
        add(f"Hypothetical annual withdrawal is {dollars(withdrawal)}.", "Projections", "projection-chart")
        for label, case in cases.items():
            balance(case, label, "Year 5 low", "lower estimate")
            balance(case, label, "Year 5 high", "upper estimate")
    elif ("interest rates rise" in q or "rates up" in q) and (rate := re.search(r"(\d+(?:\.\d+)?)\s*%", q)):
        assumptions = result["visa"]["inputs"]
        new_rate = assumptions["risk_free"] + float(rate[1]) / 100
        cases = what_if({"risk_free": new_rate})
        add(f"The active risk-free rate is {assumptions['risk_free']:.2%}.", "Valuation", "Risk-free rate")
        add(f"The hypothetical risk-free rate is {new_rate:.2%}.", "Valuation", "Risk-free rate")
        for label, case in cases.items():
            visa(f"{label} Visa base value per share is {dollars(case['Visa value'])}.")
            visa(f"{label} weighted average cost of capital (WACC) is {case['WACC']:.2%}.")
    elif "research" in q and (symbol := re.search(r"\b[A-Z]{2,6}\b", question)):
        ticker = symbol[0]
        record = research_ticker(ticker)
        from portfolio_agent import research_evidence
        rows.append(research_evidence(record, result, inputs))
        comparison = added_candidate(record, inputs)
        steps.extend([
            {"tool": "research_ticker", "inputs": {"ticker": ticker}, "result": "Retrieved dated fund evidence"},
            {"tool": "compare_research_allocation", "inputs": {"ticker": ticker}, "result": "Compared the active and expanded eligible sets"},
        ])
        if comparison["candidate"]:
            weight = comparison["candidate"]["weights"][-1]
            add(f"With {ticker} eligible, its research allocation is {weight:.2%}.")
            portfolio(comparison["candidate"], f"Portfolio with {ticker} eligible")
            if candidate:
                portfolio(candidate)
        else:
            add(f"The expanded set with {ticker} has no qualifying allocation under the current constraints.")
    elif "bond etf" in q and candidate:
        criteria = {"category": "bond", "max_cost": .001, "max_volatility": candidate["volatility"]}
        steps.append({"tool": "screen_funds", "inputs": criteria, "result": "Screened the dated fund universe for low-cost bond ETFs"})
        cache = Path(__file__).resolve().parent / "data/fund_universe.json"
        bundled = {record["ticker"]: record for record in json.loads(cache.read_text())}
        for item in screen_funds(result, inputs, criteria):
            ticker = item.text.split()[0]
            if ticker in result["tickers"]:
                continue
            try:
                record = bundled[ticker]
                comparison = added_candidate(record, inputs)
            except (ValueError, OSError):
                continue
            mix = comparison["candidate"]
            if mix and mix["volatility"] < candidate["volatility"] and mix["weights"][-1] > 0:
                rows.append(item)
                portfolio(candidate)
                portfolio(mix, f"Portfolio with {ticker} eligible")
                steps.append({"tool": "compare_research_allocation", "inputs": {"ticker": ticker},
                              "result": "Confirmed lower modeled volatility under the same constraints"})
                break
        if not rows:
            add("The dated screen did not verify a low-cost bond ETF that lowers the current portfolio’s modeled volatility.")
    elif "visa ceiling" in q:
        if result["cap"] == 0 and result["price"] > result["value"]:
            visa("Plain-language framing: Visa's comparison price is above what the model says a share is worth, so the price screen blocks a trial.")
        if inputs["maximum"] == 0:
            visa("Plain-language framing: The selected trial limit is also zero, a separate input from the price screen.")
        visa(f"The Visa research allocation ceiling is {result['cap']:.2%}.")
        visa(f"The Visa comparison price per share is {dollars(result['price'])}.")
        visa(f"The Visa base value per share is {dollars(result['value'])}.")
        if not result["portfolio_passes"]:
            visa("The portfolio checks block a Visa research allocation under the active assumptions.")
        elif inputs["maximum"] == 0:
            visa("The active Visa trial maximum is set to zero, so the model cannot allocate to Visa.")
        if result["price"] > result["value"]:
            visa("The Visa comparison price is above its modeled base value, so it fails the price screen.")
        catalog_fact("visa.rule")
    elif "allocation bands" in q or "decision 4" in q:
        catalog_fact("committee.4")
    elif "mandate sources" in q or "decision 1" in q:
        catalog_fact("committee.1")
    elif "committee ask" in q or "decision 7" in q:
        catalog_fact("committee.7")
    elif ("would change" in q or "shortfall" in q or "decision 6" in q
          or "committee's decision" in q or "committee’s decision" in q):
        committee("Plain-language framing: The committee would review the ETF mandate if rebalancing cannot produce a mix that meets its return and risk limits.")
        committee("Plain-language framing: A lower Visa price reopens research, and an actual purchase still needs a separate mandate amendment.")
        committee("Detail framing: Visa trading at or below $267 reopens research.")
        committee("Detail framing: An actual Visa purchase still needs a separate amendment to the ETF-only mandate.")
        committee("Detail framing: Portfolio volatility above 10% calls for trimming equity within the approved bands.")
        committee("Detail framing: SGOV below 10% triggers immediate rebalancing to restore the cash reserve.")
        committee("Detail framing: Estimated return below 7.50% calls for re-optimizing the mix within the approved bands.")
        committee("Detail framing: If no mix meets the return and risk checks, the committee reviews the mandate after receiving a mandate-review memo.")
        catalog_fact("visa.review_trigger")
        catalog_fact("committee.reversal")
        catalog_fact("committee.6")
    elif "worth reviewing" in q or "make visa" in q:
        catalog_fact("visa.review_trigger")
    elif "wacc" in q:
        if "sensitiv" in q:
            visa("Plain-language framing: Raising WACC, the rate used to discount future cash, generally lowers what Visa is worth today.")
            visa("Plain-language framing: Raising g, the assumed long-run growth rate, generally raises the value by increasing projected cash flows beyond the forecast.")
            for key in ("grid.base", "grid.low-low", "grid.low-high", "grid.high-low", "grid.high-high"):
                catalog_fact(key)
            visa("Terminal growth, called g, is the model's long-run cash flow growth rate.")
            visa("A higher terminal growth rate generally raises Visa's modeled value per share.")
        visa(f"Visa’s weighted average cost of capital (WACC) is {result['wacc']:.2%}.")
        visa("WACC is the rate the model uses to translate future cash into today’s dollars.")
        visa("A higher WACC generally lowers Visa’s estimated value per share because the same future cash is worth less today.")
    elif "60/40" in q and candidate:
        portfolio(candidate)
        portfolio(result["benchmark"], "60/40 benchmark")
    elif "biggest risks" in q:
        committee("The committee’s three risks are valuation uncertainty, a thin expected-return cushion, and incomplete issuer look-through.")
        if candidate:
            gap = candidate["expected_return"] * 100 - inputs["target"]
            add(f"The portfolio’s estimated annual return margin above target is {gap:.5f} percentage points.")
        committee("Dated fund holdings are needed to verify total issuer exposure.")
    elif "sgov" in q and candidate:
        add("Plain-language framing: SGOV is the cash reserve for scheduled withdrawals, so the portfolio depends less on selling stocks to pay them.")
        add("Plain-language framing: Its short-term Treasury bills help limit swings while some of the account stays invested in stocks for growth.")
        weight = candidate["weights"][result["tickers"].index("SGOV")]
        add(f"The portfolio weight in SGOV is {weight:.2%}.")
        add("SGOV holds short-term Treasury bills and serves as the portfolio’s reserve to help limit swings.")
        add(f"The portfolio plans an annual withdrawal of {dollars(inputs['withdrawal'])}.", "Projections", "projection-chart")
        add("The Treasury bill reserve provides cash for withdrawals and limits how much the account relies on selling stocks.")
        portfolio(candidate)
        add("The optimizer selects the lowest estimated volatility among mixes that meet the specified return and reserve constraints.")
    elif ("new to investing" in q or "explain my portfolio" in q) and candidate:
        if all(candidate["weights"][result["tickers"].index(fund)] > 0 for fund in ("SGOV", "VTI", "VXUS")):
            add("Plain-language framing: The reference mix pairs a Treasury bill reserve with funds that own stocks in the US and overseas.")
            add("Plain-language framing: The reserve helps fund withdrawals and soften market swings, while the stock funds provide exposure to growth.")
        add(f"The starting portfolio balance is {dollars(inputs['size'])}.")
        for ticker, weight in zip(result["tickers"], candidate["weights"]):
            if weight:
                add(f"The portfolio weight in {ticker} is {weight:.2%}.")
        add("SGOV holds short-term Treasury bills, VTI holds US stocks, and VXUS holds stocks outside the US.")
        add("The Treasury bill reserve helps fund withdrawals and soften stock-market swings.")
        add(f"The portfolio plans an annual withdrawal of {dollars(inputs['withdrawal'])}.", "Projections", "projection-chart")
        portfolio(candidate)
        year = project_balance(inputs["size"], candidate["expected_return"], candidate["volatility"], inputs["withdrawal"])[-1]
        for field, label in (("Low", "lower estimate"), ("High", "upper estimate")):
            add(f"The year-five projected ending balance, {label}, is {dollars(year[field])}.", "Projections", "projection-chart")
    else:
        matched = False
    if matched:
        steps.insert(0, {"tool": "ground_question", "inputs": {"question": question},
                         "result": "Selected question-specific facts from the active case"})
    return rows, steps
