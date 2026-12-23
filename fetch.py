"""Build a local research snapshot of selected S&P 500 constituents."""
import argparse
import csv
import datetime as dt
import json
import math
import os
import time
import urllib.request
from pathlib import Path

UNIVERSE = "https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv"


def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": os.environ["SEC_IDENTITY"] if url.startswith("https://data.sec.gov/") else "Scope"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8-sig")


def annual(facts, names, unit="USD", instant=False):
    values = {}
    for name in names.split():
        for f in facts.get(name, {}).get("units", {}).get(unit, []):
            if f["form"] != "10-K":
                continue
            end = dt.date.fromisoformat(f["end"])
            if not instant and not 350 <= (end - dt.date.fromisoformat(f["start"])).days <= 380:
                continue
            if end not in values or f["filed"] > values[end][0]:
                values[end] = (f["filed"], f["val"])
    return {k: v for k, (_, v) in values.items()}


def metrics(facts, close):
    def series(names, **kwargs):
        return annual(facts, names, **kwargs)

    revenue = series("RevenueFromContractWithCustomerExcludingAssessedTax Revenues SalesRevenueNet")
    end = max(revenue)

    def prior(years):
        return next(day for day in revenue if abs((end - day).days - years * 365.25) < 16)

    last, base = prior(1), prior(5)
    eps = series("EarningsPerShareDiluted", unit="USD/shares")
    operating = series("OperatingIncomeLoss")[end]
    depreciation = series("DepreciationDepletionAndAmortization DepreciationAndAmortization")[end]
    ebitda = operating + depreciation
    if min(ebitda, revenue[base], revenue[end]) <= 0 or not eps[end] or not eps[last]:
        raise ValueError("invalid denominator or nonpositive revenue")

    def balance(day):
        def get(tags):
            return series(tags, instant=True)[day]

        cash = get("CashAndCashEquivalentsAtCarryingValue")
        debt = get("LongTermDebtCurrent LongTermDebtAndFinanceLeaseObligationsCurrent")
        debt += get("LongTermDebtNoncurrent LongTermDebtAndFinanceLeaseObligationsNoncurrent")
        debt += series("ShortTermBorrowings", instant=True).get(day, 0)
        return debt - cash, get("StockholdersEquity") + debt - cash

    net, capital = balance(end)
    average = (capital + balance(last)[1]) / 2
    if average <= 0:
        raise ValueError("nonpositive invested capital")
    return dict(fiscalYearEnd=str(end), growth=100 * ((revenue[end] / revenue[base]) ** .2 - 1),
                roic=100 * operating * .79 / average, debt=net / ebitda,
                pe=close(end) / eps[end], previousPe=close(last) / eps[last])


def fetch(company):
    import yfinance as yf
    ticker = company["Symbol"]
    cik = company["CIK"].zfill(10)
    data = json.loads(download(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"))
    stock = yf.Ticker(ticker.replace(".", "-"))
    history = stock.history(period="5y", auto_adjust=False)["Close"].dropna()

    def close(day):
        prices = history.loc[str(day - dt.timedelta(days=7)):str(day)]
        return float(prices.iloc[-1])

    result = metrics(data["facts"]["us-gaap"], close)
    info = stock.info
    if info.get("country") != "United States" or info.get("currency") != "USD":
        raise ValueError("US headquarters and USD required")
    cap = info["marketCap"] / 1e9
    if not math.isfinite(cap) or cap <= 0:
        raise ValueError("invalid market cap")
    return dict(ticker=ticker, sector=company["GICS Sector"], cik=cik,
                country="US", cap=cap, **result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sector")
    parser.add_argument("--tickers", nargs="+")
    args = parser.parse_args()
    if "@" not in os.getenv("SEC_IDENTITY", ""):
        parser.error("Set SEC_IDENTITY to your name and contact email")
    companies = csv.DictReader(download(UNIVERSE).splitlines())
    rows = []
    seen = set()
    for company in companies:
        if args.sector and company["GICS Sector"] != args.sector:
            continue
        if args.tickers and company["Symbol"] not in args.tickers:
            continue
        if company["CIK"] in seen:
            continue
        time.sleep(1)
        try:
            row = fetch(company)
            json.dumps(row, allow_nan=False)
            rows.append(row)
            seen.add(company["CIK"])
            print(company["Symbol"], "OK")
        except Exception as error:
            print(company["Symbol"], "skipped", repr(error))
            if getattr(error, "code", None) in (403, 429):
                break
    if not rows:
        raise SystemExit("No usable data. Check filters, SEC identity and provider access.")
    snapshot = {"date": str(dt.date.today()), "rows": rows}
    Path("snapshot.json").write_text(json.dumps(snapshot, indent=2))
    print(len(rows), "companies saved to snapshot.json")
