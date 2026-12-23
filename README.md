# Scope · Stock explorer

**Start here** — [Download index.html](https://github.com/Ritz341/Equity-research-terminal/raw/refs/heads/main/index.html), then double-click the downloaded file. If your browser displays code, use the download button on [the file page](https://github.com/Ritz341/Equity-research-terminal/blob/main/index.html). No server, installation, API key or account needed.

1. **Explore** starts with 33 fictional practice companies across 11 sectors. Choose a goal and a sector. Select **Why it fits** to see the filters explained.
2. Use **☆** to save examples and **Saved → Compare all numbers** to compare them. Saved identifiers stay in your browser where local storage is available. Only companies from the current dataset appear.
3. **Learn** includes a sales growth calculator, glossary and guide to annual reports.
4. **Adjust filters** changes the cutoffs. Efficient businesses defaults to 15 companies, market cap above $2B, 5-year sales growth above 12%, ROIC above 15%, net debt below 2× EBITDA and declining positive P/E.
5. **Get research prompt** prepares a question about real companies. Copy it into a web-enabled assistant to request evidence from the latest 10-K. Fictional examples are excluded. Scope itself makes no AI calls.
6. For actual market data, choose **Import data** after following the steps below. Switch back with **Import data → Use examples**.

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

Replace the example with your real contact for [SEC fair access](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data). Only SEC requests include that identity. Use one process at a time. Omit the sector for the full constituent list or use `--tickers AAPL MSFT` for a short run. Select **Import data → Choose JSON file** and choose the resulting snapshot.json. Each successful run replaces the previous snapshot. Check console skips and snapshot date before loading. Reload the page to clear imported data. With zero matches the prompt stays broad so an assistant can search beyond the snapshot.

## Data and caveats

- The local universe starts with [S&P 500 constituents](https://github.com/datasets/s-and-p-500-companies), one share class per CIK, filtered by US headquarters and USD. It excludes many US stocks. The fetcher uses [Yahoo Finance via yfinance](https://github.com/ranaroussi/yfinance) for personal research and SEC company facts for annual financials. Access limits and missing tags may exclude companies and bias rankings.
- Cap is the provider's latest market cap in billions. Growth compares latest available annual revenue to five fiscal years earlier. ROIC estimates operating income after an assumed 21% tax divided by average beginning and ending equity plus debt less cash. Debt includes current and noncurrent long-term debt and short-term borrowings when tagged. EBITDA approximates operating income plus depreciation and amortization. Confirm lease classification and unusual items manually.
- P/E uses split-adjusted fiscal close and reported diluted EPS. Splits, restatements, stale data and inconsistent tags can distort comparisons. Verify against the original filings. Financial institutions need sector-specific measures.
- Screening is for research only. No trading or investment advice.

## Tests

Install Playwright with `python -m pip install playwright` and run `python -m unittest -v` on Linux with Chromium at /usr/bin/chromium. The tests use synthetic values and make no market data requests.
