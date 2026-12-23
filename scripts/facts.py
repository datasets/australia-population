"""Print the figures quoted in README.md and the charts, from data/.
    python3 scripts/facts.py
"""
import csv, pathlib

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
load = lambda n: list(csv.DictReader(open(DATA / n)))
P = {(r["state_code"], int(r["year"]), r["sex"]): int(r["population"]) for r in load("population-by-state.csv")}
Y = load("australia-by-year.csv")
Q = load("quarterly-change.csv")
last = int(Y[-1]["year"])
S = ["NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"]
A = {y: P["AUS", y, "Persons"] for y in range(1788, last + 1)}
print("first and last 31 December:", A[1788], last, A[last])
print("first 31 December at or above, millions:", {m: next(y for y in A if A[y] >= m * 1e6) for m in (1, 5, 10, 20, 25, 26, 27)})
print("Australia", {y: A[y] for y in (1850, 1860)}, round(A[1860] / A[1850], 2), "times; Victoria", {y: P["VIC", y, "Persons"] for y in (1851, 1860)})
order, prev = [], None
for y in A:
    top = tuple(sorted((s for s in S if (s, y, "Persons") in P), key=lambda s: -P[s, y, "Persons"])[:3])
    if top != prev:
        order.append((y, top))
    prev = top
print("three largest, from the year it changes:", order)
print("share of Australia, %:", {s: {y: round(100 * P[s, y, "Persons"] / A[y], 1) for y in (1851, 1860, 1891, 1900, 1950, 2000, last) if (s, y, "Persons") in P} for s in S})
print("Northern Territory", {y: P["NT", y, "Persons"] for y in (1960, 1961)})
print("minimum estimates:", {int(r["year"]): int(r["aboriginal_and_torres_strait_islander_minimum_estimate"]) for r in Y if r["aboriginal_and_torres_strait_islander_minimum_estimate"]})
chg = {y: A[y] - A[y - 1] for y in A if y > 1788}
pct = {y: round(100 * chg[y] / A[y - 1], 2) for y in chg}
print("largest rises:", sorted(chg.items(), key=lambda t: -t[1])[:5])
print("growth %:", {y: pct[y] for y in range(2015, last + 1)}, "; years above 2023 since 1946:", {y: pct[y] for y in pct if y > 1945 and pct[y] >= pct[2023]})
print("years Australia fell:", [y for y in chg if chg[y] < 0], "; states falling since 2005:", [(s, y) for s in S for y in range(2005, last + 1) if P[s, y, "Persons"] < P[s, y - 1, "Persons"]])
W = [y for y in range(1796, last + 1) if P["AUS", y, "Female"] > P["AUS", y, "Male"]]
print("more women than men:", W[0], W[1], W[2], W[3], "to", W[-1], len(W), "years")
r = {y: round(P["AUS", y, "Male"] / P["AUS", y, "Female"], 2) for y in range(1796, last + 1)}
print("most men for each woman:", max(r.items(), key=lambda t: t[1]))
ends = sorted({q["quarter_end"] for q in Q})
D = {(q["quarter_end"], q["state_code"]): q for q in Q}
for s in ["AUS"] + S:
    now, then = int(D[ends[-1], s]["population"]), int(D[ends[-5], s]["population"])
    t = {m: sum(int(D[e, s][m] or 0) for e in ends[-4:]) for m in ("natural_increase", "net_overseas_migration", "net_interstate_migration")}
    print("year to", ends[-1], s, now, now - then, f"{100 * (now / then - 1):.2f}%", t)
for y in range(2005, last + 1):
    t = {m: sum(int(D[f"{y}-{e}", "AUS"][m]) for e in ("03-31", "06-30", "09-30", "12-31")) for m in ("natural_increase", "net_overseas_migration")}
    print(y, chg[y], t, "migration share", round(100 * t["net_overseas_migration"] / sum(t.values())))
