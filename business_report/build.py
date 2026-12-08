"""Build the business report: one 1600x900 screen per page, as HTML, PNG and PDF.

All figures are World Bank data: data.csv (countries) and topics.csv (regional trade, health, access).
Run from the repository root:  python3 business_report/build.py
"""
import csv, html, subprocess, tempfile
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT = Path("docs/business-report")
NAVY, BLUE, TEAL, GOLD, RED, GREY, PURPLE = "#0b1f3a", "#2563eb", "#0d9488", "#d97706", "#dc2626", "#94a3b8", "#7c3aed"
PALETTE = [BLUE, TEAL, PURPLE, GOLD, RED, "#16a34a", "#475569"]
YEARS = list(range(2010, 2025))

rows = list(csv.DictReader(open("business_report/data.csv")))
G = {(r["country"], int(r["year"])): float(r["gdp_usd"]) for r in rows if r["gdp_usd"]}
P = {(r["country"], int(r["year"])): float(r["population"]) for r in rows if r["population"]}
REGION = {r["country"]: r["region"] for r in rows}
SHORT = {"Middle East, North Africa, Afghanistan & Pakistan": "Middle East, N. Africa, Afg. & Pak.",
         "Russian Federation": "Russia", "Iran, Islamic Rep.": "Iran", "Korea, Rep.": "Korea",
         "Egypt, Arab Rep.": "Egypt", "Congo, Dem. Rep.": "DR Congo"}
nm = lambda c: SHORT.get(c, c)
REGIONS = sorted(set(REGION.values()))


def tot(year, countries=None):
    cs = countries or REGION
    return sum(G.get((c, year), 0) for c in cs)


def popt(year, countries=None, with_gdp=False):
    cs = countries or REGION
    return sum(P.get((c, year), 0) for c in cs if not with_gdp or (c, year) in G)


def per(c, y):
    return G[c, y] / P[c, y]


def money(v):
    return f"US${v/1e12:.1f}tn" if v >= 1e12 else f"US${v/1e9:,.0f}bn"


def esc(s):
    return html.escape(str(s))


def T(x, y, s, size=18, fill="#334155", w=400, a="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{a}">{esc(s)}</text>'


def svg(w, h, body):
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">{"".join(body)}</svg>'


def hbars(data, fmt, w=1010, h=560, colour=BLUE, hi=(), label_w=270):
    lo, top = min(0, min(v for _, v in data)), max(0, max(v for _, v in data))
    k = (w - label_w - 150) / (top - lo)
    zero, step, o = label_w - lo * k + 10, h / len(data), []
    for i, (lab, v) in enumerate(data):
        y = i * step + step / 2
        bh = min(step * .64, 34)
        c = GOLD if lab in hi else (RED if v < 0 else colour)
        o.append(T(label_w - 10, y + 6, nm(lab), 17, NAVY, 700 if lab in hi else 400, "end"))
        o.append(f'<rect x="{min(zero, zero+v*k):.1f}" y="{y-bh/2:.1f}" width="{max(abs(v*k),2):.1f}" height="{bh:.1f}" rx="5" fill="{c}"/>')
        o.append(T(max(zero, zero + v * k) + 10, y + 6, fmt(v), 16, "#475569", 600))
    return svg(w, h, o)


def lines(series, fmt, w=1010, h=520, years=YEARS, zero=True):
    vals = [v for _, vs, _ in series for v in vs]
    lo, hi = (0 if zero else min(vals) * .95), max(vals) * 1.05
    X = lambda i: 90 + i * (w - 120) / (len(years) - 1)
    Y = lambda v: h - 70 - (v - lo) / (hi - lo) * (h - 100)
    o = []
    for k in range(5):
        v = lo + (hi - lo) * k / 4
        o += [f'<path d="M90 {Y(v):.1f}H{w-30}" stroke="#e2e8f0"/>', T(78, Y(v) + 5, fmt(v), 14, "#94a3b8", a="end")]
    o += [T(X(i), h - 44, y, 14, "#94a3b8", a="middle") for i, y in enumerate(years) if y % 2 == 0]
    lx = 90
    for name, vs, c in series:
        pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vs))
        o.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="4" stroke-linejoin="round"/>')
        o += [f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="4" fill="{c}"/>' for i, v in enumerate(vs)]
        o += [f'<rect x="{lx}" y="{h-18}" width="14" height="14" rx="3" fill="{c}"/>', T(lx + 22, h - 6, name, 15)]
        lx += 40 + len(name) * 8.4
    return svg(w, h, o)


def columns(data, fmt, w=500, h=250, colour=TEAL):
    top, step, o = max(v for _, v in data), w / len(data), []
    for i, (lab, v) in enumerate(data):
        bh = v / top * (h - 60)
        o.append(f'<rect x="{i*step+step*.15:.1f}" y="{h-30-bh:.1f}" width="{step*.7:.1f}" height="{bh:.1f}" rx="4" fill="{colour}"/>')
        o += [T(i * step + step / 2, h - 36 - bh, fmt(v), 12, "#475569", 600, "middle"), T(i * step + step / 2, h - 8, lab, 13, "#94a3b8", a="middle")]
    return svg(w, h, o)


def table(head, body):
    h = "".join(f"<th>{esc(c)}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in body)
    return f"<table><tr>{h}</tr>{b}</table>"


def kpis(items):
    return '<div class="kpis">' + "".join(f'<div class="kpi"><span>{esc(l)}</span><b>{esc(v)}</b><i>{esc(s)}</i></div>' for l, v, s in items) + "</div>"


def notes(shows, matters, care):
    return "".join(f'<h3 class="{c}">{h}</h3><p>{esc(t)}</p>' for c, h, t in
                   (("a", "What it shows", shows), ("b", "Why it matters", matters), ("c", "Read with care", care)))


pages = []


def page(section, headline, main, side=None, simulated=False):
    pages.append((section, headline, main, side, simulated))


# ---------------- figures
g24, g10, p24, p10 = tot(2024), tot(2010), popt(2024), popt(2010)
pc24, pc10 = g24 / popt(2024, with_gdp=True), g10 / popt(2010, with_gdp=True)
rank = sorted((c for c in REGION if (c, 2024) in G), key=lambda c: -G[c, 2024])
top10 = rank[:10]
reg = sorted(((r, [c for c in REGION if REGION[c] == r]) for r in REGIONS), key=lambda x: -tot(2024, x[1]))
rpc = sorted(((r, tot(2024, cs) / popt(2024, cs, True)) for r, cs in reg), key=lambda x: -x[1])
peers = ["China", "Iran, Islamic Rep.", "Sri Lanka", "Bangladesh", "India", "Pakistan", "Afghanistan"]
big19 = sorted((c for c in REGION if (c, 2019) in G), key=lambda c: -G[c, 2019])[:15]
shock = sorted(((c, 100 * (G[c, 2020] / G[c, 2019] - 1)) for c in big19), key=lambda x: x[1])
below = [c for c in big19 if G[c, 2021] < G[c, 2019]]
leaders = sorted((c for c in REGION if (c, 2024) in G and P.get((c, 2024), 0) >= 1e6), key=lambda c: -per(c, 2024))[:10]
growth = sorted(((c, 100 * ((G[c, 2024] / G[c, 2014]) ** .1 - 1)) for c in rank[:30] if (c, 2014) in G), key=lambda x: -x[1])
popular = sorted((c for c in REGION if (c, 2024) in P), key=lambda c: -P[c, 2024])[:10]
share10 = 100 * sum(G[c, 2024] for c in top10) / g24

page("cover", "", "")
page("Executive summary", "A larger, richer and still very uneven world economy",
     kpis([("World GDP, 2024", money(g24), f"{100*(g24/g10-1):+.0f}% since 2010"), ("Population, 2024", f"{p24/1e9:.2f}bn", f"{100*(p24/p10-1):+.0f}% since 2010"),
           ("GDP per person", f"US${pc24:,.0f}", f"{100*(pc24/pc10-1):+.0f}% since 2010"), ("Share of top 10 economies", f"{share10:.0f}%", "of world GDP")])
     + '<ol class="find">' + "".join(f"<li>{esc(s)}</li>" for s in (
         f"{nm(top10[0])} ({money(G[top10[0],2024])}) and {nm(top10[1])} ({money(G[top10[1],2024])}) are far ahead of every other economy.",
         f"{nm(reg[0][0])} and {nm(reg[1][0])} each produce more than a quarter of world output.",
         f"Income per person in {nm(rpc[0][0])} is about {rpc[0][1]/rpc[-1][1]:.0f} times that of {nm(rpc[-1][0])}.",
         f"In 2020, {sum(v<0 for _,v in shock)} of the 15 largest economies shrank; {len(below)} were still below 2019 in 2021.",
         f"Pakistan's GDP per person was US${per('Pakistan',2024):,.0f}, about {per('Pakistan',2024)/pc24*100:.0f}% of the world average.")) + "</ol>",
     notes("The headline position in 2024 and the change since 2010, across 217 countries and territories.",
           "Gives leadership the scale, concentration and gaps before any country-level decision.",
           "All money values are current US dollars: changes include inflation and exchange-rate movement. They are not real growth."))
page("World at a glance", f"World GDP rose from {money(g10)} to {money(g24)}",
     lines([("World GDP, US$ trillion", [tot(y) / 1e12 for y in YEARS], BLUE)], lambda v: f"{v:.0f}"),
     notes("Total GDP by year, 2010 to 2024. The dips in 2015 and 2020 stand out.",
           "Sets the backdrop: market size grew over the period but not in a straight line.",
           "2015 was a year of a strong US dollar, which lowers other countries' output when converted. Missing country-years are not estimated."))
page("Largest economies", f"Ten economies produce {share10:.0f}% of world output",
     hbars([(c, G[c, 2024] / 1e12) for c in top10], lambda v: f"US${v:.1f}tn"),
     notes(f"The ten largest economies in 2024. {nm(top10[0])} alone is {100*G[top10[0],2024]/g24:.0f}% of the world total.",
           "Market-size priority: exposure, demand and supply risk cluster in a few countries.",
           "Size is not prosperity. Compare with the income-per-person pages."))
page("Regional comparison", "Three regions account for most of the world economy",
     hbars([(r, tot(2024, cs) / 1e12) for r, cs in reg], lambda v: f"US${v:.1f}tn", h=320, label_w=330)
     + table(["Region", "Share of GDP", "Population", "Change in GDP since 2010"],
             [(nm(r), f"{100*tot(2024,cs)/g24:.1f}%", f"{popt(2024,cs)/1e9:.2f}bn", f"{100*(tot(2024,cs)/tot(2010,cs)-1):+.0f}%") for r, cs in reg]),
     notes("GDP, share, population and change since 2010 by World Bank region.",
           "Helps allocate attention: where output is today and where it has been expanding.",
           "Region groupings follow the World Bank's current classification."))
page("Prosperity gap", "Where output is produced is not where most people live",
     hbars(rpc, lambda v: f"US${v:,.0f}", label_w=330),
     notes("GDP per person by region, 2024, weighted by population.",
           "Purchasing power differs by more than an order of magnitude, which affects pricing, product mix and development priorities.",
           "Current US dollars, not adjusted for purchasing power parity, so living standards in lower-price countries are understated."))
pk_g = [G["Pakistan", y] / 1e9 for y in YEARS]
page("Country focus: Pakistan", f"Pakistan's economy reached {money(G['Pakistan',2024])} in 2024",
     lines([("GDP, US$ billion", pk_g, TEAL)], lambda v: f"{v:.0f}", h=330)
     + '<div class="two"><div><h4>Population, millions</h4>' + columns([(str(y)[2:], P["Pakistan", y] / 1e6) for y in YEARS], lambda v: f"{v:.0f}")
     + '</div><div><h4>GDP per person, US$</h4>' + columns([(str(y)[2:], per("Pakistan", y)) for y in YEARS], lambda v: f"{v/1000:.1f}k", colour=BLUE) + "</div></div>",
     notes(f"GDP, population and GDP per person, 2010 to 2024. Population grew {100*(P['Pakistan',2024]/P['Pakistan',2010]-1):.0f}%; GDP grew {100*(pk_g[-1]/pk_g[0]-1):.0f}%.",
           "Growth per person is what households feel; fast population growth absorbs part of the increase in output.",
           "Falls in 2019, 2020 and 2023 in dollar terms coincide with a weaker rupee."))
page("Regional peers", "Pakistan trails most neighbouring economies per person",
     hbars(sorted(((c, per(c, 2024)) for c in peers), key=lambda x: -x[1]), lambda v: f"US${v:,.0f}", h=330, hi=("Pakistan",))
     + table(["Country", "GDP", "Population (m)", "GDP per person, 2010", "2024"],
             [(nm(c), money(G[c, 2024]), f"{P[c,2024]/1e6:,.0f}", f"US${per(c,2010):,.0f}" if (c, 2010) in G else "n/a", f"US${per(c,2024):,.0f}") for c in peers]),
     notes("Seven neighbouring or nearby economies compared on size, population and income per person.",
           "A peer benchmark is a more useful target than a world average.",
           "Exchange-rate regimes differ widely, which affects dollar comparisons, notably for Iran."))
page("Shock and resilience", "2020 hit large economies very unevenly",
     hbars(shock, lambda v: f"{v:+.1f}%", h=560),
     notes(f"Change in GDP from 2019 to 2020 for the 15 largest economies of 2019. By 2021 still below 2019: {', '.join(nm(c) for c in below)}.",
           "Shows which markets carried the most downside in a global shock; useful for stress-testing plans.",
           "Dollar values mix the economic contraction with currency movement, especially for Brazil, Mexico and Russia."))
page("Income leaders", "The highest incomes are in small and mid-sized economies",
     hbars([(c, per(c, 2024)) for c in leaders], lambda v: f"US${v:,.0f}"),
     notes("Top ten by GDP per person in 2024, among countries with at least one million people.",
           "Points to premium markets that a size ranking hides.",
           "GDP per person is not household income. Multinational profits raise Ireland's figure considerably."))
page("Momentum", "Fastest expansion among the 30 largest economies",
     hbars(growth[:12], lambda v: f"{v:.1f}% a year", colour=TEAL),
     notes("Compound annual change in dollar GDP, 2014 to 2024, for the 30 largest economies of 2024.",
           "Indicates where markets have been enlarging fastest in hard-currency terms.",
           "Past growth is not a forecast. These are nominal dollar rates."))
page("Demographics", "Population is concentrated, and income differs sharply within the top ten",
     hbars([(c, P[c, 2024] / 1e6) for c in popular], lambda v: f"{v:,.0f}m", h=330, colour=PURPLE, hi=("Pakistan",))
     + table(["Country", "Change since 2010", "GDP per person"],
             [(nm(c), f"{100*(P[c,2024]/P[c,2010]-1):+.0f}%", f"US${per(c,2024):,.0f}" if (c, 2024) in G else "n/a") for c in popular[:6]]),
     notes("The ten most populous countries in 2024, with population change and income per person.",
           "Long-run demand for food, energy, jobs and services follows population.",
           "Population figures are World Bank estimates."))
page("How the numbers are produced", "A controlled pipeline from public source to report",
     '<div class="flow">' + "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in (
         ("World Bank API", "GDP and population"), ("Python loader", "paging, retries, no duplicates"), ("Source database", "SQL Server 2025"),
         ("SSIS ETL", "filter, look up, scale"), ("Warehouse", "dimension and fact"), ("Report Server", "dashboard and reports"))) + "</div>"
     + table(["Control", "Result in the lab run"], [("Countries loaded", "217"), ("Source values, 2000-2025", "11,070"), ("Warehouse facts, 2010-2025", "6,811 (equal to source)"),
             ("Package run twice", "Succeeded, identical counts"), ("Largest scaling error", "0"), ("ETL login", "Limited rights, checked")]),
     notes("The architecture built on two Amazon EC2 servers and the checks applied to it.",
           "Decision-makers can trace a number back to its public source.",
           "This is a lab build: no scheduling, backups or disk encryption yet. Report figures were read from the same public API on 9 December 2026; the trade, health and access pages read it directly and are not yet in the warehouse."))


TOPICS = list(csv.DictReader(open("business_report/topics.csv")))


def topic(section, a, b, headline, shows, matters, care):
    def values(m):
        d = {}
        for r in TOPICS:
            if r["measure"] == m:
                d.setdefault(int(r["year"]), {})[r["region"]] = float(r["value"])
        return {y: v for y, v in d.items() if len(v) == 7}
    va, vb = values(a[0]), values(b[0])
    ys, last = sorted(va), max(vb)
    names = sorted(va[ys[-1]], key=lambda n: -va[ys[-1]][n])
    series = [(nm(n).replace("Middle East, N. Africa, Afg. & Pak.", "M. East group"), [va[y][n] for y in ys], PALETTE[i]) for i, n in enumerate(names)]
    chart = lines(series[:4], lambda v: f"{v:.0f}", h=300, years=ys, zero=False)
    page(section, headline,
         f"<h4>{a[1]}: the four highest regions in {ys[-1]}</h4>" + chart
         + f"<h4>{b[1]}, {last}</h4>" + hbars(sorted(vb[last].items(), key=lambda x: -x[1]), lambda v: f"{v:.1f}", h=270, label_w=330),
         notes(shows, matters, care))


topic("Trade", ("exports", "Exports, % of GDP"), ("imports", "Imports, % of GDP"), "How open each region is to trade",
      "Exports and imports of goods and services as a share of GDP.", "Trade-heavy regions are more exposed to tariffs, shipping disruption and external demand.",
      "Regional aggregates include trade between countries of the same region.")
topic("Health", ("life", "Life expectancy, years"), ("health", "Health spending, % of GDP"), "Health outcomes against health spending",
      "Life expectancy at birth over time and current health spending as a share of GDP.", "Shows that a larger share spent does not by itself mean longer lives.",
      "The two measures can end in different years. Spending share says nothing about spending per person.")
topic("Digital and energy access", ("internet", "Internet users, % of population"), ("electricity", "Electricity access, % of population"), "Who is connected",
      "Internet use over time and access to electricity by region.", "Sizes the reachable market for digital services and the remaining infrastructure gap.",
      "Recent internet figures are partly estimates.")
page("Recommendations", "What to do next",
     table(["Priority", "Action", "Benefit"], [
         ("1", "Schedule the load and dashboard refresh", "Figures stay current without manual work"),
         ("2", "Add real-growth and purchasing-power indicators", "Removes the main distortion of dollar comparisons"),
         ("3", "Load trade, health and internet indicators into the warehouse", "These topics join the dashboard on Report Server"),
         ("4", "Add backups, encryption and trusted certificates", "Required before any production use"),
         ("5", "Add an Analysis Services model", "One shared set of measures for all reports")]),
     notes("Five actions, in suggested order.", "Moves the work from a demonstration towards a dependable service.",
           "Effort and cost have not been estimated. The EC2 instances incur charges while running."))

CSS = f"""@page{{size:1600px 900px;margin:0}}*{{box-sizing:border-box;margin:0}}body{{font-family:'Helvetica Neue',Arial,sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.p{{width:1600px;height:900px;position:relative;overflow:hidden;background:#f1f5f9;page-break-after:always}}
header{{background:{NAVY};color:#fff;height:132px;padding:26px 56px}}header small{{color:#5eead4;font-size:15px;letter-spacing:3px;text-transform:uppercase;font-weight:700}}
header h1{{font-size:36px;margin-top:10px}}main{{position:absolute;left:40px;top:156px;width:1080px;height:694px;background:#fff;border-radius:18px;padding:30px 34px;box-shadow:0 4px 20px #0b1f3a14}}
aside{{position:absolute;right:40px;top:156px;width:400px;height:694px;background:#fff;border-radius:18px;padding:30px;box-shadow:0 4px 20px #0b1f3a14}}
h3{{font-size:15px;text-transform:uppercase;letter-spacing:2px;margin-bottom:10px;padding-left:12px;border-left:5px solid}}h3.a{{border-color:{BLUE}}}h3.b{{border-color:{TEAL}}}h3.c{{border-color:{GOLD}}}
aside p{{font-size:18px;line-height:1.55;color:#334155;margin-bottom:32px}}h4{{font-size:16px;color:{NAVY};margin:4px 0}}
footer{{position:absolute;left:56px;right:56px;bottom:16px;display:flex;justify-content:space-between;font-size:13px;color:#64748b}}
.kpis{{display:flex;gap:16px;margin-bottom:28px}}.kpi{{flex:1;border-radius:14px;padding:20px;background:linear-gradient(135deg,{NAVY},#1e40af);color:#fff}}.kpi span{{font-size:14px;color:#bfdbfe}}.kpi b{{display:block;font-size:34px;margin:10px 0 6px}}.kpi i{{font-style:normal;font-size:13px;color:#5eead4}}
.find{{padding-left:24px;font-size:22px;line-height:1.45;color:{NAVY}}}.find li{{margin-bottom:22px;padding-left:8px}}
table{{width:100%;border-collapse:collapse;margin-top:14px;font-size:16px}}th{{text-align:left;color:#64748b;font-size:13px;text-transform:uppercase;border-bottom:2px solid {NAVY};padding:8px}}td{{padding:7px 8px;border-bottom:1px solid #e2e8f0;color:{NAVY}}}
.two{{display:flex;gap:12px}}.flow{{display:flex;gap:10px;margin:10px 0 36px}}.flow div{{flex:1;border-top:6px solid {TEAL};background:#f1f5f9;border-radius:10px;padding:18px 12px;min-height:130px}}.flow b{{display:block;color:{NAVY};font-size:17px;margin-bottom:10px}}.flow span{{font-size:14px;color:#475569}}
.sim{{position:absolute;right:56px;top:46px;background:#fef3c7;color:#92400e;border:2px solid {GOLD};border-radius:30px;padding:10px 24px;font-weight:800;letter-spacing:1px}}
.cover{{background:linear-gradient(135deg,{NAVY} 0%,#123a6b 60%,#0f766e 100%);color:#fff;padding:120px 110px}}.cover small{{color:#5eead4;letter-spacing:4px;font-weight:700;font-size:18px}}.cover h1{{font-size:78px;line-height:1.1;margin:30px 0}}.cover p{{font-size:26px;color:#cbd5e1;max-width:900px;line-height:1.5}}.cover .by{{position:absolute;bottom:90px;font-size:21px}}"""


def render(i, p):
    section, headline, main, side, sim = p
    if section == "cover":
        return ('<div class="p cover"><small>BUSINESS INTELLIGENCE REPORT</small><h1>The world economy<br>in numbers, 2010 to 2024</h1>'
                '<p>GDP, population and income across 217 countries and territories, with a country focus on Pakistan, trade, health and digital access.</p>'
                '<div class="by">Built by <b>Syed Saqlain Raza Shah Bukhari</b><br>December 2026 · Source: World Bank Open Data (CC BY 4.0)</div></div>')
    source = "Source: World Bank Open Data (CC BY 4.0)" + ("" if section in ("Trade", "Health", "Digital and energy access") else ", money in current US$")
    return (f'<div class="p"><header><small>{esc(section)}</small><h1>{esc(headline)}</h1></header>' + ('<div class="sim">SIMULATED DATA</div>' if sim else "")
            + f"<main>{main}</main><aside>{side}</aside><footer><span>{source}</span><span>{i} / {len(pages)}</span></footer></div>")


def chrome(*args):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={d}", *args], check=True, capture_output=True)


OUT.mkdir(parents=True, exist_ok=True)
divs = [render(i, p) for i, p in enumerate(pages, 1)]
head = f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>'
tmp = Path(tempfile.mkdtemp())
for i, d in enumerate(divs, 1):
    (tmp / "p.html").write_text(head + d)
    chrome("--window-size=1600,900", "--hide-scrollbars", f"--screenshot={(OUT / f'page-{i:02d}.png').resolve()}", (tmp / "p.html").as_uri())
(tmp / "all.html").write_text(head + "".join(divs))
chrome("--no-pdf-header-footer", f"--print-to-pdf={(OUT / 'World_Economy_Report.pdf').resolve()}", (tmp / "all.html").as_uri())
print(len(pages), "pages")
