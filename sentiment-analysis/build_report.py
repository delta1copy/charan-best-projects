"""Build Capstone_Report_Customer_Sentiment_Analysis.pdf from capstone-report.md."""
import sys
from pathlib import Path

import markdown

BASE = Path(__file__).resolve().parent
md_text = (BASE / "capstone-report.md").read_text(encoding="utf-8")
body = markdown.markdown(md_text, extensions=["tables", "fenced_code"])

html = f"""<!doctype html><html><head><meta charset="utf-8">
<style>
@page {{ size: A4; margin: 20mm 18mm; }}
body {{ font-family: Georgia, 'Times New Roman', serif; font-size: 11.5pt; line-height: 1.55; color: #1a1a1a; }}
h1 {{ font-family: Arial, Helvetica, sans-serif; font-size: 22pt; color: #0f2a4a; border-bottom: 3px solid #0f2a4a; padding-bottom: 8px; }}
h2 {{ font-family: Arial, Helvetica, sans-serif; font-size: 15pt; color: #0f2a4a; margin-top: 26px; border-bottom: 1px solid #cbd5e1; padding-bottom: 4px; }}
h3 {{ font-family: Arial, Helvetica, sans-serif; font-size: 12.5pt; color: #1e3a5f; }}
table {{ border-collapse: collapse; width: 100%; margin: 12px 0; font-size: 10.5pt; }}
th, td {{ border: 1px solid #94a3b8; padding: 6px 8px; text-align: left; }}
th {{ background: #0f2a4a; color: #fff; font-family: Arial, Helvetica, sans-serif; }}
tr:nth-child(even) td {{ background: #f1f5f9; }}
code {{ font-family: 'Courier New', monospace; font-size: 10pt; background: #f1f5f9; padding: 1px 4px; }}
pre {{ background: #0f172a; color: #e2e8f0; padding: 14px; border-radius: 6px; overflow-x: auto; font-size: 9.5pt; line-height: 1.45; }}
pre code {{ background: none; color: inherit; padding: 0; }}
hr {{ border: none; border-top: 1px solid #cbd5e1; margin: 20px 0; }}
strong {{ color: #0f2a4a; }}
</style></head><body>{body}</body></html>"""

html_path = BASE / "capstone-report.html"
html_path.write_text(html, encoding="utf-8")

from playwright.sync_api import sync_playwright

pdf_path = BASE / "Capstone_Report_Customer_Sentiment_Analysis.pdf"
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(html_path.as_uri())
    page.pdf(path=str(pdf_path), format="A4", margin={"top": "20mm", "bottom": "20mm", "left": "18mm", "right": "18mm"})
    browser.close()

print("PDF:", pdf_path, pdf_path.stat().st_size, "bytes")
