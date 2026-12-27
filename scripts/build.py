#!/usr/bin/env python3
"""How many jobs stand vacant in European countries, by quarter, from Eurostat's job vacancy statistics
(table jvs_q_r21).

python3 scripts/build.py            fetch, save in archive/, build data/
python3 scripts/build.py --offline  rebuild from archive/
Then python3 scripts/guard.py ... (see .github/workflows/update.yml) compares with the published version.
Python standard library only.
"""
import csv, datetime, gzip, io, sys, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
API = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/jvs_q_r21/"
# all sectors except farming (B-T), firms of every size, not adjusted for season: vacancies as % of all jobs, filled or not; number of vacancies
q = lambda kind, name: (f"Q.B-T.TOTAL.NSA.{kind}.?format=TSV", f"jvs_q_r21-{name}.tsv.gz", "freq,nace_r2_1,sizeclas,s_adj,indic_em,geo", f"Q,B-T,TOTAL,NSA,{kind}")
TABLES = {"vacancy_rate": q("JVR", "rate"), "vacancies": q("JOBVAC", "number")}
# Eurostat code: (our code, name)
GEO = {"EU27_2020": ("EU27", "European Union"), "EA21": ("EA21", "Euro area"), "AT": ("AT", "Austria"), "BE": ("BE", "Belgium"), "BG": ("BG", "Bulgaria"), "CH": ("CH", "Switzerland"), "CY": ("CY", "Cyprus"), "CZ": ("CZ", "Czechia"), "DE": ("DE", "Germany"), "DK": ("DK", "Denmark"), "EE": ("EE", "Estonia"), "EL": ("GR", "Greece"),
       "ES": ("ES", "Spain"), "FI": ("FI", "Finland"), "FR": ("FR", "France"), "HR": ("HR", "Croatia"), "HU": ("HU", "Hungary"), "IE": ("IE", "Ireland"), "IS": ("IS", "Iceland"), "IT": ("IT", "Italy"), "LT": ("LT", "Lithuania"), "LU": ("LU", "Luxembourg"), "LV": ("LV", "Latvia"), "MK": ("MK", "North Macedonia"), "MT": ("MT", "Malta"), "NL": ("NL", "Netherlands"), "NO": ("NO", "Norway"), "PL": ("PL", "Poland"),
       "PT": ("PT", "Portugal"), "RO": ("RO", "Romania"), "SE": ("SE", "Sweden"), "SI": ("SI", "Slovenia"), "SK": ("SK", "Slovakia"), "TR": ("TR", "Turkey")}
LEFT_OUT = {"EA20"}   # older make-up of the euro area
live = "--offline" not in sys.argv; V = {}
for t, (path, raw, head, fixed) in TABLES.items():
    f = ROOT / "archive" / raw
    if live:
        for i in range(5):
            try: b = urllib.request.urlopen(urllib.request.Request(API + path, headers={"User-Agent": "DataHub (+https://datahub.io)"}), timeout=180).read(); break
            except OSError:
                if i == 4: raise
                time.sleep(15 * (i + 1))
        b = gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b; assert b.startswith(head.encode()) and b.count(b"\n") > 20, ("not the table", t, b[:200]); f.write_bytes(gzip.compress(b, 9, mtime=0)); time.sleep(2)
    r = csv.reader(io.TextIOWrapper(gzip.open(f), "utf-8"), delimiter="\t"); h = next(r); assert h[0] == head + "\\TIME_PERIOD", h[0]
    for line in r:
        key, geo = line[0].rsplit(",", 1); assert key == fixed and (t, geo) not in V, line[0]; V[t, geo] = {}
        for p, v in zip(h[1:], line[1:]):
            v = v.split()
            if v and v[0] != ":":
                V[t, geo][p.strip()] = float(v[0])
got = {g for t, g in V if t == "vacancy_rate" and V[t, g]}; assert got == set(GEO) | LEFT_OUT, ("countries changed", got ^ (set(GEO) | LEFT_OUT))
num = lambda x: int(x[:4]) * 4 + int(x[-1]) - 1; rows = []
day = lambda x: f"{x[:4]}-{3 * int(x[-1]) - 2:02d}-01"
for g, (code, name) in sorted(GEO.items(), key=lambda t: (t[1][0] not in ("EU27", "EA21"), t[1][1])):
    s, n = V["vacancy_rate", g], V.get(("vacancies", g), {}); k = sorted(s)
    assert all(0 <= v < 12 for v in s.values()) and all(v == int(v) and 0 <= v < 2e7 for v in n.values()), ("not plausible", g)
    if live:
        age = (datetime.date.today() - datetime.date.fromisoformat(day(k[-1]))).days; assert age <= (330 if code in ("EU27", "EA21") else 400 if code in ("DE", "FR", "IT", "ES", "PL", "NL") else 9999), ("source has stopped", g, k[-1])
        if age > 600: print("warning: no new figures for", name, "since", k[-1])
    for i, x in enumerate(k):
        last = k[i - 3:i + 1] if i > 2 and num(x) - num(k[i - 3]) == 3 else []
        rows.append({"quarter": day(x), "country_code": code, "country": name, "vacancy_rate": f"{s[x]:.1f}", "vacancy_rate_4_quarter_average": f"{sum(s[y] for y in last) / 4:.2f}" if last else "", "vacancies": int(n[x]) if x in n else ""})
with open(ROOT / "data" / "quarterly.csv", "w", newline="") as h: w = csv.DictWriter(h, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
print(len(rows), "rows,", len(GEO), "areas, to", max(x["quarter"] for x in rows))
