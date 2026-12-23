import json
import unittest
from pathlib import Path
from fetch import metrics


class ScreenTest(unittest.TestCase):
    def test_metrics(self):
        facts = {}
        for name, values in {
            "Revenues": {2019: 100, 2023: 180, 2024: 200},
            "EarningsPerShareDiluted": {2023: 4, 2024: 5},
            "OperatingIncomeLoss": {2024: 40},
            "DepreciationDepletionAndAmortization": {2024: 10},
            "CashAndCashEquivalentsAtCarryingValue": {2023: 20, 2024: 20},
            "LongTermDebtCurrent": {2023: 10, 2024: 10},
            "LongTermDebtNoncurrent": {2023: 60, 2024: 60},
            "StockholdersEquity": {2023: 40, 2024: 60},
        }.items():
            unit = "USD/shares" if name.startswith("Earnings") else "USD"
            facts[name] = {"units": {unit: [
                dict(form="10-K", start=f"{year}-01-01", end=f"{year}-12-31",
                     filed=f"{year+1}-01-31", val=value) for year, value in values.items()]}}
        row = metrics(facts, lambda day: 100)
        self.assertAlmostEqual(row["roic"], 31.6)
        self.assertAlmostEqual(row["growth"], 14.8698355)
        self.assertEqual((row["debt"], row["pe"], row["previousPe"]), (1, 20, 25))

    def test_browser(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path="/usr/bin/chromium")
            page = browser.new_page()
            page.set_content(Path("index.html").read_text(encoding="utf-8"))
            page.set_default_timeout(2500)
            self.assertIn("Fictional", page.inner_text("#badge"))
            page.locator(".why").first.click()
            self.assertEqual(page.locator("#content .lesson").count(), 5)
            page.press("body", "Escape")
            page.locator(".star").first.click()
            page.click("#saved")
            self.assertEqual(page.locator(".company").count(), 1)
            page.click("#learn")
            self.assertIn("14.87%", page.inner_text("#calculation"))
            page.fill("#after", "100")
            self.assertIn("0.00%", page.inner_text("#calculation"))
            page.click("#discover")
            page.select_option("#sector", "Energy")
            self.assertIn("15 US companies in Energy", page.inner_text("#brief"))
            page.click("#ask")
            self.assertNotIn("Daybreak", page.inner_text("#brief"))
            page.press("body", "Escape")
            page.click("#source")
            row = dict(country="US", sector="Energy", ticker="TEST", cik="123", cap=3,
                       growth=14, roic=20, debt=1, pe=12, previousPe=14)
            data = dict(date="2025-01-01", rows=[row, dict(row, cap=2), dict(row, debt=2),
                         dict(row, pe=14), dict(row, sector="Industrials"), dict(row, roic=15),
                         dict(row, growth=12), dict(row, ticker="BEST", roic=25)])
            page.set_input_files("#file", dict(name="test.json", mimeType="application/json",
                                               buffer=json.dumps(data).encode()))
            page.wait_for_selector("#popup", state="hidden")
            page.click("#numbers summary")
            page.wait_for_selector("td")
            self.assertIn("BEST, TEST", page.inner_text("#brief"))
            self.assertEqual(page.locator("tr").count(), 3)
            page.click("#tune")
            page.fill("#limit", "1")
            self.assertNotIn("TEST", page.inner_text("#brief"))
            page.click("#cards button:nth-child(2)")
            self.assertIn("Showing 0", page.inner_text("#status"))
            page.set_viewport_size(dict(width=375, height=800))
            self.assertTrue(page.evaluate("document.body.scrollWidth <= innerWidth"))
            browser.close()
