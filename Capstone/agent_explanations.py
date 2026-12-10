"""Verified, scenario-aware explanations for common portfolio-agent questions."""
import re

from allocation_bands import band_check
from model import Settings
from studio_analysis import project_balance


def explanation_topic(question):
    q = question.casefold().replace("’", "'")
    if re.search(r"what (?:would|could|will) (?:change|reverse)|make .*change (?:its|the) decision|reversal|decision 6|shortfall trigger", q):
        return "decision"
    if re.search(r"worth reviewing|research[- ]review trigger|reopen|review price|what price.*(?:review|research|watchlist)|price.*(?:revisit|look again|closer look)", q):
        return "review"
    if re.search(r"60\s*[/–-]\s*40|60\s*%\s*stocks?\s*/\s*40\s*%\s*bonds?|comparison portfolio|sixty.forty|balanced benchmark|\bbenchmark\b", q):
        return "benchmark"
    if re.search(r"biggest risks?|main risks?|key risks?|principal risks?|risk should|what.*risks? (?:matter|watch|worry)", q):
        return "risks"
    if re.search(r"withdraw|withdrawal|projection|ending balance|five.year balance|balance.*(?:five years|ending)|ending balances|take (?:out|\$)", q):
        return "withdrawals"
    if re.search(r"\bwacc\b|terminal growth|growth after the forecast|discount rate.*growth|\bg\b.*sensitiv", q):
        return "sensitivity"
    if "visa" in q and re.search(r"ceiling|zero|0\s*%|no allocation|no visa|keeps.*out|not.*(?:hold|own)|why.*(?:out|exclude)|can.t.*buy|good fit.*(?:portfolio|today)", q):
        return "visa"
    if re.search(r"\bsgov\b|treasury[ -]bills?|\bt[ -]bills?|cash reserve", q):
        return "sgov"
    if (re.search(r"adding (?:a|an|another) (?:fund|etf|investment)|add (?:a|an|another) (?:fund|etf|investment)|fund fit|bond fund.*(?:reduce|lower) risk|new (?:fund|etf)", q)
            or fund_ticker(question)):
        return "fund"
    if re.search(r"new to investing|explain my portfolio|beginner.*portfolio", q):
        return "beginner"
    return None


def fund_ticker(question):
    match = re.search(r"\b(?i:research|add|added|look up)\s+([A-Z][A-Z0-9.-]{0,7})\b", question)
    if match is None:
        match = re.search(r"\b(?:fund|stock) \(([A-Z][A-Z0-9.-]{0,7})\)", question)
    return match.group(1) if match and match.group(1) not in {"ETF", "ETFS", "DCF"} else None


def common_explanation(question, result, inputs, catalog):
    """Return cited statements derived from existing outputs or published policy."""
    from portfolio_agent import case_evidence

    kind = explanation_topic(question)
    if not kind or not result or "settings" not in result:
        return kind, []
    settings = result["settings"]
    candidate = result["candidate"]
    benchmark = result["benchmark"]
    price, base, high = (result[key] for key in ("price", "value", "high"))
    target = settings["target"]
    reserve = settings["reserve"]
    risk_limit = settings["volatility_limit"]
    rows = []

    def add(tab, anchor, simple, details):
        rows.extend(case_evidence(text, tab, anchor, framing=framing)
                    for framing, statements in (("summary", simple), ("detail", details)) for text in statements)

    def usd(value):
        return f"${value:,.2f}"

    def money(value):
        return f"${value:,.0f}"

    def policy(number, pattern, default):
        fact = catalog.facts.get(f"committee.{number}")
        match = re.search(pattern, fact.text) if fact else None
        return match.group(1) if match else default

    review = policy(6, r"reaches (\$[\d,]+) or below", "$267")
    review_return = policy(6, r"return falls below ([\d.]+%)", "7.50%")
    review_risk = policy(6, r"volatility rising above ([\d.]+%)", "10%")
    review_reserve = policy(6, r"SGOV falling below ([\d.]+%)", "10%")
    issuer = policy(5, r"below the ([\d.]+%) company cap", "7%")
    portfolio_risk = (
        f"The current mix estimates {candidate['volatility']:.2%} annual volatility against a {risk_limit:.0%} limit."
        if candidate else "The current settings did not produce a qualifying ETF mix."
    )
    no_mix = ("The current settings did not produce a qualifying ETF mix.",
              "The benchmark and policy still provide context for changing the assumptions.")

    if kind == "sgov":
        if candidate:
            weight = candidate["weights"][result["tickers"].index("SGOV")]
            reserve_role = (f"SGOV holds short-term Treasury bills to fund the {money(inputs['withdrawal'])} annual withdrawal and reduce the need to sell stocks."
                            if weight else "SGOV is eligible as the Treasury-bill reserve, but the selected mix currently holds none.")
            simple = [reserve_role,
                      f"The optimizer picked a {weight:.0%} SGOV weight in the lowest-volatility mix meeting the {target:.2%} return target, reserve minimum and fund caps."]
            facts = [f"The SGOV reserve minimum is {reserve:.0%} of the account.",
                     portfolio_risk,
                     f"The selected mix estimates {candidate['expected_return']:.2%} annual return.",
                     "The volatility ceiling is checked after the lowest-volatility mix is selected."]
            if target == Settings.target:
                *_, max_sgov = band_check(result["estimates"])
                if max_sgov is not None:
                    facts.insert(0, f"Across the full five-fund grid, {max_sgov:.0%} is the highest SGOV weight reaching the {target:.2%} return target.")
        else:
            simple = list(no_mix)
            facts = [portfolio_risk, f"The SGOV reserve minimum is {reserve:.0%}.",
                     f"The active target is {target:.2%} annual return.",
                     "SGOV holds short-term Treasury bills and serves as the withdrawal reserve."]
        add("Portfolio", "etf-allocation", simple, facts)
    elif kind == "visa":
        if result["cap"] == 0:
            reason = (f"Visa's {usd(price)} comparison price is above even the {usd(high)} high case, so the price screen blocks a research trial."
                      if price > high else
                      f"Visa's {usd(price)} comparison price fails the required price or discount screen."
                      if price >= min(high, base * (1 - inputs["discount"] / 100)) else
                      "The active portfolio checks or trial maximum block a Visa research position.")
            independent = ("The selected trial maximum is also zero, independently of the price screen."
                           if inputs["maximum"] == 0 else
                           "The ceiling also depends on the portfolio checks and selected trial maximum.")
            simple = [reason, independent]
        else:
            simple = [f"The current model allows a Visa research trial up to {result['cap']:.1%} because the portfolio and price screens clear.",
                      "The discount to modeled value can scale the trial maximum, and a direct purchase still needs a mandate amendment."]
        add("Valuation", "visa-cases", simple, [
            f"Visa's base case is {usd(base)} per share.", f"Visa's high case is {usd(high)} per share.",
            f"The selected trial maximum is {inputs['maximum']:.1f}%.",
            "Below the low case the rule can apply the full selected maximum, subject to the hard cap and ETF checks."])
    elif kind == "review":
        add("Committee", "committee", [
            f"A Visa price at or below {review} reopens research with updated financial information.",
            "That threshold triggers a review rather than a purchase, and an actual trade still requires a separate mandate amendment."], [
            "Updated financial information must support the base valuation.",
            "Dated ETF holdings are needed to check indirect Visa exposure.",
            "A hypothetical trial still needs to clear the portfolio checks and modeled price rule.",
            f"The current comparison price is {usd(price)} per share."])
    elif kind == "benchmark":
        br, bv = benchmark["expected_return"], benchmark["volatility"]
        simple = ([f"The ETF mix estimates {candidate['expected_return']:.2%} return and {candidate['volatility']:.2%} volatility, versus {br:.2%} and {bv:.2%} for the 60/40 benchmark.",
                   "The two mixes use the same history, and the selected mix holds a large Treasury-bill reserve while the benchmark holds stock and intermediate Treasury funds."]
                  if candidate else list(no_mix))
        add("Portfolio", "benchmark", simple, [
            "The fixed benchmark is 60% VTI and 40% IEF.",
            f"The benchmark estimates {br:.2%} annual return.", f"The benchmark estimates {bv:.2%} annual volatility.",
            portfolio_risk, "Historical estimates carry uncertainty about future performance."])
    elif kind == "risks":
        gap = (candidate["expected_return"] - target) * 10000 if candidate else None
        cushion = (f"The estimated ETF return cushion is {gap:+.3f} basis points against the active target."
                   if gap is not None else "The current settings leave no qualifying mix for the return screen.")
        add("Committee", "committee", [
            f"The main risks are Visa valuation uncertainty, a thin expected-return cushion, and unverified ETF holdings exposure under the {issuer} issuer cap.",
            cushion], [
            f"Visa's comparison price is {usd(price)} versus its modeled base value of {usd(base)} per share.",
            f"The active annual return target is {target:.2%}.", portfolio_risk,
            "The issuer cap requires dated holdings across funds to check total exposure."])
    elif kind == "withdrawals":
        annual = inputs["withdrawal"]
        hypothetical = (re.search(r"\$\s*([0-9][0-9,]*(?:\.\d+)?)", question)
                        or re.search(r"([0-9][0-9,]*(?:\.\d+)?)\s*(?:a year|per year|yearly|annually)", question, re.I))
        if hypothetical and re.search(r"what if|raise|increase|instead|more|change|withdrew", question, re.I):
            annual = float(hypothetical[1].replace(",", ""))
        if candidate:
            year = project_balance(inputs["size"], candidate["expected_return"], candidate["volatility"], annual)[-1]
            simple = [f"With {money(annual)} taken out each year, the ETF-only projection ends near {money(year['Ending balance'])} after five years.",
                      "The Treasury-bill reserve helps cover withdrawals, but the projection is an illustration and cannot establish that future withdrawals will be sustainable."]
            facts = [f"The five-year balance range is {money(year['Low'])} to {money(year['High'])}.",
                     f"The illustration starts at {money(inputs['size'])}.",
                     f"The illustration uses a {candidate['expected_return']:.2%} estimated annual return.",
                     f"Annual withdrawals of {money(annual)} are modeled at year-end."]
        else:
            simple = list(no_mix)
            facts = [f"The planned annual withdrawal is {money(annual)}.", "A qualifying ETF mix is needed before balances can be illustrated.",
                     "The reserve rule is checked against account weights.", "A modeled balance is not proof of withdrawal sustainability."]
        add("Projections", "projection-chart", simple, facts)
    elif kind == "sensitivity":
        facts = [f"Current weighted average cost of capital is {result['wacc']:.2%}.",
                 f"The modeled base value is {usd(base)} per share."]
        grid = catalog.visuals.get("visa-sensitivity", [])
        if len(grid) >= 2:
            columns = [name for name in grid[0] if name != "WACC"][:2]
            facts += [f"At WACC {row['WACC']} and terminal growth {g}, Visa is valued at {row[g]} per share."
                      for row in (grid[0],grid[-1]) for g in columns if str(row[g]).startswith("$")]
        if len(facts) < 4:
            facts.extend([
                "WACC is the weighted average cost of capital used to discount projected cash flows.",
                "Terminal growth is the assumed long-run growth rate beyond the explicit forecast.",
            ][:4 - len(facts)])
        add("Valuation", "visa-sensitivity", [
            "A higher WACC lowers Visa's value because the model discounts future cash flows more heavily.",
            "A higher terminal growth rate raises modeled value because the business is assumed to generate more cash beyond the forecast."], facts)
    elif kind == "decision":
        add("Committee", "committee", [
            f"Return below {review_return}, volatility above {review_risk}, or SGOV below {review_reserve} triggers a portfolio response under the committee's rules.",
            f"A Visa price at or below {review} reopens research, while an actual purchase still requires a separate mandate amendment."], [
            f"Volatility above {review_risk} calls for trimming equity within the approved bands.",
            f"SGOV below {review_reserve} triggers immediate rebalancing to restore the reserve.",
            f"Expected return below {review_return} calls for re-optimizing within the approved bands.",
            "The committee receives a mandate-review memo if no mix complies with the required limits.",
            f"A price at or below {review} reopens Visa research.",
            "A purchase would require a separate amendment to the ETF-only mandate."])
    elif kind == "fund":
        simple = [
            "Adding a fund lets the model compare the lowest-volatility mix with and without that fund under the same limits.",
            "The fund can receive no weight if it does not improve the qualifying mix, and the comparison is for research.",
        ]
        facts = [
            "Research a ticker to see its dated price history and available fund information.",
            "The comparison uses an aligned history to estimate return, volatility and correlations.",
            "The original weights are preserved for comparison with the expanded mix.",
            "A stock lookup is a screening exercise without a new discounted cash-flow valuation.",
        ]
        if ticker := fund_ticker(question):
            from investment_research import added_candidate, research_ticker

            try:
                record = research_ticker(ticker, offline=True)
                expanded = added_candidate(record, inputs)["candidate"]
            except (KeyError, OSError, ValueError):
                simple = [f"The app could not verify a cached allocation comparison for {ticker} under these assumptions.",
                          "Research the ticker in Add an Investment to inspect its dated evidence before judging the fit."]
            else:
                if expanded:
                    weight = expanded["weights"][-1]
                    simple = [f"With {ticker} in the eligible set, the lowest-volatility qualifying research mix assigns it {weight:.1%}.",
                              f"That expanded mix estimates {expanded['expected_return']:.2%} return and {expanded['volatility']:.2%} volatility."]
                    facts.insert(0, f"The comparison uses the recorded {ticker} research data.")
                else:
                    simple = [f"The expanded set with {ticker} produced no qualifying mix under the active constraints.",
                              "Adding an eligible fund does not change the required return, reserve or fund caps."]
        add("Add an Investment", "etf-allocation", simple, facts)
    elif kind == "beginner":
        if candidate:
            add("Portfolio","etf-allocation", [
                "The ETF mix spreads the account across funds, with Treasury bills as the withdrawal reserve when SGOV is held.",
                "Stock funds can help the account grow, while the reserve helps manage cash needs and market swings."], [
                f"The account starts at {money(inputs['size'])}.",
                f"The mix estimates {candidate['expected_return']:.2%} annual return.", portfolio_risk,
                f"The annual withdrawal is {money(inputs['withdrawal'])}."])
        else:
            add("Portfolio","etf-allocation",no_mix,[portfolio_risk,f"The target is {target:.2%}.",
                f"The reserve floor is {reserve:.0%}.","The benchmark remains available for comparison."])
    return kind, rows
