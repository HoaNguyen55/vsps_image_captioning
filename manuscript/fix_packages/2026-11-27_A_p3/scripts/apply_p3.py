"""Fix package 2026-11-27_A_p3: apply the text edits to copies of Paper A at HEAD 170472d.

Usage: python3 -I apply_p3.py <base_dir> <out_dir>   (both hold paper/<file>)
Each OLD string must occur exactly once; files that carry a held zone keep their line count.
"""
import sys
from pathlib import Path

SCAR_ROW = (
    "| Anonymous (2026), ICLR 2027 submission, OpenReview 1yC9ZMBWCz (under review; the authors abbreviate their protocol "
    "SCAR, unrelated to the selected-completely-at-random assumption of the rows below) "
    "| Does a training-free mitigation method lower CHAIR$_i$ further than content-free settings of the unedited model reach "
    "at the same object coverage? "
    "| 500 COCO val2014 images and AMBER, with POPE for yes/no probing; LLaVA-1.5-7B with six published methods (VCD, PAI, "
    "ProjectAway, Nullu, OPERA, DeCo) and MiniGPT-4 with five of them; added in the revision: MARINE, PAI on more images, "
    "and VCD on Qwen3-VL-8B and Gemma-4-E4B "
    "| One gold per image set (COCO through CHAIR; AMBER's annotation); as a robustness check, the same captions re-scored "
    "against objects extracted from the five COCO reference captions, a set the authors call incomplete "
    "| No "
    "| Paired image bootstrap intervals for a skill score against the lower envelope of content-free settings (25 on "
    "LLaVA-1.5 with COCO); a "
    "leave-one-out band that the authors call descriptive; injected oracle gains and permuted labels as controls; three "
    "hypotheses pre-registered (their Appendix A) "
    "| English "
    "| The gold varied on fixed captions as the factor; the count matched on every image, where their coverage is matched "
    "over all images or in coarse strata; controls computed from two released caption files without re-running a model; "
    "registered tests of the slope ordering across golds |"
)
BU_ROW_END = "registered tests of the slope ordering across golds |\n| Lu et al. (2026), arXiv 2611.04099v2 (preprint)"

EDITS = {
    "sec2_related_work.md": [
        ("LeHaCE (Wei et al., 2024), the closest prior work in method, fits",
         "LeHaCE (Wei et al., 2024), the closest peer-reviewed work in method, fits"),
        ('Closest in aim, Fazli et al. (2026) re-evaluate six inference-time mitigation methods',
         "Closest in aim, a submission under review at ICLR 2027 (Anonymous, 2026; revised version of "
         "13 November 2026) scores training-free mitigation methods against the lower envelope of content-free "
         "settings of the unedited model (on its main plane, LLaVA-1.5 on COCO, 25 settings of a logit bias on object "
         "words, beam width, temperature, a cap on new tokens and a random weight fold, which its authors call "
         "placebos; they are unrelated to the seed placebo of "
         "Section 3.3), read at each method's own object coverage averaged over images; no audited configuration of "
         "six published methods beats that envelope, while a detector-guided "
         "method does, and so does one of the six when swept or scored on more images. Close in aim as well, "
         "Fazli et al. (2026) re-evaluate six inference-time mitigation methods"),
        ("rests on the selected-completely-at-random (SCAR) assumption;",
         "rests on the selected-completely-at-random (SCAR) assumption (in this paper, SCAR always denotes this "
         "assumption);"),
        ('except the "Statistical guarantee" and last columns, which give our reading;',
         'except the "Statistical guarantee" and last columns, which give our reading, and "Languages", which gives '
         "the language of the data where the authors do not name it;"),
        (BU_ROW_END,
         "registered tests of the slope ordering across golds |\n" + SCAR_ROW + "\n| Lu et al. (2026), arXiv 2611.04099v2 (preprint)"),
        ("a per-image count match is therefore not specific to this paper. Neither preprint varies the gold against "
         "which captions are scored, and LeHaCE uses one gold per data set (Table 2.1).",
         "a per-image count match is therefore not specific to this paper. The ICLR 2027 submission (Anonymous, 2026) "
         "compares training-free methods with content-free settings of their unedited model at equal object coverage, "
         "matched over all images or in coarse strata and computed from re-runs of that model, whereas the controls of "
         "Section 3.3 match on every image and use only the two released caption files. Neither preprint varies the "
         "gold against which captions are scored, LeHaCE uses one gold per data set, and the ICLR submission re-scores "
         "its captions under a second, reference-derived object set as a robustness check, not as a factor "
         "(Table 2.1)."),
        ("Table 2.1 rests on the main text of each work, S. Liu et al. (2025) in its arXiv version, Lee (2026) with its "
         "Appendix C and Bu and Gao (2026) with their Appendix A.",
         "Table 2.1 rests on the main text of each work, S. Liu et al. (2025) and Teisseyre et al. (2024) in their "
         "arXiv versions, Lee (2026) with its Appendix C, Bu and Gao (2026) with their Appendix A, and Anonymous "
         "(2026) in its revised version of 13 November 2026 with its Appendices A, F and G."),
        ("its queries retrieved 4 of the 11 closest works already known to us, so it cannot show that no such work "
         "exists.",
         "its queries retrieved 4 of the 11 closest works already known to us, so it cannot show that no such work "
         "exists. It also missed the ICLR 2027 submission (Anonymous, 2026), whose OpenReview forum is dated "
         "19 September 2026, before the search: OpenReview was not among the searched sources, and on 26 November 2026 "
         "neither OpenAlex nor Semantic Scholar returned the submission for its exact title; it was found after the "
         "search and read in full text on 26 November 2026. It scores the same captions under its primary gold "
         "and, as a robustness check, under a reference-derived object set that it calls incomplete; it does not "
         "compare a verbosity slope across golds."),
        ("their other appendices were searched by keyword only; records manuscript/fix_packages/2026-11-26_A_relwork/records/ -->",
         "their other appendices were searched by keyword only; records manuscript/fix_packages/2026-11-26_A_relwork/records/ -->"
         "<!-- fix package 2026-11-27_A_p3: Anonymous (2026) posted 19 Sept 2026 per the forum page (fetched for the "
         "novelty read of 2026-11-27, forum text sha256 b5bdb0cb); the 2026-11-17 protocol searched OpenAlex, Semantic "
         "Scholar and arXiv only; title look-ups on 2026-11-26 UTC: arXiv 0 entries, Semantic Scholar exact-title "
         "search total 0, OpenAlex no match (records/scarlookup/). Its open-vocabulary re-score: "
         "Tables 18 and 20 (Appendix F; 'its risk is higher than CHAIRi because the reference set is incomplete'). "
         "Teisseyre et al. read in arXiv 2404.00145v1 (sha256 706b4a77d42e): the IOS Press PDF link returned an HTML "
         "page. Every cell of Table 2.1 is checked in records/RELATED_FULLTEXT_CHECK_A_2026-11-26.md -->"),
        ("(PDF sha256 prefixes 1e1182ae78e7 and 69fe4e7a1015) -->",
         "(PDF sha256 prefixes 1e1182ae78e7 and 69fe4e7a1015) --><!-- cite (fix package 2026-11-27_A_p3): "
         "anonymous2026erasure = OpenReview 1yC9ZMBWCz, ICLR 2027 submission 60349, CC BY 4.0, under review; revised "
         "PDF (13 Nov 2026) sha256 ce6f816257e9, read in full text 2026-11-26 UTC: abstract ('No audited configuration "
         "of six published methods beats this frontier; MARINE does, and so does PAI when swept or scored on more "
         "images'); Table 1 (five knob families, '25 distinct configurations'; max new tokens 16 to 128); Section 3.2 "
         "(frontier = lower envelope); Section 6 ('coverage is matched in aggregate or in coarse strata'); records "
         "manuscript/fix_packages/2026-11-27_A_p3/records/ (RELATED_FULLTEXT_CHECK_A_2026-11-26.md, rows A3-63 to A3-75) -->"),
        ("| Not stated (TREC Disks 4 and 5) |", "| English (TREC Disks 4 and 5) |"),
    ],
    "sec3_measurement_setup.md": [
        ("The registered seed placebo admitted and selected",
         "The registered seed placebo (two sampling seeds of one model; Supplementary S3) admitted and selected"),
        ("and no registered test confirms it (Section 3.3).",
         "and no registered test confirms it (Section 3.3). A coverage-axis counterpart has been tested in a "
         "submission under review (Anonymous, 2026): it scores a mitigation method by its vertical distance, at its "
         "own object coverage, to the lower envelope of content-free settings of its unedited model, with intervals "
         "and injected gains as positive controls; in column 2, decoding methods are instead scored with the per-image "
         "control of Section 3.3, and only training-time methods with a frontier residual on the object count fitted on "
         "comparator systems; column 2 remains untested."),
    ],
    "sec10_discussion.md": [
        ("check it with a seed placebo (a check of the paired control only)",
         "check it with a seed placebo (two sampling seeds of one model; a check of the paired control only)"),
    ],
}
SUPP = [
    ("**Registered seed placebo.** The placebo compares two sampling seeds of one model on the same images;",
     "**Registered seed placebo.** The placebo compares two sampling seeds of one model on the same images (it is "
     "not one of the content-free settings of the unedited model that Anonymous, 2026, calls placebos; Section 2);"),
    ("the two statements about golds hold for both preprints. The protocol",
     "the two statements about golds hold for both preprints. The search also missed a submission to ICLR 2027 "
     "whose OpenReview forum is dated 19 September 2026 (Anonymous, 2026): OpenReview was not among its sources, "
     "and on 26 November 2026 neither OpenAlex nor Semantic Scholar returned the submission for its exact title; "
     "it was found after the search and read in full text on 26 November 2026. It compares training-free "
     "methods with content-free settings of their unedited model at equal object coverage, matched over all images "
     "or in coarse strata, under one gold per image set, and re-scores the same captions against objects extracted "
     "from the reference captions as a robustness check; it does not compare a length or count dependence across "
     "golds or match the number of mentioned objects on every image. The first statement about golds therefore "
     "holds for it only in that the gold is not a factor of its study. The protocol"),
]
EDITS["supplementary.md"] = SUPP
EDITS["supplementary_SPIC.md"] = SUPP
KEEP_LINES = {"sec3_measurement_setup.md", "sec10_discussion.md", "supplementary.md", "supplementary_SPIC.md"}


def apply(base, out):
    for name, pairs in EDITS.items():
        text = (base / "paper" / name).read_text(encoding="utf8")
        n0 = text.count("\n")
        for old, new in pairs:
            k = text.count(old)
            if k != 1:
                sys.exit(f"{name}: OLD occurs {k} times: {old[:70]!r}")
            text = text.replace(old, new)
        if name in KEEP_LINES and text.count("\n") != n0:
            sys.exit(f"{name}: line count changed")
        (out / "paper" / name).write_text(text, encoding="utf8")
        print(f"{name}: {len(pairs)} edits, lines {n0} -> {text.count(chr(10))}")


if __name__ == "__main__":
    apply(Path(sys.argv[1]), Path(sys.argv[2]))
