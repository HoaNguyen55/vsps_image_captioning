"""Fix package 2026-11-27_A_p3: bib entry, trace rows, citation-map rows and manifest rows, rebuilt from HEAD copies.

Usage: python3 -I apply_tables.py <base_dir> <out_dir> <record.md>
Manifest rows are keyed to the cell-by-cell record (committable), with its sha256 prefix.
"""
import hashlib, sys
from pathlib import Path

PKG = "manuscript/fix_packages/2026-11-27_A_p3/records/"
BIB = '''
% anonymous2026erasure: submission under review, OpenReview forum 1yC9ZMBWCz (ICLR 2027 Conference Submission 60349; forum dated 19 Sept 2026, modified 13 Nov 2026; licence CC BY 4.0; authors anonymous under double-blind review); fix package 2026-11-27_A_p3
%   entry CONSTRUCTED from the forum page and the PDF title block (the OpenReview API answered HTTP 403 with a challenge on 2026-11-26 UTC, so the site's own BibTeX was not read); version read: revised PDF, sha256 ce6f816257e96dc6; no arXiv copy (arXiv title searches 2026-11-26 UTC: 0 entries). Replace the author field if the work is de-anonymised or published before submission
%   records: manuscript/fix_packages/2026-11-27_A_p3/records/; cited in sec2_related_work.md, sec3_measurement_setup.md and supplement S3, S9
@misc{anonymous2026erasure,
  author = {Anonymous},
  title = {Erasure or Silence? {A} Placebo-Controlled Evaluation of Training-Free Hallucination Mitigation in {Vision-Language} Models},
  year = {2026},
  howpublished = {Submitted to the International Conference on Learning Representations (ICLR 2027), under review},
  url = {https://openreview.net/forum?id=1yC9ZMBWCz}
}
'''
EV = ("OpenReview 1yC9ZMBWCz revised PDF (13 Nov 2026, sha256 ce6f816257e9), read in full text 2026-11-26 UTC: abstract p.1 "
      "('No audited configuration of six published methods beats this frontier; MARINE does, and so does PAI when swept or "
      "scored on more images'); Table 1 p.5 (five knob families; '25 distinct configurations' on LLaVA-1.5 with COCO); "
      "Section 1 p.2 ('fits a placebo frontier as the lower envelope of content-free controls applied to the unedited model'); "
      "Section 6 p.10 ('coverage is matched in aggregate or in coarse strata'); Section 4 p.11 ('Recomputing the frontier "
      "takes a one-off cost of ~22 GPU-hours'); Tables 18 and 20 pp.26-27 (open-vocabulary re-score against 'objects "
      "extracted from the five human COCO captions'; 'its risk is higher than CHAIRi because the reference set is "
      "incomplete'); Appendix A p.14 ('Hypothesis section pre-registered prior to taking measurements'); record "
      "RELATED_FULLTEXT_CHECK_A_2026-11-26.md rows A3-63 to A3-75")
TRACE = [
    ("sec2_related_work.md", "10", "Anonymous, 2026", "closest in aim: training-free methods scored against the lower envelope of content-free settings of the unedited model (25 on its main plane; called placebos by its authors) at each method's own coverage averaged over images; no audited configuration of six published methods beats it; a detector-guided method does, and so does one of the six when swept or scored on more images"),
    ("sec2_related_work.md", "31", "Anonymous (2026", "Table 2.1 row: question, data and systems, one gold per image set plus a reference-derived robustness re-score, no new labels, paired image bootstrap, descriptive leave-one-out band, injected gains, three pre-registered hypotheses; English (not stated by the authors; English benchmarks)"),
    ("sec2_related_work.md", "39", "Anonymous, 2026", "Position (ii): equal object coverage matched over all images or in coarse strata, computed from re-runs of the unedited model; robustness re-score under a reference-derived object set, not a factor. Search sentence: forum dated 19 Sept 2026, before the search; OpenReview not searched; not returned by OpenAlex or Semantic Scholar for its exact title on 2026-11-26 UTC; no verbosity slope across golds"),
    ("sec3_measurement_setup.md", "65", "Anonymous, 2026", "tested coverage-axis counterpart of the frontier residual: vertical distance at the method's own coverage to the lower envelope of content-free settings of its unedited model, with intervals and injected gains as positive controls"),
    ("supplementary.md", "330", "Anonymous, 2026", "its authors call content-free settings of the unedited model placebos (terminology only)"),
    ("supplementary.md", "1162", "Anonymous, 2026", "missed by the dated search; forum dated 19 Sept 2026; equal coverage over all images or coarse strata; one gold per image set; robustness re-score under reference-derived objects; no length or count dependence across golds; no per-image count match"),
    ("supplementary_SPIC.md", "286", "Anonymous, 2026", "as supplementary.md line 330"),
    ("supplementary_SPIC.md", "980", "Anonymous, 2026", "as supplementary.md line 1162"),
]
MAP = [("sec2_related_work.md", "Anonymous, 2026"), ("sec2_related_work.md", "Anonymous (2026"),
       ("sec3_measurement_setup.md", "Anonymous, 2026"), ("supplementary.md", "Anonymous, 2026")]
ST = "keyed_text (published-reported; Anonymous (2026), OpenReview 1yC9ZMBWCz, revised PDF sha256 ce6f816257e9, read 2026-11-26 UTC; fix package 2026-11-27_A_p3)"
MANIFEST = [
    ("25 (Anonymous 2026: content-free settings of the frontier on its main plane, LLaVA-1.5 with COCO; Section 2 and Table 2.1)", "row A3-63: 'the 27 settings listed here give 25 distinct configurations' (Table 1 caption, p. 5)", ST),
    ("6 (Anonymous 2026: published methods audited on LLaVA-1.5, written 'six'; Section 2 and Table 2.1)", "rows A3-65, A3-68: 'No audited configuration of six published methods beats this frontier' (abstract, p. 1); VCD, PAI, ProjectAway, Nullu, OPERA, DeCo (Section 4)", ST),
    ("500 (Anonymous 2026: COCO val2014 images; Table 2.1)", "row A3-68: '500 COCO val2014 images (Nullu's seed-0 draw)' (Appendix G, p. 28)", ST),
    ("5 (Anonymous 2026: methods run on MiniGPT-4, written 'five of them'; Table 2.1)", "row A3-68: 'ProjectAway, Oracle, and Permuted were not evaluated on MiniGPT-4' (Table 2 note, p. 8)", ST[:-1] + "; DERIVED: six minus ProjectAway)"),
    ("5 (Anonymous 2026: COCO reference captions behind the open-vocabulary re-score, written 'five'; Table 2.1)", "row A3-69: 'objects extracted from the five human COCO captions' (Table 20 caption, p. 27)", ST),
    ("3 (Anonymous 2026: pre-registered hypotheses H1 to H3, written 'three'; Table 2.1)", "row A3-71: 'Hypothesis section pre-registered prior to taking measurements: We predict: H1 ... H2 ... H3' (Appendix A, p. 14)", ST),
    ("2026-11-13 (Anonymous 2026: date of the revised version read, written '13 November 2026'; Section 2)", "row A3-75: forum page '19 Sept 2026 (modified: 13 Nov 2026)' (forum text sha256 b5bdb0cbb496)", "keyed_text (DESCRIPTIVE; OpenReview forum page; fix package 2026-11-27_A_p3)"),
    ("2026-09-19 (Anonymous 2026: date of the OpenReview forum, written '19 September 2026'; Section 2 and Supplementary S9)", "row A3-75: forum page '19 Sept 2026 (modified: 13 Nov 2026)' (forum text sha256 b5bdb0cbb496)", "keyed_text (DESCRIPTIVE; OpenReview forum page, displayed date; fix package 2026-11-27_A_p3)"),
    ("2026-11-26 (Anonymous 2026: date of the full-text read and of the title look-ups (UTC), written '26 November 2026'; Section 2 and Supplementary S9)", "header and row A3-75 of the record", "DERIVED (DESCRIPTIVE; date of the record; fix package 2026-11-27_A_p3)"),
]


def main(base, out, record):
    base, out = Path(base) / "paper", Path(out) / "paper"
    rsha = hashlib.sha256(Path(record).read_bytes()).hexdigest()[:12]
    bib = (base / "paperA.bib").read_text(encoding="utf8")
    anchor = "  doi = {10.48550/arXiv.2611.25814}\n}\n"
    assert bib.count(anchor) == 1
    (out / "paperA.bib").write_text(bib.replace(anchor, anchor + BIB), encoding="utf8")
    lines = (base / "intext_trace_A.tsv").read_text(encoding="utf8").rstrip("\n").split("\n")
    shifted = 0
    for i, l in enumerate(lines):
        c = l.split("\t")
        if len(c) > 3 and c[1] == "sec2_related_work.md" and c[2] in ("31", "38"):
            c[2] = str(int(c[2]) + 1); lines[i] = "\t".join(c); shifted += 1
    assert shifted == 4, shifted
    lines += ["\t".join(["A", f, ln, cit, "anonymous2026erasure", "OK", claim, "SUPPORTED", EV]) for f, ln, cit, claim in TRACE]
    (out / "intext_trace_A.tsv").write_text("\n".join(lines) + "\n", encoding="utf8")
    cmap = (base / "citation_map_A_v2.tsv").read_text(encoding="utf8")
    cmap += "".join("\t".join([f, c, "anonymous2026erasure", "unique"]) + "\n" for f, c in MAP)
    (out / "citation_map_A_v2.tsv").write_text(cmap, encoding="utf8")
    man = (base / "number_manifest.tsv").read_text(encoding="utf8")
    man += "".join("\t".join([n, "A", PKG + "RELATED_FULLTEXT_CHECK_A_2026-11-26.md", k, rsha, s]) + "\n" for n, k, s in MANIFEST)
    (out / "number_manifest.tsv").write_text(man, encoding="utf8")
    print(f"bib +1 entry; trace {shifted} shifted, +{len(TRACE)}; map +{len(MAP)}; manifest +{len(MANIFEST)} (record sha256 {rsha})")


if __name__ == "__main__":
    main(*sys.argv[1:4])
