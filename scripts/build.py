"""Build data/ from archive/: Australia's population by state and sex.
    python3 scripts/build.py        (standard library only)
"""
import csv, pathlib, re, zipfile
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
STATES = [("New South Wales", "NSW", "1"), ("Victoria", "VIC", "2"), ("Queensland", "QLD", "3"), ("South Australia", "SA", "4"),
          ("Western Australia", "WA", "5"), ("Tasmania", "TAS", "6"), ("Northern Territory", "NT", "7"),
          ("Australian Capital Territory", "ACT", "8"), ("Australia", "AUS", "AUS")]
CODE = {c: s for _, s, c in STATES}
BOOK = {"NSW": "NSW", "Vic.": "VIC", "Qld": "QLD", "SA": "SA", "WA": "WA", "Tas.": "TAS", "NT": "NT", "ACT": "ACT", "Australia": "AUS"}
START = {"NSW": 1788, "VIC": 1851, "QLD": 1859, "SA": 1836, "WA": 1829, "TAS": 1803, "NT": 1911, "ACT": 1911, "AUS": 1788}
SEX = {"1": "Male", "2": "Female", "3": "Persons"}
LIVE_FROM = 1981  # the quarterly estimates have every 31 December from 1981


def stop(msg):
    raise SystemExit("build: " + msg)


def sheet(name, part, first, last):
    """Rows 5 (years) and first..last of a worksheet as {label cells: {year: value}}, plus all its text."""
    z = zipfile.ZipFile(ROOT / "archive" / name)
    strings = ["".join(t.text or "" for t in s.iter(NS + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    grid = {}
    for c in ET.fromstring(z.read(f"xl/worksheets/{part}")).iter(NS + "c"):
        v = c.find(NS + "v")
        if v is not None:
            col, row = re.match(r"([A-Z]+)(\d+)", c.get("r")).groups()
            grid[int(row), col] = strings[int(v.text)] if c.get("t") == "s" else v.text
    years = {col: int(v) for (row, col), v in grid.items() if row == 5 and re.fullmatch(r"\d{4}", v)}
    labels = [col for (row, col) in grid if row == 5 and col not in years]
    out = {}
    for row in range(first, last + 1):
        key = tuple(re.sub(r"\(\w\)", "", grid[row, col]).strip() for col in sorted(labels))
        if key in out:
            stop(f"{name}: {key} is there twice")
        out[key] = {y: int(grid[row, col]) for col, y in years.items() if (row, col) in grid}
    return out, " ".join(v for (row, _), v in grid.items() if row < 5 or row > last)


# 1. Historical Population, Table 1: 31 December, 1788 to 2020
table, text = sheet("HPDC1.xlsx", "sheet2.xml", 6, 32)
if "31 December, 1788 onwards" not in text or "from 1961 onwards" not in text or "Since 1971, the estimated resident population" not in text:
    stop("HPDC1.xlsx: the title or footnotes aren't the ones expected")
hist = {(y, BOOK[s], "Persons" if x == "Person" else x): v for (x, s), d in table.items() for y, v in d.items()}
for s, first in START.items():
    want = list(range(first, 2021))
    if [y for y in range(1788, 2021) if (y, s, "Persons") in hist] != want:
        stop(f"HPDC1.xlsx: years are missing for {s}")
    if [y for y in range(1788, 2021) if (y, s, "Male") in hist] != [y for y in want if y >= 1796]:
        stop(f"HPDC1.xlsx: years are missing for men in {s}")

# 2. Quarterly estimates
def api(name, dims):
    rows = list(csv.DictReader(open(ROOT / "archive" / name)))
    out = {}
    for r in rows:
        key = tuple(r[d] for d in dims)
        if key in out:
            stop(f"{name}: {key} is there twice")
        if r["OBS_VALUE"]:
            out[key] = float(r["OBS_VALUE"]) * 10 ** int(r.get("UNIT_MULT") or 0)
    return out


erp = {(q, CODE[g], SEX[x]): round(v) for (x, g, q), v in api("erp_q.csv", ["SEX", "REGION", "TIME_PERIOD"]).items()}
comp = {(q, CODE[g], m): v for (m, g, q), v in api("erp_comp_q.csv", ["MEASURE", "REGION", "TIME_PERIOD"]).items()}
quarters = sorted({k[0] for k in erp})
want = [f"{y}-Q{q}" for y in range(1981, int(quarters[-1][:4]) + 1) for q in (1, 2, 3, 4)]
want = [q for q in want if "1981-Q3" <= q <= quarters[-1]]
if quarters != want or len(erp) != len(want) * 27:
    stop("ERP_Q: quarters, states or sexes are missing")
if quarters[-1] < "2026-Q2":
    stop("ERP_Q: the series has got shorter")

# 3. One row per year, state and sex. The quarterly estimates win from 1981, as the ABS revises them.
pop, last = {}, max(int(q[:4]) for q in quarters if q.endswith("Q4"))
for (y, s, x), v in hist.items():
    if y < LIVE_FROM:
        pop[y, s, x] = v
    elif abs(erp[f"{y}-Q4", s, x] / v - 1) > 0.03:
        stop(f"the two ABS tables disagree by more than 3%: {y} {s} {x}")
for y in range(LIVE_FROM, last + 1):
    for _, s, _ in STATES:
        for x in SEX.values():
            pop[y, s, x] = erp[f"{y}-Q4", s, x]
for (y, s, x), v in pop.items():
    if v <= 0:
        stop(f"{y} {s} {x}: {v}")
    if x == "Persons" and (y, s, "Male") in pop and pop[y, s, "Male"] + pop[y, s, "Female"] != v:
        stop(f"{y} {s}: men and women don't add up to the total")
    if x == "Persons" and s == "AUS":
        gap = v - sum(pop.get((y, c, x), 0) for _, c, _ in STATES[:-1])
        if (y < 1993 and gap) or not 0 <= gap <= 10000:  # from 1993 the total also has the small Other Territories
            stop(f"{y}: the states don't add up to Australia: {gap}")

(ROOT / "data").mkdir(exist_ok=True)


def write(name, head, rows):
    with open(ROOT / "data" / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)
    print(name, len(rows), "rows")


counted = lambda y: "included" if y >= 1961 else "left out"
method = lambda y: "residents" if y >= 1971 else "people present"
write("population-by-state.csv", ["year", "state", "state_code", "sex", "population", "aboriginal_and_torres_strait_islander_people", "method", "source"],
      [[y, n, s, x, pop[y, s, x], counted(y), method(y), "Quarterly estimates" if y >= LIVE_FROM else "Historical Population"]
       for y in range(1788, last + 1) for n, s, _ in STATES for x in ("Persons", "Male", "Female") if (y, s, x) in pop])

# 4. Smith's minimum estimates of the Aboriginal and Torres Strait Islander population
smith, text = sheet("HPDC10.xlsx", "sheet2.xml", 6, 14)
if "Minimum estimates of the Aboriginal and Torres Strait Islander population" not in text or "Smith, L.R. 1980" not in text:
    stop("HPDC10.xlsx: Table 1 isn't the one expected")
smith = {(y, BOOK[s]): v for (s,), d in smith.items() for y, v in d.items()}
years = sorted({y for y, _ in smith})
if years[0] != 1788 or years[-1] != 1971 or len(years) != 14:
    stop(f"HPDC10.xlsx: years have changed: {years}")
off = {y: smith[y, "AUS"] - sum(smith.get((y, s), 0) for _, s, _ in STATES[:-1]) for y in years}
if any(off.values()):
    print("minimum estimates: published total less the sum of the states:", {y: v for y, v in off.items() if v})
write("aboriginal-and-torres-strait-islander-minimum-estimates.csv", ["year", "state", "state_code", "minimum_population"],
      [[y, n, s, smith[y, s]] for y in years for n, s, _ in STATES if (y, s) in smith])

# 5. Australia, one row a year
rows = []
for y in range(1788, last + 1):
    p, before = pop.get((y, "AUS", "Persons")), pop.get((y - 1, "AUS", "Persons"))
    rows.append([y, p, pop.get((y, "AUS", "Male")), pop.get((y, "AUS", "Female")), p - before if p and before else None,
                 counted(y), smith.get((y, "AUS"))])
write("australia-by-year.csv", ["year", "population", "male", "female", "change_in_year", "aboriginal_and_torres_strait_islander_people",
                                "aboriginal_and_torres_strait_islander_minimum_estimate"], rows)

# 6. Quarterly population, births, deaths and migration
END = {"1": "03-31", "2": "06-30", "3": "09-30", "4": "12-31"}
rows = []
for q in quarters:
    for n, s, _ in STATES:
        if abs(comp[q, s, "10"] - erp[q, s, "Persons"]) > 51:
            stop(f"ERP_COMP_Q and ERP_Q disagree: {q} {s}")
        parts = [round(comp[q, s, m]) for m in ("1", "2", "3", "9")]
        if abs(parts[0] - parts[1] - parts[2]) > 151:
            stop(f"births less deaths isn't natural increase: {q} {s}")
        rows.append([f"{q[:4]}-{END[q[-1]]}", n, s, erp[q, s, "Persons"], *parts, "" if s == "AUS" else round(comp[q, s, "6"])])
write("quarterly-change.csv", ["quarter_end", "state", "state_code", "population", "births", "deaths", "natural_increase",
                               "net_overseas_migration", "net_interstate_migration"], rows)
print("to 31 December", last, "and", quarters[-1])
