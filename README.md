# Scope · US equity screener

Download the repository ZIP, extract it and open **index.html** in a browser. No build, hosting, API key or account required for the interface.

1. Choose a sector. Quality growth defaults to 15 companies, market cap above $2B, 5-year sales CAGR above 12%, ROIC above 15%, net debt below 2× EBITDA and declining positive P/E.
2. Adjust any threshold or switch to Rapid growth or Low leverage. Reset restores the strategy while keeping your sector.
3. Copy the prompt into a web-enabled research assistant. It asks for evidence from the latest 10-K. The app itself does not read filings with AI or spend tokens.

## Optional local screening

Use Python 3.11+ in this directory. For macOS or Linux run

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export SEC_IDENTITY="Your Name your.email@example.com"
python fetch.py --sector "Information Technology"
```

For Windows PowerShell run

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:SEC_IDENTITY="Your Name your.email@example.com"
.\.venv\Scripts\python.exe fetch.py --sector "Information Technology"
```

Replace the example with your real contact for [SEC fair access](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data). Only SEC requests include that identity. Use one process at a time. Omit the sector for the full constituent list or use `--tickers AAPL MSFT` for a short run. Select **Load data** and choose the resulting snapshot.json. Each successful run replaces the previous snapshot. Check console skips and snapshot date before loading. Reload the page to clear imported data. With zero matches the prompt stays broad so an assistant can search beyond the snapshot.

## Data and caveats

- The local universe starts with [S&P 500 constituents](https://github.com/datasets/s-and-p-500-companies), one share class per CIK, filtered by US headquarters and USD. It excludes many US stocks. The fetcher uses [Yahoo Finance via yfinance](https://github.com/ranaroussi/yfinance) for personal research and SEC company facts for annual financials. Access limits and missing tags may exclude companies and bias rankings.
- Cap is the provider's latest market cap in billions. Growth compares latest available annual revenue to five fiscal years earlier. ROIC estimates operating income after an assumed 21% tax divided by average beginning and ending equity plus debt less cash. Debt includes current and noncurrent long-term debt and short-term borrowings when tagged. EBITDA approximates operating income plus depreciation and amortization. Confirm lease classification and unusual items manually.
- P/E uses split-adjusted fiscal close and reported diluted EPS. Splits, restatements, stale data and inconsistent tags can distort comparisons. Verify against the original filings. Financial institutions need sector-specific measures.
- Screening is for research only. No trading or investment advice.

## Tests

Install Playwright with `python -m pip install playwright` and run `python -m unittest -v` on Linux with Chromium at /usr/bin/chromium. The tests use synthetic values and make no market data requests.
