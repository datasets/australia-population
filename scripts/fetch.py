"""Download the Australian Bureau of Statistics population tables.
    python3 scripts/fetch.py        (standard library only)

Every run: the quarterly estimates by sex (ERP_Q) and the quarterly births, deaths and migration (ERP_COMP_Q).
Only when missing from archive/: two workbooks of Historical Population, 2021, a one-off release that doesn't change.
Writes archive/ and archive/sources.json.
"""
import datetime, hashlib, json, pathlib, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets)"
API = "https://data.api.abs.gov.au/rest/data/ABS,"
BOOK = "https://www.abs.gov.au/statistics/people/population/historical-population/2021/"
PLACES = "AUS+1+2+3+4+5+6+7+8"
LIVE = {"erp_q.csv": f"{API}ERP_Q,1.0.0/1.1+2+3.TOT.{PLACES}.Q",
        "erp_comp_q.csv": f"{API}ERP_COMP_Q,1.0.0/1+2+3+6+9+10.{PLACES}.Q"}
FIXED = {"HPDC1.xlsx": BOOK + "HPDC1.xlsx", "HPDC10.xlsx": BOOK + "HPDC10.xlsx"}


def get(url):
    head = {"User-Agent": UA}
    if url.startswith(API):
        head["Accept"] = "application/vnd.sdmx.data+csv"
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(10 * attempt)


ARCHIVE.mkdir(exist_ok=True)
old = {}
if (ARCHIVE / "sources.json").exists():
    old = {f["name"]: f for f in json.loads((ARCHIVE / "sources.json").read_text())["files"]}
today, log = datetime.date.today().isoformat(), []
bodies = {n: get(u) for n, u in LIVE.items()}
for n, body in bodies.items():
    if not body.startswith(b"DATAFLOW,MEASURE,"):
        raise SystemExit(f"fetch: {n} isn't the table expected: {body[:80]}")
for n, u in FIXED.items():
    bodies[n] = (ARCHIVE / n).read_bytes() if (ARCHIVE / n).exists() else get(u)
    if not bodies[n].startswith(b"PK"):
        raise SystemExit(f"fetch: {n} isn't a workbook")
for n, body in bodies.items():
    sha = hashlib.sha256(body).hexdigest()
    same = old.get(n, {}).get("sha256") == sha
    log.append({"name": n, "url": {**LIVE, **FIXED}[n], "bytes": len(body), "sha256": sha, "retrieved": old[n]["retrieved"] if same else today})
    (ARCHIVE / n).write_bytes(body)
(ARCHIVE / "sources.json").write_text(json.dumps({"checked": today, "userAgent": UA, "files": log}, indent=2) + "\n")
print([(f["name"], f["bytes"], f["retrieved"]) for f in log])
