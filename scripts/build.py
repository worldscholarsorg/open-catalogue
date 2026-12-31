#!/usr/bin/env python3
"""Build the World Scholars open catalogue from the journals' public OAI-PMH feed.

Standard library only. Usage:  python scripts/build.py [--records saved.xml]
Writes data/ (CSV, JSON, BibTeX) and docs/articles.json (used by the search page).
"""
import argparse, csv, json, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FEED = "https://www.worldscholars.org/index/oai"
SITE = "https://www.worldscholars.org"
AGENT = "WorldScholarsCatalogue/1.0 (mailto:info@worldscholars.org)"
OAI = "{http://www.openarchives.org/OAI/2.0/}"
DC = "{http://purl.org/dc/elements/1.1/}"
JOURNALS = json.loads((ROOT / "data" / "journals.json").read_text(encoding="utf-8"))
CODES = {j["code"] for j in JOURNALS}


def get(url, tries=4):
    for n in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            if n == tries - 1:
                raise
            print("retry", n + 1, type(e).__name__, file=sys.stderr)
            time.sleep(5 * (n + 1))


def harvest():
    query = {"verb": "ListRecords", "metadataPrefix": "oai_dc"}
    while query:
        tree = ET.fromstring(get(FEED + "?" + urllib.parse.urlencode(query)))
        error = tree.find(OAI + "error")
        if error is not None:
            raise SystemExit(f"Feed error: {error.get('code')} {error.text}")
        yield from tree.iter(OAI + "record")
        token = tree.find(f".//{OAI}resumptionToken")
        text = (token.text or "").strip() if token is not None else ""
        query = {"verb": "ListRecords", "resumptionToken": text} if text else None
        time.sleep(1)


def registered_dois():
    """DOIs that Crossref has on record. A DOI that is not registered is left out."""
    url = "https://api.crossref.org/prefixes/10.11634/works?rows=1000&select=DOI"
    return {i["DOI"].lower() for i in json.loads(get(url))["message"]["items"]}


def clean(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s or "")).strip()


def parse(rec, dois):
    head = rec.find(OAI + "header")
    if head.get("status") == "deleted":
        return None
    sets = [e.text.split(":")[0] for e in head.findall(OAI + "setSpec")]
    code = next((s for s in sets if s in CODES), None)
    number = head.findtext(OAI + "identifier").rsplit("/", 1)[-1]
    if not code or not number.isdigit():
        return None
    vals = lambda n: [clean(e.text) for e in rec.iter(DC + n) if clean(e.text)]
    title = next(iter(vals("title")), "")
    if not title:
        return None
    src = next((s for s in vals("source") if "Vol." in s), "")
    m = re.search(r"Vol\.\s*(\S+)(?:\s+No\.\s*([^(;]+?))?\s*\((\d{4})\)(?:;\s*(.+))?$", src)
    vol, no, year, pages = m.groups() if m else (None, None, None, None)
    if not year:
        year = (next(iter(vals("date")), "") or "")[:4]
    doi = next((i for i in vals("identifier") if i.startswith("10.")), "")
    # A few articles have a custom address, so the last part of the link is kept as it is.
    page = next((i.rsplit("/", 1)[-1] for i in vals("identifier") if "/article/view/" in i), number)
    fulltext = next((r.rsplit("/", 1)[-1] for r in vals("relation") if f"/article/view/{page}/" in r), "")
    base = f"{SITE}/{code}/article"
    return {
        "id": int(number), "journal": code.upper(), "title": title, "authors": vals("creator"),
        "year": int(year) if year.isdigit() else None, "volume": vol or "", "issue": (no or "").strip(),
        "pages": (pages or "").strip(), "url": f"{base}/view/{page}",
        "fulltext": f"{base}/view/{page}/{fulltext}" if fulltext else "",
        "doi": doi if doi.lower() in dois else "",
        "language": next(iter(vals("language")), "en"),
    }


def bib(a, name):
    esc = lambda s: re.sub(r"([&%$#_])", r"\\\1", s)
    first = re.sub(r"[^A-Za-z]", "", (a["authors"] or ["anon"])[0].split(",")[0]) or "anon"
    f = [("author", " and ".join(map(esc, a["authors"]))), ("title", "{" + esc(a["title"]) + "}"), ("journal", esc(name)),
         ("year", a["year"]), ("volume", a["volume"]), ("number", a["issue"]),
         ("pages", re.sub(r"\s*[-–]\s*", "--", a["pages"])), ("doi", a["doi"]), ("url", a["url"])]
    body = ",\n".join(f"  {k} = {{{v}}}" for k, v in f if v)
    return f"@article{{{first}{a['year'] or ''}_{a['id']},\n{body}\n}}\n"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--records", help="read a saved OAI-PMH response instead of the live feed")
    p.add_argument("--dois", help="read registered DOIs from a text file, one per line")
    p.add_argument("--minimum", type=int, default=450)
    a = p.parse_args()
    dois = set(Path(a.dois).read_text().lower().split()) if a.dois else registered_dois()
    source = ET.parse(a.records).getroot().iter(OAI + "record") if a.records else harvest()
    rows = {r["id"]: r for r in (parse(x, dois) for x in source) if r}
    out = sorted(rows.values(), key=lambda r: (r["journal"], -(r["year"] or 0), -r["id"]))

    # Never replace a good catalogue with a broken harvest.
    old = ROOT / "data" / "articles.json"
    before = len(json.loads(old.read_text(encoding="utf-8"))) if old.exists() else 0
    if len(out) < max(a.minimum, int(before * 0.95)):
        raise SystemExit(f"Only {len(out)} records (before: {before}). Catalogue not changed.")

    dump = lambda path, obj, **k: path.write_text(json.dumps(obj, ensure_ascii=False, **k) + "\n", encoding="utf-8")
    dump(old, out, indent=1)
    dump(ROOT / "docs" / "articles.json", [[r["journal"], r["title"], "; ".join(r["authors"]), r["year"], r["volume"],
         r["issue"], r["pages"], r["url"].rsplit("/", 1)[-1], r["doi"]] for r in out], separators=(",", ":"))
    with open(ROOT / "data" / "articles.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        for r in out:
            w.writerow({**r, "authors": "; ".join(r["authors"])})
    (ROOT / "data" / "bibtex").mkdir(exist_ok=True)
    for j in JOURNALS:
        items = [r for r in out if r["journal"] == j["code"].upper()]
        (ROOT / "data" / "bibtex" / f"{j['code']}.bib").write_text("\n".join(bib(r, j["title"]) for r in items), encoding="utf-8")
        print(j["code"].upper(), len(items), "articles,", sum(bool(r["doi"]) for r in items), "registered DOIs")
    print("Total", len(out))


if __name__ == "__main__":
    main()
