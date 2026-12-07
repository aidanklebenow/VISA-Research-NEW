"""Evidence catalog built from the same computed outputs as the tab views."""
from dataclasses import dataclass, field
import re

from help_text import GLOSSARY
from model import Settings
from sleeve import sensitivity
from src.analysis import reverse_dcf
from src.visa_model import run, scenario_inputs
from studio_analysis import pro_forma, project_balance
from studio_pages import cached_frontier, cached_grid, cached_stresses
from studio_tables import bridge_table, grid_flags, operating_table, portfolio_flags, projection_flags, valuation_signals
from studio_ui import money, pct, share


@dataclass(frozen=True)
class Fact:
    text: str
    tab: str
    view: str
    title: str


@dataclass
class Catalog:
    facts: dict[str, Fact] = field(default_factory=dict)
    visuals: dict[str, list] = field(default_factory=dict)

    def add(self, identifier, text, tab, view, title):
        self.facts[identifier] = Fact(text, tab, view, title)


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.casefold()).strip("-")


def build_catalog(result, inputs, after, aligned, decisions, base_facts, *, before=None):
    catalog = Catalog()
    add = catalog.add
    visuals = catalog.visuals
    visa = result["visa"]
    estimate = visa["valuation"]
    dcf_inputs, history = visa["inputs"], visa["history"]
    candidate = result["candidate"]
    valuations = [
        {"Case": "Downside", "USD per share": run(scenario_inputs(dcf_inputs, "downside"), history)["valuation"]["per_share"]},
        {"Case": "Low", "USD per share": result["low"]},
        {"Case": "Base", "USD per share": result["value"]},
        {"Case": "High", "USD per share": result["high"]},
        {"Case": "Comparison price", "USD per share": result["price"]},
    ]
    visuals["visa-cases"] = valuations
    for row in valuations:
        name = row["Case"]
        add("valuation." + slug(name), f"{name} is {share(row['USD per share'])} USD per share.",
            "Valuation", "visa-cases", "DCF cases against comparison price")
    add("valuation.wacc", f"WACC is {result['wacc']:.2%}.", "Valuation", "visa-sensitivity", "WACC × terminal growth")
    add("valuation.terminal-growth", f"Terminal growth is {dcf_inputs['terminal_growth']:.2%}.",
        "Valuation", "visa-sensitivity", "WACC × terminal growth")
    metrics = pro_forma(visa)
    display, flags = operating_table(metrics)
    visuals["visa-pro-forma"] = display
    for row in display:
        metric = row["Metric"]
        for index, (period, value) in enumerate(list(row.items())[1:], 1):
            flag = flags.get((metric, period), "")
            units = "USD millions" if metric not in ("Growth", "Margin", "Discount factor") else ""
            add(f"proforma.{slug(metric)}.year-{index}", f"{period} {metric}: {value} {units}.".replace(" .", ".") + (f" {flag}" if flag else ""),
                "Valuation", "visa-pro-forma", "Five-year operating pro forma")

    bridge = bridge_table(estimate)
    visuals["visa-bridge"] = bridge
    for row in bridge:
        item = row["Bridge item"]
        units = " USD millions" if item not in ("Diluted economic shares", "Value per share") else ""
        add("bridge." + slug(item), f"{item}: {row['Value']}{units}.",
            "Valuation", "visa-bridge", "Enterprise-to-equity bridge")

    implied = reverse_dcf(dcf_inputs, history, price=result["price"])
    signals, notable = valuation_signals(result, metrics, implied)
    visuals["visa-signals"] = signals
    for row in signals:
        name = row["Measure"]
        add("valuation." + slug(name), f"{name}: {row['Value']}." + (f" {notable[name, 'Value']}" if (name, "Value") in notable else ""),
            "Valuation", "visa-signals", "Valuation signals")
    if implied["status"] != "solved":
        add("valuation.reverse-dcf-growth", "The current comparison price is outside the reverse DCF search range.",
            "Valuation", "visa-signals", "Valuation signals")

    grid = sensitivity(dcf_inputs, history)
    marks = grid_flags(grid, result["price"])
    visuals["visa-sensitivity"] = grid
    columns = list(grid[0])[1:]
    for label, index, column in (
        ("low-low", 0, columns[0]), ("low-high", 0, columns[-1]),
        ("high-low", -1, columns[0]), ("high-high", -1, columns[-1]),
        ("base", len(grid) // 2, columns[len(columns) // 2]),
    ):
        row = grid[index]
        flag = marks.get((row["WACC"], column), "")
        add("grid." + label, f"At WACC {row['WACC']} and g {column}, value per share is {row[column]}." + (f" {flag}" if flag else ""),
            "Valuation", "visa-sensitivity", "WACC × terminal growth")

    for identifier, text in base_facts.items():
        if identifier.startswith("committee.") or identifier in ("visa.review_trigger", "mandate.issuer"):
            metadata = ("Committee", "committee", "Committee decisions")
        elif identifier == "benchmark.6040":
            metadata = ("Portfolio", "benchmark", "60/40 comparison")
        elif identifier in ("etf.risk", "etf.return", "sleeve.risk"):
            metadata = ("Add a Stock", "after", "With-Visa portfolio") if identifier.startswith("sleeve") else (
                "Portfolio", "frontier", "Return, volatility and frontier")
        elif identifier.startswith("etf."):
            metadata = ("Portfolio", "etf-allocation", "ETF allocation")
        elif identifier in ("visa.ceiling", "visa.rule"):
            metadata = ("Add a Stock", "sleeve-rule", "Valuation ceiling rule")
        else:
            metadata = ("Valuation", "visa-cases", "DCF cases")
        add(identifier, text, *metadata)
    if aligned:
        visuals["frontier"] = cached_frontier(aligned, result["cap"], inputs["reserve"]/100,
                                              inputs["volatility_limit"]/100, inputs["fund_limits"])
    benchmark = result["benchmark"]
    visuals["benchmark"] = [
        {"Portfolio": "60/40 VTI–IEF", "Return": pct(benchmark["expected_return"]),
         "Volatility": pct(benchmark["volatility"])},
    ]
    if candidate:
        visuals["benchmark"].insert(0, {"Portfolio": "ETF model", "Return": pct(candidate["expected_return"]),
                                        "Volatility": pct(candidate["volatility"])})
        visuals["etf-allocation"] = [
            {"Fund": ticker, "Weight": pct(weight), "Allocation": money(weight * inputs["size"])}
            for ticker, weight in zip(result["tickers"], candidate["weights"])
        ]
        for row in visuals["etf-allocation"]:
            add("allocation." + row["Fund"].casefold(),
                f"{row['Fund']} is {row['Weight']} of the ETF portfolio, or {row['Allocation']} USD.",
                "Portfolio", "etf-allocation", "ETF allocation")
        checks, notable = portfolio_flags(candidate, inputs)
        visuals["portfolio-checks"] = checks
        for row in checks:
            name = row["Check"]
            flag = notable.get((name, "Estimate"), "")
            add("checks." + slug(name), f"{name}: {row['Estimate']} against {row['Threshold']}." + (f" {flag}" if flag else ""),
                "Portfolio", "portfolio-checks", "Portfolio checks")

        cases = [("ETF-only", before or candidate)]
        if result["cap"] > 0 and after:
            cases.append(("With Visa", after))
        visuals["projection-chart"] = []
        for name, mix in cases:
            rows = project_balance(inputs["size"], mix["expected_return"], mix["volatility"], inputs["withdrawal"])
            notable = projection_flags(rows, inputs["size"], inputs["withdrawal"])
            visuals["projection-chart"].append({"name": name, "start": inputs["size"], "rows": rows})
            for row in (rows[0], rows[-1]):
                year = row["Year"]
                low_note = notable.get((year, "Low"), "")
                add(f"projection.{slug(name)}.year-{year}",
                    f"{name} year {year}: {money(row['Ending balance'])} median, "
                    f"{money(row['Low'])} low, {money(row['High'])} high, and {money(row['Withdrawals'])} withdrawals (USD)."
                    + (f" {low_note}" if low_note else ""),
                    "Projections", "projection-chart", "Five-year balance illustration")
    else:
        for year in (1, 5):
            add(f"projection.etf-only.year-{year}", "The illustration needs a candidate ETF portfolio.",
                "Projections", "projection-chart", "Five-year balance illustration")

    if after:
        visuals["after"] = [{"Asset": name, "Weight": pct(weight), "Allocation": money(weight * inputs["size"])}
                            for name, weight in zip(result["tickers"] + ["V"], after["weights"])]
    settings = Settings(**result["settings"])
    options = {"history_months": inputs["history_months"], "fund_limits": inputs["fund_limits"]}
    stresses = cached_stresses(settings, **options)
    visuals["p2-stress"] = [
        {"Scenario": row["scenario"], "Return": pct(row["result"]["expected_return"]) if row["result"] else "—",
         "Volatility": pct(row["result"]["volatility"]) if row["result"] else "—",
         "Verdict": "Stop" if row["stop"] else "Pass"} for row in stresses
    ]
    for row in visuals["p2-stress"]:
        add("stress." + slug(row["Scenario"]),
            f"{row['Scenario']}: return {row['Return']}, volatility {row['Volatility']}, verdict {row['Verdict']}.",
            "Portfolio", "p2-stress", "ETF stress tests")
    stops = [row["Scenario"] for row in visuals["p2-stress"] if row["Verdict"] == "Stop"]
    add("stress.stops", "The scenarios that stop are " + ", ".join(stops) + "." if stops else "No saved stress scenario stops in this case.",
        "Portfolio", "p2-stress", "ETF stress tests")
    add("checks.benchmark-policy", "The benchmark's fixed weights do not change when fund caps, ETF targets or reserve floors change.",
        "Portfolio", "benchmark", "60/40 comparison")

    for heading, decision in decisions:
        add("committee." + heading.split(".", 1)[0], decision.split(". ", 1)[0] + ".",
            "Committee", "committee", heading)
    for term, meaning in GLOSSARY.items():
        add("glossary." + slug(term), f"{term}: {meaning}", "Methods", "glossary", "Studio glossary")

    add("projection.withdrawal", f"The illustration applies {money(inputs['withdrawal'])} USD of scheduled withdrawals at year end, subject to the remaining balance.",
        "Projections", "projection-chart", "Projected withdrawals")
    add("projection.limit", "Historical return estimates and the lognormal band illustrate balances. They cannot establish that withdrawals will be sustainable.",
        "Projections", "projection-chart", "Illustration limits")
    add("method.scope", "The studio can answer questions about this Visa case, the ETF model, its projections, its evidence and the committee decisions.",
        "Methods", "glossary", "Studio scope")
    add("method.outside", "The studio cannot provide stock tips or analyze unrelated companies; try asking how this portfolio compares to 60/40.",
        "Methods", "glossary", "Studio scope")
    add("method.inputs", "Valuation sensitivity uses WACC and terminal growth. Portfolio estimates can change with the return history and portfolio constraints.",
        "Methods", "glossary", "Assumptions and limits")
    add("ai.guard", "Evidence Review checks that the response uses the required fields and reproduces an exact quote. A human checks whether the inference follows.",
        "Ask the AI", "ai-evidence", "Evidence Review")
    add("ai.answer", "The analyst selects only IDs from the current study and the studio renders the cited facts. Restricted or invented IDs are rejected.",
        "Ask the AI", "ai-evidence", "Analyst fact guard")
    return catalog
