"""Machine verification of paperA.bib against source records (arXiv API, Crossref, OpenAlex).

Usage: python3 -I verify_bib.py <paperA.bib> <cited_keys.txt> <out.tsv> <raw_dir>
Generic User-Agent, no e-mail address in any request. OpenAlex key read from ~/.config/openalex/key, never printed.
Verdicts: OK / EXPLAINED (a known, documented difference; see the note) / CHECK (differs, read by hand) / NO_RECORD.
"""
import difflib, json, re, sys, time, unicodedata, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0 (generic research client)"}
NS = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
# Entries with no machine-readable record of the cited version, or a difference already documented in the
# bib comment; each reason was checked by hand on 2026-11-27 (README of the package).
EXPLAINED = {
    "chao2017thirty": "DOI 10.2436/20.8080.02.49 is not in Crossref (404); doi.org resolves (302) to the publisher PDF idescat.cat/sort/sort411/41.1.1.chao-colwell.pdf; bib comment records the hand-built entry",
    "singhal2024long": "version of record = COLM 2024 on OpenReview (bib url); OpenReview API answers automated reads with a 403 challenge; title matches the arXiv/OpenAlex record (2023 preprint year)",
    "li2025llavaonevision": "version of record = TMLR 2025 on OpenReview (bib url); OpenReview API answers with a 403 challenge; title matches arXiv 2408.03326 (2024 preprint year)",
    "karlin1968total": "book, no DOI; OpenAlex holds two 1970-71 reviews that name 'Total Positivity, Vol. I (Stanford University Press ... 1968)'",
    "nguyen2026vsps": "FAIR 2026 conference paper (IEEE); no DOI in the bib and no Crossref or OpenAlex record found; to be re-checked at submission",
    "anonymous2026erasure": "OpenReview submission under review; forum page and PDF read; OpenReview API answers with a 403 challenge; arXiv title searches 0 entries",
    "napoles2011evaluating": "ACL Anthology W11-1611; OpenAlex record without a publication year",
}


def get(url, raw, name, tries=3):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                data = r.read()
            (raw / name).write_bytes(data)
            return data
        except Exception as e:  # network errors are recorded, not hidden
            err = e
            time.sleep(5 * (k + 1))
    (raw / (name + ".error")).write_text(repr(err))
    return None


def norm(s):
    s = unicodedata.normalize("NFKD", re.sub(r"\\[a-zA-Z]+|[{}$\\]", "", s or ""))
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def sim(a, b):
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()


def parse_bib(text):
    out = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,(.*?)\n\}", text, re.S):
        typ, key, body = m.groups()
        f = {}
        for fm in re.finditer(r"(\w+)\s*=\s*(\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}|\d+)", body):
            f[fm.group(1).lower()] = fm.group(2).strip("{}").strip()
        out.append((typ.lower(), key, f))
    return out


def arxiv_id(f):
    for v in (f.get("eprint", ""), f.get("doi", ""), f.get("howpublished", ""), f.get("url", "")):
        m = re.search(r"(\d{4}\.\d{4,5})(v\d+)?", v)
        if m and ("arxiv" in v.lower() or v == f.get("eprint")):
            return m.group(1)
    return None


def main(bib, keys_file, out_tsv, raw):
    raw = Path(raw); raw.mkdir(parents=True, exist_ok=True)
    entries = parse_bib(Path(bib).read_text(encoding="utf8"))
    cited = set(Path(keys_file).read_text().strip().split(","))
    oa_key = (Path.home() / ".config/openalex/key").read_text().strip()
    ax = {k: arxiv_id(f) for _, k, f in entries}
    ids = sorted({v for v in ax.values() if v})
    arx = {}
    for i in range(0, len(ids), 40):
        data = get("https://export.arxiv.org/api/query?max_results=100&id_list=" + ",".join(ids[i:i + 40]), raw, f"arxiv_{i}.xml")
        time.sleep(3)
        for e in ET.fromstring(data).findall("a:entry", NS) if data else []:
            aid = re.search(r"abs/(\d{4}\.\d{4,5})(v\d+)", e.find("a:id", NS).text)
            arx[aid.group(1)] = {"title": e.find("a:title", NS).text, "version": aid.group(2),
                                 "published": e.find("a:published", NS).text[:10], "updated": e.find("a:updated", NS).text[:10],
                                 "journal_ref": getattr(e.find("x:journal_ref", NS), "text", ""), "doi": getattr(e.find("x:doi", NS), "text", "")}
    rows = []
    for typ, key, f in entries:
        title, year = f.get("title", ""), f.get("year", "")
        venue = f.get("journal") or f.get("booktitle") or f.get("howpublished") or f.get("publisher", "")
        doi = f.get("doi", "")
        src, s_title, s_year, s_venue, pub = "", "", "", "", ""
        if doi and not doi.lower().startswith("10.48550"):
            data = get("https://api.crossref.org/works/" + urllib.parse.quote(doi), raw, f"crossref_{key}.json")
            time.sleep(1)
            if data:
                msg = json.loads(data)["message"]
                src = "Crossref " + doi
                s_title = ": ".join(x for x in ((msg.get("title") or [""])[0], (msg.get("subtitle") or [""])[0]) if x)
                yrs = {str(msg[k]["date-parts"][0][0]) for k in ("published-print", "published-online", "issued", "published") if k in msg and msg[k].get("date-parts", [[None]])[0][0]}
                s_year = "/".join(sorted(yrs))
                s_venue = " / ".join(msg.get("container-title") or []) or msg.get("publisher", "")
        elif "aclanthology.org" in f.get("url", ""):
            data = get(f["url"].rstrip("/") + "/", raw, f"acl_{key}.html")
            if data:
                h = data.decode("utf8", "replace")
                meta = lambda n: (re.search(rf'content="([^"]*)" name={n}>', h) or [None, ""])[1]
                src = "ACL Anthology " + f["url"].rstrip("/").rsplit("/", 1)[-1]
                s_title, s_year = meta("citation_title"), meta("citation_publication_date")[:4]
                s_venue = meta("citation_conference_title") or meta("citation_journal_title")
        elif ax[key] and ax[key] in arx:
            a = arx[ax[key]]
            src = f"arXiv {ax[key]}{a['version']}"
            s_title, s_year, s_venue = a["title"], a["published"][:4], "arXiv"
            pub = "; ".join(x for x in (a["journal_ref"] and "journal_ref: " + a["journal_ref"], a["doi"] and "doi: " + a["doi"]) if x)
        else:
            q = urllib.parse.quote(norm(title)[:200])
            data = get(f"https://api.openalex.org/works?search={q}&per-page=3&api_key={oa_key}", raw, f"openalex_{key}.json")
            if data:
                res = json.loads(data).get("results", [])
                best = max(res, key=lambda r: sim(r.get("title") or "", title), default=None)
                if best and sim(best.get("title") or "", title) >= 0.9:
                    src = "OpenAlex " + best["id"].rsplit("/", 1)[-1]
                    s_title, s_year = best.get("title") or "", str(best.get("publication_year") or "")
                    s_venue = ((best.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
        # preprint: look for a published version by title on OpenAlex
        is_preprint = (not doi or doi.lower().startswith("10.48550")) and ax[key] is not None
        if is_preprint:
            q = urllib.parse.quote(norm(title)[:200])
            data = get(f"https://api.openalex.org/works?search={q}&per-page=5&api_key={oa_key}", raw, f"openalex_pub_{key}.json")
            if data:
                for r in json.loads(data).get("results", []):
                    srcn = (((r.get("primary_location") or {}).get("source")) or {}).get("display_name") or ""
                    if sim(r.get("title") or "", title) >= 0.9 and r.get("doi") and "arxiv" not in (r.get("doi") or "").lower() and "arxiv" not in srcn.lower():
                        pub = (pub + "; " if pub else "") + f"OpenAlex: {r['doi']} ({srcn}, {r.get('publication_year')})"
        t_ok = bool(s_title) and sim(title, s_title) >= 0.9
        y_ok = bool(s_year) and year in s_year.split("/")
        venues = [venue, f.get("series", "")]
        v_ok = not s_venue or s_venue == "arXiv" or any(
            v and (sim(v, sv) >= 0.6 or norm(sv) in norm(v) or norm(v) in norm(sv)) for v in venues for sv in s_venue.split(" / "))
        if not src:
            verdict = "NO_RECORD"
        elif t_ok and y_ok and v_ok:
            verdict = "OK"
        elif key in EXPLAINED:
            verdict = "EXPLAINED"
        else:
            verdict = "CHECK"
        note = EXPLAINED.get(key, "")
        if not v_ok:
            note = (note + "; " if note else "") + f"venue differs: bib '{venue}' vs source '{s_venue}'"
        rows.append([key, "yes" if key in cited else "no", typ, src or "-", f"{sim(title, s_title):.2f}" if s_title else "-",
                     year, s_year or "-", venue.replace("\t", " ")[:90], (s_venue or "-")[:90], pub or "-", verdict, note or "-"])
    head = ["key", "cited_in_main_text", "type", "source_record", "title_similarity", "year_bib", "year_source", "venue_bib",
            "venue_source", "published_version_of_preprint", "verdict", "note"]
    with open(out_tsv, "w", encoding="utf8") as fh:
        fh.write("\t".join(head) + "\n")
        for r in rows:
            fh.write("\t".join(str(x).replace("\n", " ") for x in r) + "\n")
    from collections import Counter
    print(Counter(r[10] for r in rows), "entries:", len(rows))


if __name__ == "__main__":
    main(*sys.argv[1:5])
