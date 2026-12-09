"""Fetch, cache and compare investments against the bundled monthly price window."""
import csv
from datetime import date, datetime, timezone
from io import StringIO
import json
import logging
from math import isfinite
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from urllib.parse import quote

from model import evaluate as evaluate_mix_rules, Settings
from portfolio import estimate_from_csv, lowest_risk_mix

ROOT = Path(__file__).resolve().parent
PRICE_HISTORY = ROOT / "data" / "prices.csv"
CACHE = ROOT / "data" / "user_added"
LOGGER = logging.getLogger(__name__)


def normalize_ticker(symbol):
    ticker = symbol.strip().upper()
    if not re.fullmatch(r"[A-Z0-9][A-Z0-9.^=-]{0,19}", ticker):
        raise ValueError("Enter a Yahoo Finance stock or ETF ticker, such as SCHD or AAPL.")
    return ticker


def history_rows():
    with PRICE_HISTORY.open(newline="") as file:
        return list(csv.reader(file))


def fetch_yahoo(ticker, start, end):
    import yfinance as yf

    instrument = yf.Ticker(ticker)
    frame = instrument.history(start=start, end=end, interval="1d", auto_adjust=True,
                               timeout=10, raise_errors=True)
    prices = {index.strftime("%Y-%m"): float(value) for index, value in frame["Close"].dropna().items()}
    info = instrument.get_info()
    asset_type = info.get("quoteType")
    if asset_type not in ("ETF", "EQUITY"):
        raise ValueError("Yahoo Finance did not identify this security as a stock or ETF.")
    profile = {key: info.get(field) for key, field in {
        "name": "longName", "currency": "currency", "aum": "totalAssets",
        "sector": "sector", "description": "longBusinessSummary", "expense_ratio": "netExpenseRatio",
    }.items()}
    profile["name"] = profile["name"] or info.get("shortName") or ticker
    # quoteSummary presents netExpenseRatio in percentage points.
    ratio = profile["expense_ratio"]
    profile["expense_ratio"] = ratio / 100 if isinstance(ratio, (float, int)) else None
    profile.update(type=asset_type, holdings=[], expense_ratio_unit="fraction")
    if asset_type == "ETF":
        try:
            fund = instrument.funds_data
            expense = fund.fund_operations.loc["Annual Report Expense Ratio", ticker]
            if isinstance(expense, (float, int)) and isfinite(expense):
                profile["expense_ratio"] = float(expense)
            holdings = fund.top_holdings
            profile["holdings"] = [
                {"ticker": str(symbol), "name": row.get("Name"), "weight": float(row["Holding Percent"])}
                for symbol, row in holdings.iterrows() if isfinite(row["Holding Percent"])
            ]
            sectors = fund.sector_weightings
            if sectors:
                profile["sector"] = max(sectors, key=sectors.get).replace("_", " ")
        except Exception:
            LOGGER.debug("Optional fund profile fields unavailable for %s", ticker)
    return profile, prices


def validate_prices(prices, rows):
    missing = [row[0][:7] for row in rows[1:] if row[0][:7] not in prices]
    if missing:
        raise ValueError(f"The required price window is incomplete. First missing month: {missing[0]}.")
    if any(not isfinite(prices[row[0][:7]]) or prices[row[0][:7]] <= 0 for row in rows[1:]):
        raise ValueError("The historical series contains an invalid adjusted close.")


def research_ticker(symbol, *, refresh=False, offline=False, cache_dir=CACHE, fetch=fetch_yahoo):
    ticker = normalize_ticker(symbol)
    paths = sorted(cache_dir.glob(f"{ticker}_????-??-??.json"), reverse=True)
    rows = history_rows()

    def cached():
        for path in paths:
            try:
                payload = json.loads(path.read_text())
                validate_prices(payload["prices"], rows)
                profile = payload["profile"]
                if profile.get("expense_ratio_unit") != "fraction":
                    ratio = profile.get("expense_ratio")
                    if isinstance(ratio, (int, float)):
                        profile["expense_ratio"] = ratio / 100
                    profile["expense_ratio_unit"] = "fraction"
                return payload | {"cached": True}
            except (OSError, ValueError, KeyError, TypeError):
                continue
        return None

    if offline or not refresh:
        prior = cached()
        if prior:
            return prior
    if offline:
        raise ValueError(f"No cached data are available for {ticker}. Connect to the internet and research it first.")
    start = rows[1][0][:7] + "-01"
    last = date.fromisoformat(rows[-1][0])
    end = date(last.year + (last.month == 12), last.month % 12 + 1, 1).isoformat()
    try:
        profile, prices = fetch(ticker, start, end)
        validate_prices(prices, rows)
    except Exception as error:
        prior = cached()
        if prior:
            return prior
        message = str(error) if isinstance(error, ValueError) else "Yahoo Finance could not provide prices or a profile."
        raise ValueError(f"{ticker}: {message} No usable cache is available.") from None
    now = datetime.now(timezone.utc)
    payload = dict(ticker=ticker, profile=profile, prices=prices, fetched_at=now.isoformat(),
                   source=f"https://finance.yahoo.com/quote/{quote(ticker, safe='')}/")
    cache_dir.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=cache_dir, delete=False) as temp:
        json.dump(payload, temp, indent=2)
    Path(temp.name).replace(cache_dir / f"{ticker}_{now.date().isoformat()}.json")
    return payload | {"cached": False}


def research_metrics(record, *, history_months=60):
    ticker = record["ticker"]
    rows = history_rows()
    validate_prices(record["prices"], rows)
    if ticker in rows[0][1:]:
        raise ValueError(f"{ticker} is already part of the reference fund set.")
    prices = [record["prices"][row[0][:7]] for row in rows[1:]]
    csv_data = StringIO()
    writer = csv.writer(csv_data)
    writer.writerow([*rows[0], ticker])
    writer.writerows([*row, price] for row, price in zip(rows[1:], prices))
    csv_data.seek(0)
    estimates = estimate_from_csv(csv_data, history_months=history_months)
    _, annual, volatility = estimates["vehicles"][-1]
    peak, drawdown = prices[-history_months - 1], 0.
    drawdown_prices = (peak, peak)
    for price in prices[-history_months:]:
        peak = max(peak, price)
        decline = price / peak - 1
        if decline < drawdown:
            drawdown, drawdown_prices = decline, (peak, price)
    return dict(annual_return=annual, volatility=volatility, max_drawdown=drawdown, drawdown_prices=drawdown_prices,
                correlations=dict(zip(rows[0][1:], estimates["correlations"][-1])),
                estimates=estimates)


def added_candidate(record, inputs, *, fund_cap=1.):
    if record["ticker"] == "V":
        raise ValueError("Visa uses the dedicated valuation and allocation screen.")
    if record["profile"].get("currency") != "USD":
        raise ValueError("A confirmed USD price series is required to join this USD portfolio screen.")
    metrics = research_metrics(record, history_months=inputs["history_months"])
    estimates = metrics["estimates"]
    limits = inputs["fund_limits"] or {}
    settings = Settings(target=inputs["target"] / 100, reserve=inputs["reserve"] / 100,
                        volatility_limit=inputs["volatility_limit"] / 100)
    cap = min(.07, inputs["maximum"] / 100, fund_cap) if record["profile"]["type"] == "EQUITY" else fund_cap
    vehicles = estimates["vehicles"]
    maxima = [limits.get(ticker, 1.) for ticker, _, _ in vehicles[:-1]] + [cap]
    mix = lowest_risk_mix(vehicles, estimates["correlations"], settings.target,
                          settings.reserve, {"SGOV"}, max_weights=maxima)
    candidate = evaluate_mix_rules("Added investment", mix["weights"], estimates, settings, maxima) if mix else None
    return dict(candidate=candidate, tickers=[vehicle[0] for vehicle in vehicles], cap=cap, metrics=metrics)


def add_investment(state, record):
    state["added_investment"] = record


def remove_investment(state):
    state.pop("added_investment", None)


def reset_investments(state):
    remove_investment(state)
    state.pop("investment_research", None)
