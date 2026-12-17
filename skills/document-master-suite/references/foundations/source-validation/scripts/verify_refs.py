#!/usr/bin/env python3
"""Verify references against Crossref (existence, metadata) and OpenAlex (retraction status).

Usage:
  python3 verify_refs.py refs.bib            # BibTeX file
  python3 verify_refs.py dois.txt            # one DOI per line
  python3 verify_refs.py refs.bib --mailto you@example.org --json report.json

For each entry with a DOI: the DOI must resolve in Crossref, and title / first-author surname / year
must match the entry. For entries without a DOI: prints the best Crossref match as a CANDIDATE that a
human must confirm. Exits 1 if any entry is NOT_FOUND, MISMATCH, RETRACTED, or ERROR.

Stdlib only. Journal quartile is not checked here (no open API): check SJR/Scopus manually.
"""
import argparse
import difflib
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

CROSSREF = "https://api.crossref.org/works"
OPENALEX = "https://api.openalex.org/works"
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"<>{}]+", re.I)


def http_json(url, mailto=None):
    ua = "verify-refs/1.0" + (f" (mailto:{mailto})" if mailto else "")
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code in (429, 500, 502, 503) and attempt < 2:
                time.sleep(2 ** attempt)
                continue
            raise
        except urllib.error.URLError:
            if attempt < 2:
                time.sleep(2 ** attempt)
                continue
            raise


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()
    s = re.sub(r"\\[a-zA-Z]+|[{}$\\]", "", s)          # strip LaTeX markup
    return re.sub(r"[^a-z0-9 ]+", " ", s.lower()).split()


def similarity(a, b):
    return difflib.SequenceMatcher(None, " ".join(norm(a)), " ".join(norm(b))).ratio()


def parse_bib(text):
    entries = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        if m.group(1).lower() in ("comment", "string", "preamble"):
            continue
        # Walk braces to find the end of this entry.
        depth, i = 1, m.end()
        while i < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        body = text[m.end():i - 1]
        fields = {}
        for f in re.finditer(r"(\w+)\s*=\s*", body):
            j, val = f.end(), ""
            if j < len(body) and body[j] in "{\"":
                close, d, k = ("}" if body[j] == "{" else "\""), 1, j + 1
                while k < len(body) and d:
                    if body[j] == "{":
                        d += {"{": 1, "}": -1}.get(body[k], 0)
                    elif body[k] == "\"":
                        d = 0
                    k += 1
                val = body[j + 1:k - 1]
            else:
                val = re.match(r"[^,\n]*", body[j:]).group(0)
            fields.setdefault(f.group(1).lower(), " ".join(val.split()))
        entries.append({"key": m.group(2), **fields})
    return entries


def parse_input(path):
    text = open(path, encoding="utf-8").read()
    if "@" in text and re.search(r"@\w+\s*\{", text):
        return parse_bib(text)
    return [{"key": d, "doi": d} for d in DOI_RE.findall(text)]


def first_surname(author_field):
    first = (author_field or "").split(" and ")[0].strip()
    if "," in first:
        return norm(first.split(",")[0])
    parts = first.split()
    return norm(parts[-1]) if parts else []


def crossref_year(msg):
    for k in ("published-print", "published-online", "issued", "created"):
        parts = (msg.get(k) or {}).get("date-parts") or [[None]]
        if parts[0] and parts[0][0]:
            return str(parts[0][0])
    return None


def check(entry, mailto):
    doi = (entry.get("doi") or "").strip()
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi, flags=re.I)
    result = {"key": entry["key"], "doi": doi, "status": "OK", "notes": []}

    if not doi:
        q = " ".join(filter(None, [entry.get("title"), entry.get("author", "").split(" and ")[0], entry.get("year")]))
        if not q:
            result.update(status="ERROR", notes=["no DOI and no title"])
            return result
        data = http_json(f"{CROSSREF}?rows=1&query.bibliographic={urllib.parse.quote(q)}", mailto)
        items = (data or {}).get("message", {}).get("items", [])
        if not items:
            result.update(status="NOT_FOUND", notes=["no Crossref match; verify manually"])
            return result
        best = items[0]
        sim = similarity(entry.get("title", ""), (best.get("title") or [""])[0])
        result.update(status="CANDIDATE", doi=best.get("DOI", ""), notes=[
            f"no DOI in entry; best Crossref match (title similarity {sim:.2f}), confirm manually:",
            f"'{(best.get('title') or [''])[0]}', {(best.get('container-title') or ['?'])[0]}, "
            f"{crossref_year(best)}, type={best.get('type')}, publisher={best.get('publisher')}",
            "the same work can have several DOIs (preprint, proceedings, repository copy); cite the version of record"])
        return result

    data = http_json(f"{CROSSREF}/{urllib.parse.quote(doi)}", mailto)
    if not data:
        result.update(status="NOT_FOUND", notes=["DOI does not resolve in Crossref (check for typos or a non-Crossref DOI, e.g. DataCite)"])
        return result
    msg = data["message"]
    cr_title = (msg.get("title") or [""])[0]
    cr_year = crossref_year(msg)
    cr_surname = norm((msg.get("author") or [{}])[0].get("family", ""))
    result["crossref"] = {"title": cr_title, "year": cr_year,
                          "container": (msg.get("container-title") or [""])[0], "type": msg.get("type")}

    if entry.get("title") and similarity(entry["title"], cr_title) < 0.85:
        result["notes"].append(f"title differs: Crossref has '{cr_title}'")
    if entry.get("year") and cr_year and entry["year"][:4] != cr_year:
        result["notes"].append(f"year {entry['year']} vs Crossref {cr_year}")
    if entry.get("author") and cr_surname and first_surname(entry["author"]) != cr_surname:
        result["notes"].append(f"first author differs: Crossref has '{' '.join(cr_surname)}'")
    if result["notes"]:
        result["status"] = "MISMATCH"

    for upd in msg.get("updated-by", []) or []:
        if "retract" in (upd.get("type") or "").lower():
            result["status"] = "RETRACTED"
            result["notes"].append(f"Crossref: retraction notice {upd.get('DOI', '')}")

    oa = http_json(f"{OPENALEX}/{urllib.parse.quote('https://doi.org/' + doi, safe='')}"
                   + (f"?mailto={urllib.parse.quote(mailto)}" if mailto else ""), mailto)
    if oa and oa.get("is_retracted"):
        result["status"] = "RETRACTED"
        result["notes"].append("OpenAlex: is_retracted = true")
    if oa:
        src = ((oa.get("primary_location") or {}).get("source") or {})
        result["venue"] = {"name": src.get("display_name"), "issn_l": src.get("issn_l"),
                           "cited_by_count": oa.get("cited_by_count")}
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", help=".bib file or text file containing DOIs")
    ap.add_argument("--mailto", help="contact email for the Crossref/OpenAlex polite pool (optional)")
    ap.add_argument("--json", help="write full results to this JSON file")
    args = ap.parse_args()

    entries = parse_input(args.path)
    if not entries:
        print("No entries or DOIs found.")
        return 1
    results = []
    for e in entries:
        try:
            r = check(e, args.mailto)
        except Exception as exc:  # network or parse failure: report, don't hide
            r = {"key": e["key"], "doi": e.get("doi", ""), "status": "ERROR", "notes": [str(exc)]}
        results.append(r)
        venue = (r.get("venue") or {}).get("name") or (r.get("crossref") or {}).get("container") or ""
        print(f"{r['status']:<10} {r['key'][:28]:<28} {r['doi'][:40]:<40} {venue[:40]}")
        for n in r["notes"]:
            print(f"{'':<10} - {n}")
        time.sleep(0.2)

    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
    bad = [r for r in results if r["status"] in ("NOT_FOUND", "MISMATCH", "RETRACTED", "ERROR")]
    cand = [r for r in results if r["status"] == "CANDIDATE"]
    print(f"\n{len(results)} checked: {len(results) - len(bad) - len(cand)} OK, {len(cand)} need manual confirmation, {len(bad)} problems.")
    print("Quartile/indexing is not checked by this script: verify on SJR (scimagojr.com) or Scopus.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
