"""Attribution for the studio, using the bundled source register and manifests."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = "https://github.com/aidanklebenow/VISA-Research-NEW/blob/capstone-v2/"
CAPSTONE = "https://github.com/aidanklebenow/VISA-Research-NEW/blob/capstone-v3/Capstone/"

# The filing URLs and dates are recorded in inputs/source_register.csv.
SOURCES = {
    "annual": ("Visa annual financials", "Visa FY2025 Form 10-K · SEC EDGAR",
               "https://www.sec.gov/Archives/edgar/data/1403161/000140316125000089/v-20250930.htm",
               "2025-09-30", "Historical financials and DCF context"),
    "quarter": ("Visa interim financials", "Visa FY2026 Q3 Form 10-Q · SEC EDGAR",
                "https://www.sec.gov/Archives/edgar/data/1403161/000140316126000104/v-20260630.htm",
                "2026-06-30", "Operating history and enterprise-to-equity bridge"),
    "close": ("Visa comparison close", "Yahoo Finance · Visa price history",
              "https://finance.yahoo.com/quote/V/history/", "2026-10-16", "Original comparison price and reverse DCF"),
    "fred_market": ("Discount-rate market reference", "FRED · DGS10",
                    "https://fred.stlouisfed.org/series/DGS10", "2026-10-16", "Valuation methodology"),
    "erp": ("Equity risk premium", "Damodaran · implied equity risk premium",
            "https://pages.stern.nyu.edu/~adamodar/New_Home_Page/home.htm",
            "2026-10-01", "Cost of equity"),
    "fred_cpi": ("Inflation context", "ALFRED · CPIAUCSL vintage",
                 "https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=CPIAUCSL&vintage_date=2026-10-29",
                 "2026-10-29", "Bundled portfolio research snapshot"),
    "prices": ("ETF prices", "Yahoo Finance adjusted close · price manifest",
               CAPSTONE + "data/price-sources.json", "2021-09–2026-09", "ETF allocations, benchmark, risk and stress estimates"),
    "aligned": ("Visa and ETF monthly prices", "Yahoo Finance adjusted close · aligned observations",
                CAPSTONE + "data/prices-with-visa.csv", "2021-09–2026-09", "Visa sleeve, correlations and frontier"),
    "p1": ("DCF method", "Project 1 · README", REPO + "Project-1/README.md",
           "2026-10-19 (valuation anchor)", "DCF scenarios, pro forma, bridge and WACC × g"),
    "p2": ("ETF method", "Project 2 · decision memo", REPO + "Project-2/docs/decision-memo.md",
           "2026-10-30 (research snapshot)", "ETF search, mandate checks and 60/40 comparison"),
    "projection": ("Projection illustration", "Capstone · projection method",
                   CAPSTONE + "docs/validation-and-ai-use.md#projection-band-display", "Current case",
                   "Year-end withdrawal and historical range illustrations"),
    "committee": ("Committee decisions", "Capstone · decision memo", CAPSTONE + "docs/decision-memo.md",
                  "2026-12-06 (recorded)", "Research trigger, mandate and reference recommendation"),
    "doc": ("Glossary and limitations", "Capstone · data card", CAPSTONE + "docs/data-card.md",
            "Current documentation", "Definitions, provenance and limits"),
}

VIEWS = {
    "Comparison price": ("USD per Visa share", ("close",)),
    "Client Visa ceiling": ("Research weight", ("committee", "p1")),
    "Client starting balance": ("USD", ("p2",)),
    "Client annual return": ("Return estimate", ("prices",)),
    "Client annual volatility": ("Volatility estimate", ("prices",)),
    "Client model value": ("USD per Visa share", ("p1", "annual", "quarter")),
    "Client history window": ("Months", ("prices",)),
    "Client checks passed": ("Tests", ("doc",)),
    "Client filing sources": ("Sources", ("doc",)),

    "Visa value": ("USD per share", ("quarter", "p1", "close")),
    "Visa ceiling": ("% of portfolio", ("p1", "p2", "committee")),
    "Est. return": ("% per year", ("prices", "p2")),
    "Est. volatility": ("% per year", ("prices", "p2")),
    "Base value": ("USD per share", ("quarter", "p1")),
    "Low case": ("USD per share", ("quarter", "p1")),
    "Downside case": ("USD per share", ("quarter", "p1")),
    "WACC": ("% per year", ("p1", "fred_market")),
    "Implied annual net revenue growth": ("% per year", ("p1", "close")),
    "Estimated Annual Return": ("% per year", ("prices", "p2")),
    "Estimated Annual Volatility": ("% per year", ("prices", "p2")),
    "Treasury Bill Reserve": ("% of portfolio", ("prices", "p2")),
    "visa-cases": ("USD per share", ("quarter", "p1", "close")),
    "visa-pro-forma": ("USD millions, %, and discount factor", ("annual", "quarter", "p1")),
    "visa-financing": ("% or USD millions", ("p1", "quarter", "fred_market", "erp")),
    "Risk-free rate": ("% per year", ("fred_market",)),
    "Equity risk premium": ("% per year", ("erp",)),
    "Share dilution": ("% of basic economic shares", ("quarter", "p1")),
    "Debt principal": ("USD millions", ("quarter",)),
    "visa-terminal": ("USD millions and percentages", ("quarter", "p1")),
    "visa-bridge": ("USD millions, millions of shares, and USD per share", ("quarter", "p1")),
    "visa-signals": ("Percentages of value and annual growth", ("p1", "quarter", "close")),
    "portfolio-checks": ("% of portfolio and % per year", ("prices", "p2")),
    "visa-sensitivity": ("USD per share, with WACC and g in %", ("quarter", "p1", "fred_market")),
    "etf-allocation": ("% of portfolio and USD", ("prices", "p2")),
    "allocation-donut": ("% of portfolio", ("prices", "p2")),
    "frontier": ("Annual return and volatility in %", ("aligned", "p2")),
    "p2-stress": ("Annual return and volatility in %", ("prices", "p2")),
    "p2-grid": ("Return targets and volatility limits in %", ("prices", "p2")),
    "before": ("% of portfolio and USD", ("aligned", "p2")),
    "after": ("% of portfolio and USD", ("aligned", "p2")),
    "sleeve-path": ("Visa weight, annual return and volatility in %", ("aligned", "p2")),
    "correlation": ("Unitless correlations", ("aligned",)),
    "projection-ETF-only": ("Years and USD", ("prices", "projection")),
    "projection-With Visa": ("Years and USD", ("aligned", "projection")),
    "Year-five balance": ("USD", ("projection", "prices")),
    "Year-five lower range": ("USD", ("projection", "prices")),
    "Year-five upper range": ("USD", ("projection", "prices")),
    "projection-chart": ("Years and USD", ("projection", "aligned")),
    "benchmark": ("Annual return and volatility in %", ("prices", "p2")),
    "sleeve-rule": ("% of portfolio", ("p1", "p2", "committee")),
    "committee": ("Reference case", ("committee",)),
    "glossary": ("Definitions", ("doc",)),
    "ai-evidence": ("Case evidence", ("doc",)),
    "scenario-comparison": ("USD, portfolio weights and annual percentages", ("p1", "prices", "projection")),
    "filing-reconciliation": ("USD millions or millions of shares", ("quarter", "annual")),
    "source-ledger": ("Source metadata and as-of dates", ("doc",)),
}


def view_attribution(key, *, limit=None):
    units, ids = VIEWS.get(key, ("", ()))
    links = " · ".join(f"[{SOURCES[item][1]}]({SOURCES[item][2]})" for item in ids[:limit])
    return (f"{units} · " if units else "") + "Source: " + (links or "model assumption (see Methods)")


def source_rows():
    manifest = json.loads((ROOT / "data" / "price-sources.json").read_text(encoding="utf-8"))
    rows = list(SOURCES.values())
    rows.extend(
        (f"{record['ticker']} adjusted history", "Yahoo Finance · adjusted close", record["history_page"],
         f"{manifest['first_observation']} to {manifest['last_observation']}", "ETF return and volatility estimates")
        for record in manifest["sources"]
    )
    return [{"Item": item, "Source": source, "Link": url, "As-of date": date, "Used in": usage}
            for item, source, url, date, usage in rows]


RECONCILIATION = {
    "FY2025.revenue": ("Net revenue", "Full fiscal-year component of trailing revenue"),
    "9M2026.revenue": ("Net revenue", "Add the recent nine months to the full fiscal year"),
    "9M2025.revenue": ("Net revenue", "Subtract the overlapping prior-year nine months"),
    "claims.debt_principal": ("Debt principal", "Bridge deduction and financing weight proxy"),
    "2026-06-30 BS.cash": ("Cash and cash equivalents", "Reported balance before the valuation-date stub and cash reserve"),
    "claims.liquid_debt_securities": ("Government debt securities", "Eligible liquid securities added in the bridge"),
    "claims.as_converted_shares": ("As-converted economic claims", "Basic economic count before incremental dilution"),
}


def reconciliation_rows():
    with (ROOT / "inputs/source_register.csv").open(newline="", encoding="utf-8") as file:
        entries = {row["input_id"]: row for row in csv.DictReader(file)}
    output = []
    for key, (label, use) in RECONCILIATION.items():
        row = entries[key]
        form = "10-K" if key.startswith("FY") else "10-Q"
        output.append({"Line item": label, "Reported": f"{float(row['value']):,.0f}",
                       "Form": form, "Period": row["financial_period"],
                       "Locator": row["filing_locator"], "Model use": use, "Filing": row["source_url"]})
    return output
