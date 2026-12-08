"""One PDF of the whole project: build story, screenshots, business report and next phase.
Run from the repository root after business_report/build.py:  python3 business_report/full_pdf.py
"""
import subprocess, tempfile
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
D = Path("docs").resolve()
OUT = D / "World_Bank_Project_Complete.pdf"
img = lambda p: (D / p).as_uri()
pages = []


def page(kicker, title, body, text=""):
    pages.append(f'<div class="p"><header><small>{kicker}</small><h1>{title}</h1></header>'
                 + (f'<p class="lead">{text}</p>' if text else "") + f"<main>{body}</main></div>")


def figure(kicker, title, path, text):
    page(kicker, title, f'<img src="{img(path)}">', text)


def table(rows):
    return "<table>" + "".join("<tr>" + "".join(f"<{t}>{c}</{t}>" for c in r) + "</tr>" for i, r in enumerate(rows) for t in ["th" if i == 0 else "td"]) + "</table>"


def divider(n, title, text):
    pages.append(f'<div class="p cover"><small>PART {n}</small><h1>{title}</h1><p>{text}</p></div>')


pages.append('<div class="p cover"><small>PROJECT REPORT</small><h1>World Bank Data Warehouse<br>and Reporting on AWS</h1>'
             '<p>From a public API to a warehouse, published reports and a business analysis.</p>'
             '<p class="by">Built by <b>Syed Saqlain Raza Shah Bukhari</b><br>December 2026</p></div>')
page("Contents", "What is in this document", table([["Part", "Covers"], ["1. The build", "Purpose, architecture, data, ETL checks and security"],
     ["2. Reports on Report Server", "Screenshots of the dashboard and reports"], ["3. Business report", "World economy, Pakistan, trade, health and access"],
     ["4. Next phase", "What is pending and how I will implement it"]]))
divider(1, "The build", "How the pipeline works and how I checked it.")
page("Overview", "What I built and why", table([["Item", "Detail"], ["Goal", "Practise the full data engineering cycle on cloud servers"],
     ["Source", "World Bank Open Data API: GDP and total population"], ["Servers", "Two Amazon EC2 Windows servers, Sydney region"],
     ["Database", "SQL Server 2025: WorldBank (source) and WorldBankDW (warehouse)"], ["ETL", "SSIS package, generated in code and run from the SSIS catalog"],
     ["Reporting", "Power BI Report Server: dashboard, five case studies, country report"]]),
     "I load data for 217 countries, transform it into a warehouse and publish reports from it.")
figure("Architecture", "Two servers, one data path", "assets/architecture-light.svg", "Python loads the source database; SSIS on the second server filters, enriches and scales it into the warehouse.")
page("Data", "Tables and row counts", table([["Table", "Rows", "Holds"], ["wb.country", "217", "Countries, aggregates excluded"], ["wb.indicator", "2", "GDP and population"],
     ["wb.indicator_value", "11,070", "Values, 2000-2025"], ["dw.dim_country", "217", "Country, region, income level"], ["dw.fact_indicator", "6,811", "Scaled values, 2010-2025"]]),
     "The fact table holds one row per country, indicator and year.")
page("Quality and security", "Checks I ran", table([["Check", "Result"], ["Second Python load", "No duplicates"], ["SSIS package run twice", "Succeeded with identical counts"],
     ["Warehouse facts against source", "6,811 = 6,811"], ["Largest scaling error", "0"], ["ETL login", "Limited rights, checked by impersonation"], ["Network", "Port 1433 open only to the SSIS server"]]),
     "Limits: self-signed certificates, unencrypted disks, no backups or scheduling. This is a lab, not production.")
figure("Evidence", "SSIS run output", "evidence/ssis-run.png", "Output of the second successful run.")
divider(2, "Reports on Report Server", "Screenshots from the SQL server.")
for path, title, text in (("portal-home", "Report portal", "The published items."), ("powerbi-measures-page", "Dashboard: measures", "Four DAX measures, GDP by region and a year filter, shown for 2024."),
        ("powerbi-dashboard", "Dashboard: trends", "GDP and population by year, filtered to Albania, while being built in Power BI Desktop."),
        ("web-report", "Country report", "Pick a country to see GDP and population by year."), ("case-studies-folder", "Case studies", "Five reports, each answering one question."),
        ("case-study-pakistan", "Pakistan and neighbours", "GDP per person compared across seven countries.")):
    figure("Report Server", title, f"evidence/{path}.png", text)
divider(3, "Business report", "Analysis of World Bank data. The trade, health and access pages read the API directly and are not yet in the warehouse.")
pages += [f'<div class="p"><img class="full" src="{img(f"business-report/page-{i:02d}.png")}"></div>' for i in range(2, 18)]
divider(4, "Next phase", "Pending work. None of it has been started.")
figure("Status", "Built and pending", "assets/status-light.svg", "")
figure("Plan", "Implementation steps", "assets/plan-light.svg", "Each step has a check that tells me it is finished.")
figure("Design", "Target data model", "assets/target-model-light.svg", "Solid boxes exist today; dashed boxes are planned.")

CSS = """@page{size:1600px 900px;margin:0}*{box-sizing:border-box;margin:0}body{font-family:'Helvetica Neue',Arial,sans-serif;-webkit-print-color-adjust:exact}
.p{width:1600px;height:900px;position:relative;overflow:hidden;background:#f1f5f9;page-break-after:always;display:flex;flex-direction:column}
header{background:#0b1f3a;color:#fff;padding:26px 56px;height:132px;flex:none}header small,.cover small{color:#5eead4;letter-spacing:3px;text-transform:uppercase;font-weight:700}header h1{font-size:36px;margin-top:10px}
.lead{font-size:21px;color:#334155;padding:22px 56px 0}main{margin:22px 56px 40px;flex:1;min-height:0;background:#fff;border-radius:18px;padding:28px;display:flex;align-items:center;justify-content:center}
main img{width:100%;height:100%;object-fit:contain}table{width:100%;border-collapse:collapse;font-size:23px;align-self:flex-start}th{text-align:left;border-bottom:3px solid #0b1f3a;padding:14px;color:#64748b}td{padding:17px 14px;border-bottom:1px solid #e2e8f0;color:#0b1f3a}
.cover{background:linear-gradient(135deg,#0b1f3a,#123a6b 60%,#0f766e);color:#fff;padding:0 110px;justify-content:center}.cover h1{font-size:68px;line-height:1.15;margin:28px 0}.cover p{font-size:26px;color:#cbd5e1}.cover .by{margin-top:110px;font-size:23px}.full{width:1600px;height:900px}"""

tmp = Path(tempfile.mkdtemp())
(tmp / "all.html").write_text(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>' + "".join(pages))
subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp / 'c'}", "--no-pdf-header-footer",
                f"--print-to-pdf={OUT}", (tmp / "all.html").as_uri()], check=True, capture_output=True)
print(len(pages), "pages")
