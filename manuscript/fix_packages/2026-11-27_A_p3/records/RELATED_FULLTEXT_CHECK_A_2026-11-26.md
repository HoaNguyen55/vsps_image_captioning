# Paper A, Table 2.1: every row checked cell by cell against the full text of the cited work (2026-11-26 UTC)

Scope: Table 2.1 and the sentences of Section 2 that describe its works, in `paper/sec2_related_work.md` of the paper repo at HEAD 170472d (file sha256 1e59b8972585ca7e6d240cc0e603a6b059c926c0a482c061ee7a98b337458296) and after fix package 2026-11-27_A_p3 (sha256 7110b2c0e75d6670b1a1e9355724e74799ad067dfdcd0e97913a03f25a0535de). Line numbers are those **after** the package: one row (Anonymous, 2026) is inserted at l.31, so the Lu et al. row moves from l.31 to l.32, the later rows by one, and "Position of this paper" from l.38 to l.39. At HEAD the table has 12 work rows plus "This paper"; after the package it has 13 work rows. REVIEW90_A cites older numbers (ten rows, Lu at l.29, the Position sentence at l.36): they predate commit 67b7c85, which added the Lee and Bu and Gao rows.

This record replaces, for Paper A, Section 2.1 of `manuscript/reviews/RELATED_FULLTEXT_CHECK_2026-11-15.md` (four rows, 33 statements). Its format is kept: Section 1 lists what was read, Section 2.0 the term counts behind the "no" cells, Section 2.1 one line per cell or sentence. Verdicts: CONFIRMED / WRONG / NOT STATED (not stated in the work) / NOT READ; "(Q)" marks a confirmed cell to which the full text adds a qualification that the cell omits. A "no" cell is confirmed "as far as the paper states", on the term search of Section 2.0. Cells the caption calls "our reading" (Statistical guarantee, What remains) are checked for the facts they state about the work, not for the reading itself.

Method. Open full texts were fetched on 2026-11-26 UTC (arXiv, NeurIPS proceedings, ACL Anthology, Europe PMC) with `curl` and a generic User-Agent; no personal name or e-mail address was sent. Texts were made with `pdftotext -layout` (Europe PMC: JATS XML to text), and quotes were located with `scripts/page_of.py` (PDF page = form feeds + 1). Five texts were already on disk and were reused after a sha256 check: Lu et al. v1 and v2, Lee, Bu and Gao (fix package 2026-11-26_A_relwork records) and Rashidi et al. (`.session_backup/2026-11-18/a_fulltext/`). The text of the ICLR submission is the one the novelty read of 2026-11-27 used (`NOVELTY90_A_SCAR_READ_2026-11-27.md`); I re-located every quote used here in it myself. Quotes are at most 25 words. No data-set caption text is quoted.

## 1. What was read

| work (row) | version read | source | pages | sha256 of the PDF | version of record |
|---|---|---|---|---|---|
| Feng et al. 2024 (l.24) | arXiv 2406.12663v1 (2024-06-18), the only version | https://arxiv.org/pdf/2406.12663v1 | 14 | d7a10dbe7c321ccfe6ddce98e871473117db567294f2b66ccb40db8bd1418d76 (same file as the 11-15 record) | the manuscript cites the arXiv version; arXiv API 2026-11-26: no journal reference |
| Neuhaus and Hein 2025, RePOPE (l.25) | arXiv 2504.15707v1, the only version | https://arxiv.org/pdf/2504.15707v1 | 10 | 1441bf61d4aff3c65c98bc481b1cddb6c7da3b2ece454062ac7d00de4e9bd9b2 | none found (arXiv API: no journal reference; OpenAlex title search: no other record) |
| Wei et al. 2024, LeHaCE (l.26) | NeurIPS 2024 proceedings PDF, main text, appendix and checklist | https://proceedings.neurips.cc/paper_files/paper/2024/file/c9b551a2e195a209fc0b280de2f7f781-Paper-Conference.pdf | 26 | 2e1da95455d849ffce515b519d75ed87cc6ee3fafbcd3f91bc41db7c2db7b1fa | this is the version of record (DOI 10.52202/079017-3538) |
| Fazli et al. 2026 (l.27) | arXiv 2609.01888v1, the only version | https://arxiv.org/pdf/2609.01888v1 | 13 | ddda10af81acb724ed6e7e67b64a2463e56586efcb87d5c02669b3874f933176 | none found |
| Min et al. 2025, SumGD (l.28) | Findings of NAACL 2025, ACL Anthology PDF (arXiv 2410.13321 also fetched, not used) | https://aclanthology.org/2025.findings-naacl.235.pdf | 16 | 51f2024192e6291d055c0e8c562ccafcd5c6d17befd03a5fcd74cb2f43995d7f | this is the version of record |
| Lee 2026 (l.29) | arXiv 2611.23179v1, the only version | records of 2026-11-26_A_relwork | 18 | 1e1182ae78e7ab61b36b8467fbaf0eb36c8da22d164d9f25025d37eb3d04dcfd | none (arXiv API 2026-11-26: v1 only, no journal reference) |
| Bu and Gao 2026 (l.30) | arXiv 2611.25814v1, the only version | records of 2026-11-26_A_relwork | 17 | 69fe4e7a1015251f0e335e387dbefcd54907111a1dd8c7cbac8d18856586aed1 | none |
| Anonymous 2026, ICLR 2027 submission 60349 (l.31, added) | revised PDF of 13 Nov 2026, main text and Appendices A to G read in the parts cited, all 49 pages searched | https://openreview.net/forum?id=1yC9ZMBWCz (forum text sha256 b5bdb0cbb496) | 49 | ce6f816257e96dc691808bd9a96d315c16b143af901d56fac762ecc09941b40f | none: under double-blind review, CC BY 4.0; arXiv title searches on 2026-11-26 UTC returned 0 entries (`api_title_erasure.xml`, `api_title_placebo.xml`) |
| Lu, Zhu, Li 2026 (l.32) | arXiv 2611.04099v2 (2026-11-23), main text; the 19-page supplementary material is not in the PDF and was not read | records of 2026-11-26_A_relwork | 29 | 61a3d859772f3db2288b10c6455fbc8f00011682abc8c663587220fcbac5097a | none (arXiv API 2026-11-26: v2 current, no journal reference; a Zenodo evidence bundle exists, 10.5281/zenodo.24442303, per OpenAlex) |
| Rashidi, Zobel, Moffat 2024 (l.33) | ACM TOIS 42(1), article 19, publisher PDF | `.session_backup/2026-11-18/a_fulltext/` | 31 | 5a4110ed1b3e5a59a04b3eb4ceaf90668874bae007c58590b6724fe0af9d9495 | this is the version of record |
| Molotkov and Artomov 2023 (l.34) | Bioinformatics Advances 3(1) vbad128, Europe PMC full text PMC10517638 (JATS XML; no page numbers, places given by section) | https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10517638/fullTextXML (XML sha256 aa20d0544eb1) | – | – | this is the version of record |
| Teisseyre, Furmańczyk, Mielniczuk 2024 (l.35) | arXiv 2404.00145v1 (2024-03-29); the ECAI 2024 version was **not read**: https://ebooks.iospress.nl/pdf/doi/10.3233/FAIA240675 returned an HTML landing page, not a PDF, to one request | https://arxiv.org/pdf/2404.00145v1 | 14 | 706b4a77d42e4ba8757d5a1f9f469cf1567e977650549f7db970d95e2fc590b0 | FAIA 392, doi 10.3233/FAIA240675 (Crossref title equal to the arXiv title) |
| S. Liu et al. 2025 (l.36) | arXiv 2407.09735v3 (2025-02-24) | https://arxiv.org/pdf/2407.09735v3 | 35 | 2a932e76f7e87f7655fcbed6e5b0125f757a55d09ab8dcd3c88d5affae901398 (same file as the 11-15 record) | JASA 120(552), doi 10.1080/01621459.2025.2474266, not read (not open access) |

## 2. Verdict per cell and per sentence

### 2.0 Term search behind the "no" cells (hits in the whole text, case-insensitive, hyphenation at line ends undone)

Made by `scripts/term_search.py`; the table is `TERM_SEARCH_A_2026-11-26.md`. Hits that are reference titles ("BLIP: Bootstrapping ..."), seeds of image sampling, or the word "significantly" in prose were checked by hand and are not statistical procedures; they are named in the cell notes below.

| text | preregist | registered | confidence interval | bootstrap | std / SD | ± | seed(s) | p-value | significan | English | caption | annotat | gold / ground truth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Feng, arXiv v1 | 0 | 0 | 0 | 1 (a reference title) | 0 | 0 | 1 (image sampling) | 0 | 2 (prose) | 0 | 102 | 7 | 13 |
| RePOPE, arXiv v1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7 (prose) | 0 | 0 | 27 | 6 |
| LeHaCE, NeurIPS | 0 | 1 (checklist boilerplate) | 4 | 2 (a reference title; checklist) | 3 | 0 | 0 | 1 | 18 | 0 | 7 | 0 | 1 |
| Fazli, arXiv v1 | 0 | 0 | 0 | 1 (a reference title) | 0 | 0 | 2 ("seed=42") | 0 | 1 (prose) | 0 | 7 | 1 | 7 |
| SumGD, Findings NAACL | 0 | 0 | 0 | 1 (a reference title) | 0 | 0 | 0 | 0 | 14 (prose) | 0 | 17 | 3 | 1 |
| Lee, arXiv v1 | 0 | 0 | 0 | 17 | 0 | 2 | 12 | 0 | 6 | 0 | 144 | 0 | 14 |
| Bu and Gao, arXiv v1 | 0 | 0 | 1 | 6 | 0 | 1 | 20 | 0 | 2 | 1 | 50 | 20 | 6 |
| Anonymous, revised PDF | 7 | 5 | 4 | 6 | 2 | 17 | 10 | 0 | 6 | 0 | 45 | 115 | 6 |
| Lu, arXiv v2 | 24 | 36 | 1 | 12 | 9 | 5 | 72 | 0 | 5 | 7 | 1 | 26 | 109 |
| Rashidi, TOIS | 0 | 0 | 1 | 9 | 0 | 6 | 1 | 25 | 41 | 1 | 0 | 1 | 2 |
| Molotkov, PMC | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 8 | 7 | 0 | 0 | 1 | 6 |
| Teisseyre, arXiv v1 | 0 | 0 | 0 | 0 | 0 | 168 (table entries) | 0 | 7 | 12 | 0 | 0 | 0 | 0 |
| S. Liu, arXiv v3 | 0 | 0 | 14 | 0 | 1 | 0 | 0 | 1 | 5 | 0 | 0 | 0 | 0 |

### 2.1 Cells of Table 2.1 and the Section 2 sentences on the same works

Column "line" is the line of `sec2_related_work.md` after the package.

**Feng et al. (2024)** — the cells A-26 to A-33 of the 11-15 record were checked against the same PDF (same sha256) and are carried; re-located here.

| id | line | statement | place in the full text | quote | verdict | note |
|---|---|---|---|---|---|---|
| A3-01 | 24 | identity: arXiv 2406.12663 | arXiv API | – | CONFIRMED | |
| A3-02 | 24 | Question: do more details bring more hallucination, and is CHAIR evidence for it reliable? | title; Section 3.2 p. 3 | "Do More Details Always Introduce More Hallucinations" | CONFIRMED | = A-28 |
| A3-03 | 24 | Data and systems: 500 COCO images, LLaVA-1.5 (CHAIR check); 500 Visual Genome images, 3 LVLMs | Section 3.2 p. 3; Section 5.1 p. 7 | "500 randomly selected images from the MSCOCO validation dataset using LLaVA-1.5" | CONFIRMED | = A-29 |
| A3-04 | 24 | Gold used: CHAIR gold as released; Visual Genome regions for the new metrics | Section 3.2 p. 3; Section 5.1 p. 7 | – | CONFIRMED | = A-30 |
| A3-05 | 24 | Needs new labels: yes, manual inspection of flagged objects | Section 3.2 p. 3 | "over 55% of these identified hallucinations are unjustified" | CONFIRMED | = A-31 |
| A3-06 | 24 | Statistical guarantee: none, one share, no interval | Section 2.0: no interval, test or bootstrap procedure | – | CONFIRMED | = A-32 |
| A3-07 | 24 | Languages: English | not named; data are MSCOCO and Visual Genome | – | CONFIRMED under the new caption | at HEAD this was NOT STATED (A-33); the package applies block A-3 of the 11-15 record to the caption (l.20), so "Languages" now gives the language of the data where the authors do not name it |
| A3-08 | 24 | What remains (our reading) | facts: no gold varied, no slope across systems | – | CONFIRMED | |
| A3-09 | 14 | inspect the objects CHAIR flags in LLaVA-1.5 captions of 500 COCO images, judge more than half unjustified; reference captions omit detail, more so for detailed captions; embedding-based metrics | Section 3.2 pp. 3-4; Section 4.3 pp. 6-7 | "both are exacerbated in detailed captions" | CONFIRMED | = A-26, A-27 |

**Neuhaus and Hein (2025), RePOPE**

| id | line | statement | place | quote | verdict | note |
|---|---|---|---|---|---|---|
| A3-10 | 25 | identity: arXiv 2504.15707 | arXiv API | – | CONFIRMED | |
| A3-11 | 25 | Question: do COCO label errors change POPE results? | abstract p. 1; Section 1 p. 1 | "show that the errors significantly impact the" (results) | CONFIRMED | |
| A3-12 | 25 | Data and systems: 500 COCO images, 17 open-weight model variants | p. 1 l.42; Section 4.1 p. 3; Table 2 pp. 5-6 (17 ranked rows, InternVL2.5-26B to PaliGemma-3B) | "We re-annotate all 500 images"; "We evaluate a range of open-weight models on POPE" | CONFIRMED | the count 17 is the number of rows of the ranking tables |
| A3-13 | 25 | Gold used: re-annotated yes/no answers | p. 1 | "based on consensus decision of two human labelers" | CONFIRMED | |
| A3-14 | 25 | Needs new labels: yes, full re-annotation by two labellers | p. 1 | as A3-13 | CONFIRMED | |
| A3-15 | 25 | Statistical guarantee: none, rankings compared by inspection | Section 2.0: 0 hits for interval, bootstrap, test; p. 4 | "The ranking according to the F1 score is heavily impacted by the relabeling" | CONFIRMED | |
| A3-16 | 25 | Languages: English | not named; COCO questions in English | – | CONFIRMED under the new caption | |
| A3-17 | 25 | What remains (our reading) | facts: yes/no probing, one corrected gold | – | CONFIRMED | |
| A3-18 | 14 | RePOPE re-annotates the POPE images and finds that F1 rankings of models shift | p. 4 | as A3-15 | CONFIRMED | |

**Wei et al. (2024), LeHaCE**

| id | line | statement | place | quote | verdict | note |
|---|---|---|---|---|---|---|
| A3-19 | 26 | identity: NeurIPS, doi 10.52202/079017-3538 | Crossref (BIB_VERIFY row wei2024stable OK); proceedings page | – | CONFIRMED | |
| A3-20 | 26 | Question: how does description length drive CHAIR, and how to compare models at equal length? | abstract p. 1; Section 4 p. 5 | "instructions indirectly affect hallucinations through the length of image descriptions" (abstract p. 1); evaluation "at lengths of 20, 40, 60, and 80 words" (p. 6) | CONFIRMED | |
| A3-21 | 26 | Data and systems: 256 COCO and 256 NoCaps images, 12 LVLMs, 25 instructions | Section 3 p. 3; Section 4.3 p. 6 | "twelve popular LVLMs are included"; "25 different instructions to generate image descriptions for 256 images"; "the NoCaps [46] validation set, each comprising randomly selected 256 images" | CONFIRMED | |
| A3-22 | 26 | Gold used: one CHAIR gold per data set, never varied | Section 3 p. 3 | "Given the ground truth objects in the image, CHAIRI calculates" | CONFIRMED | "never varied": no passage varies the gold (term search; "annotat" 0 hits) |
| A3-23 | 26 | Needs new labels: no | – | – | CONFIRMED | |
| A3-24 | 26 | Statistical guarantee: per-model linear fit (r, R², p); stability by relative standard deviation | Fig. 2 caption p. 4; Section 4.4 p. 7 | "R2 and P represent the coefficient of determination and p-value"; "Relative Standard Deviation (RSD)" | CONFIRMED (Q) | Fig. 2 also draws a 95% confidence band around each fitted line (p. 4); the cell omits it |
| A3-25 | 26 | Languages: English | not named; MSCOCO and NoCaps | – | CONFIRMED under the new caption | |
| A3-26 | 26 | What remains (our reading) | facts: length line fitted per model, one gold | – | CONFIRMED | |
| A3-27 | 10 | fits a model-specific curve of hallucination against description length and evaluates every model at a uniform length; reports the slope as a model-level metric, under one gold per data set | abstract p. 1; Section 4 p. 5; Table 1 p. 6 (LCI GR, LCS GR) | "LeHaCE incorporates the curve slope as an innovative hallucination evaluation metric" | CONFIRMED | the package changes "the closest prior work in method" to "the closest peer-reviewed work in method" (A3-63) |

**Fazli et al. (2026)**

| id | line | statement | place | quote | verdict | note |
|---|---|---|---|---|---|---|
| A3-28 | 27 | identity: arXiv 2609.01888 | arXiv API (v1 only) | – | CONFIRMED | |
| A3-29 | 27 | Question: do mitigation gains reflect grounding or cautious generation? | abstract p. 1 | "whether lower hallucination scores reflect improved multimodal grounding or more conservative generation" | CONFIRMED | |
| A3-30 | 27 | Data and systems: 500 COCO images (CHAIR), AMBER, MMStar; 3 LVLMs × 6 methods | Section 2 p. 2 (Table, "3 LVLMs × 6 methods × 3 benchmarks"); Appendix p. 9 | "on 500 images sampled with seed=42 from the COCO 2014 validation split" | CONFIRMED (Q) | the abstract says "four benchmarks" (p. 1), the body three; the cell follows the body |
| A3-31 | 27 | Gold used: benchmark gold as released | Section 2 p. 2 | – | CONFIRMED | |
| A3-32 | 27 | Needs new labels: no | – | – | CONFIRMED | |
| A3-33 | 27 | Statistical guarantee: none, correlations on single runs | Section 3 p. 3; Appendix p. 8 | "(Pearson r = 0.73)"; "All runs use seed=42" | CONFIRMED | |
| A3-34 | 27 | Languages: English | not named; COCO, AMBER, MMStar | – | CONFIRMED under the new caption | |
| A3-35 | 27 | What remains (our reading) | facts: aggregate correlations, one gold | – | CONFIRMED | |
| A3-36 | 10 | re-evaluate six inference-time mitigation methods; quote "current evaluation protocols may overestimate progress by rewarding conservative generation" | abstract p. 1 | quote verbatim (p. 1) | CONFIRMED | the package changes "Closest in aim" to "Close in aim as well" (A3-63) |

**Min et al. (2025), SumGD**

| id | line | statement | place | quote | verdict | note |
|---|---|---|---|---|---|---|
| A3-37 | 28 | identity: Findings of NAACL, doi 10.18653/v1/2025.findings-naacl.235 | Crossref (BIB_VERIFY OK) | – | CONFIRMED | |
| A3-38 | 28 | Question: can summary-guided decoding lower hallucination without losing recall? | abstract p. 1 | "SumGD achieves Pareto optimality" (precision and recall) | CONFIRMED | |
| A3-39 | 28 | Data and systems: 200 COCO images, 4 LVLM variants; 200 Visual Genome images | Section 4.1 p. 5 | "descriptions for 200 images from the MSCOCO 2014 validation"; "LLAVA-1.5 (7B/13B)" and "InstructBLIP (7B/13B)"; "200 images from the VG dataset" | CONFIRMED | |
| A3-40 | 28 | Gold used: CHAIR gold as released | Section 4.1 p. 5 | – | CONFIRMED (Q) | SHR compares responses with the VG region descriptions through GPT-4 (p. 5); the "Needs new labels" cell names the judge |
| A3-41 | 28 | Needs new labels: no (a language-model judge for one metric) | p. 5 | "We used GPT-4o (gpt-4o-2024-08-06) for hallucination judgement" | CONFIRMED | |
| A3-42 | 28 | Statistical guarantee: none | Section 2.0: "significantly" in prose only; no interval or test | – | CONFIRMED | |
| A3-43 | 28 | Languages: English | not named | – | CONFIRMED under the new caption | |
| A3-44 | 28 | What remains (our reading): SumGD reports recall next to CHAIR | Table 1 p. 6 (CS, CI, R) | – | CONFIRMED | |

**Lee (2026)** — passages first read for fix package 2026-11-26_A_relwork (its VERIFY.md §4.1); re-located in the same text file.

| id | line | statement | place | quote | verdict | note |
|---|---|---|---|---|---|---|
| A3-45 | 29 | identity: arXiv 2611.23179 (preprint) | arXiv API 2026-11-26: v1 only | – | CONFIRMED | |
| A3-46 | 29 | Question: share of the CHAIR gain reproduced by earlier stopping at equal recall; can lost coverage be restored? | abstract p. 1 | "A positive end-of-sequence (EOS) logit bias lets the base model reach the recall of each PO model" | CONFIRMED | |
| A3-47 | 29 | Data and systems: 500 COCO val2014 images and 500 held out, AMBER, POPE, MMStar; LLaVA-1.5-7B and four checkpoints | p. 1; Section 3 p. 4 | "four public PO checkpoints of LLaVA-1.5-7B"; "CHAIR-500 uses 500 random images of COCO val2014"; "held-out set of 500 other COCO val2014 images" | CONFIRMED | |
| A3-48 | 29 | Gold used: as released (public CHAIR script; AMBER) | Section 3 p. 4 | "public chair.py and the official AMBER inference script" | CONFIRMED | |
| A3-49 | 29 | Needs new labels: no | – | – | CONFIRMED | |
| A3-50 | 29 | Statistical guarantee: paired image bootstrap, cross-fitted matching, no multiplicity correction, one acceptance criterion fixed before the held-out set | Section 2.4 p. 3; Scope p. 8; Section 6.1 p. 7 | "We resample the images 1,000 times with replacement"; "without a correction for multiple comparisons"; "one acceptance criterion before generating the held-out set" | CONFIRMED | |
| A3-51 | 29 | Languages: English | not named; prompt "Please describe this image in detail." (p. 4) | – | CONFIRMED under the new caption | |
| A3-52 | 29 | What remains: per-image object-count truncation is an appendix diagnostic | Appendix C p. 12 | "The two oracle rows truncate each base caption to the word count or to the object-mention count" | CONFIRMED | |
| A3-53 | 10, 39 | the sentences on Lee (58 to 86 percent of the CHAIR_i gain of three of four; appendix diagnostic) | abstract p. 1; Appendix C p. 12 | as VERIFY.md §4.1 | CONFIRMED | |

**Bu and Gao (2026)** — as for Lee (VERIFY.md §4.2).

| id | line | statement | place | quote | verdict | note |
|---|---|---|---|---|---|---|
| A3-54 | 30 | identity: arXiv 2611.25814 (preprint) | arXiv API: v1 only | – | CONFIRMED | |
| A3-55 | 30 | Question | abstract p. 1 | "Every trained system is compared with its base model's caption truncated to the same object recall" | CONFIRMED | |
| A3-56 | 30 | Data and systems: 2,000 COCO val2014 images (500 to fit, 1,500 held out), AMBER, Object HalBench; LLaVA-1.5-7B with eight methods and SENTINEL; Qwen2.5-VL-7B; own DPO checkpoints | Section 3.1 pp. 4-5 | "2000 COCO val2014 images in three disjoint batches"; "with the eight public methods above and SENTINEL" | CONFIRMED | |
| A3-57 | 30 | Gold used: one gold per data set; human check of the evaluator | Sections 3.1-3.2 p. 5; Section 8 p. 12 | "with its official annotation"; "Task A (600 items)" | CONFIRMED | |
| A3-58 | 30 | Needs new labels: no for the accounting; new human judgements for the evaluator check | Section 8 p. 12 | as A3-57 | CONFIRMED | |
| A3-59 | 30 | Statistical guarantee: image bootstrap; criteria frozen inside the project; 32 criteria, 5 failed; no family-wise correction | Section 3.2 p. 5; Section 3.5 p. 6; Section 1 p. 2; Appendix A p. 14 | "1000-draw image-level bootstraps"; "The freeze is internal to the project"; "including 5 failures"; "We apply no family-wise correction" | CONFIRMED | |
| A3-60 | 30 | Languages: English | Section 8 p. 12 | "The annotators saw the English captions together with" | CONFIRMED | |
| A3-61 | 30 | What remains: their truncation keeps one number of objects for all images; their random deletion removes a caption's own mentions | Section 4 p. 6; Section 3.4 p. 5 | as VERIFY.md §4.2 | CONFIRMED | |
| A3-62 | 10, 39 | the sentences on Bu and Gao | as VERIFY.md §4.2 | – | CONFIRMED | |

**Anonymous (2026), ICLR 2027 submission (row added by this package; text at l.10, l.31 and l.39)**

| id | line | statement | place | quote | verdict | note |
|---|---|---|---|---|---|---|
| A3-63 | 10 | closest in aim: training-free mitigation methods scored against the lower envelope of content-free settings of the unedited model, 25 on its main plane (LLaVA-1.5 on COCO) (object-word logit bias, beam width, temperature, a cap on new tokens, a random weight fold), which the authors call placebos | Section 1 p. 2; Table 1 p. 5 | "fits a placebo frontier as the lower envelope of content-free controls applied to the unedited model"; "the 27 settings listed here give 25 distinct configurations"; other planes have fewer cells (Table 20 p. 27: MiniGPT-4 on COCO, 8) | CONFIRMED | "closest in aim" and the re-ranking of LeHaCE ("closest peer-reviewed work in method") and Fazli ("close in aim as well") are our reading, following W2 of the novelty read |
| A3-64 | 10 | read at each method's own object coverage averaged over images | Section 1 p. 2; Appendix A p. 14 | "The score is the method's vertical gap to the frontier at its own coverage"; "Coverage is computed per image ... and then averaged over images" | CONFIRMED | |
| A3-65 | 10 | no audited configuration of six published methods beats that envelope; a detector-guided method does, and so does one of the six when swept or scored on more images | abstract p. 1; Section 5 p. 10 | "No audited configuration of six published methods beats this frontier; MARINE does, and so does PAI when swept or scored on more images" | CONFIRMED | |
| A3-66 | 31 | identity: ICLR 2027 submission, OpenReview 1yC9ZMBWCz, under review; protocol abbreviated SCAR | forum page; PDF p. 1 | "ICLR 2027 Conference Submission60349"; "SCAR (Suppression-Corrected Assessment of Reduction)" (p. 2) | CONFIRMED | anonymous under double-blind review; not peer-reviewed |
| A3-67 | 31 | Question | abstract p. 1 | "if the hallucination mitigation method does not improve hallucination risk at the same coverage compared to the results that can be achieved by content-free changes" | CONFIRMED | |
| A3-68 | 31 | Data and systems: 500 COCO val2014 images and AMBER, POPE for yes/no probing; LLaVA-1.5-7B with VCD, PAI, ProjectAway, Nullu, OPERA, DeCo; MiniGPT-4 with five; revision: MARINE, PAI on more images, VCD on Qwen3-VL-8B and Gemma-4-E4B | Section 4 pp. 6-7; Table 2 note p. 8; Appendix G p. 28; Section 6 p. 10 | "Nullu's seed-0 draw" (500 COCO val2014 images); "POPE uses 9,000 questions"; "ProjectAway, Oracle, and Permuted were not evaluated on MiniGPT-4"; "on Qwen3-VL-8B and Gemma-4-E4B we ported only VCD" | CONFIRMED | MARINE and PAI at 5,000 images: Section 5 p. 10 ("MARINE (Zhao et al., 2025) and a search ranked ... are above the frontier") |
| A3-69 | 31 | Gold used: one gold per image set; robustness re-score against objects extracted from the five COCO reference captions, a set the authors call incomplete | Table 18 p. 26; Table 20 caption p. 27 | "objects extracted from the five human COCO captions"; "its risk is higher than CHAIRi because the reference set is incomplete" | CONFIRMED | |
| A3-70 | 31 | Needs new labels: no | Ethics statement p. 11 ("did not ... involve human subjects") | – | CONFIRMED | |
| A3-71 | 31 | Statistical guarantee: paired image bootstrap for a skill score; leave-one-out band called descriptive; injected oracle gains and permuted labels; three hypotheses pre-registered | Table 2 caption p. 8; Section 3.3 p. 6; Section 5 p. 10; Appendix A p. 14 | "2,000 paired image resamples"; "Clearing the band is therefore descriptive only"; "permuted labels remove 33.1%"; "Hypothesis section pre-registered prior to taking measurements" | CONFIRMED | the pre-registration is the authors' statement; no registry link is given |
| A3-72 | 31 | Languages: English | not named; COCO, AMBER, POPE | – | CONFIRMED under the new caption | |
| A3-73 | 31 | What remains: their coverage is matched over all images or in coarse strata | Section 6 p. 10 | "coverage is matched in aggregate or in coarse strata" | CONFIRMED | |
| A3-74 | 31 | What remains: their controls need a re-run of the model | Section 4 p. 11 | "Recomputing the frontier takes a one-off cost of ∼22 GPU-hours" | CONFIRMED | our reading that Section 3.3's controls need only two caption files: `sec3_measurement_setup.md` l.32 |
| A3-75 | 39 | Position (ii) and the search sentence on the submission; "whose OpenReview forum is dated 19 September 2026"; neither OpenAlex nor Semantic Scholar returns it for its exact title | as A3-64, A3-69, A3-73, A3-74; forum page; `scarlookup/` (2026-11-26 UTC: Semantic Scholar title search total 0, `s2_title.json`; OpenAlex search and title.search: no matching record, `oa_title.json`, `oa_titlefilter.json`; arXiv 0 entries) | "19 Sept 2026 (modified: 13 Nov 2026)" | CONFIRMED | the forum date is the date OpenReview displays, not necessarily the first public date; the Semantic Scholar /match endpoint answered HTTP 429 after retries and was not used | "does not compare a verbosity slope across golds": no slope of a score on object count across systems in the text (the plane is coverage against CHAIR_i) |

**Lu, Zhu, Li (2026)** — re-read against v2 (the review's P3 item); v1 cells A-09 to A-17 of the 11-15 record are superseded.

| id | line | statement | place in v2 | quote | verdict | note |
|---|---|---|---|---|---|---|
| A3-76 | 32 | identity: arXiv 2611.04099v2 (preprint); bib entry carries the v2 title | arXiv API 2026-11-26: v2 (updated 2026-11-23) current | – | CONFIRMED | **applied at HEAD** by fix package 2026-11-26_A_relwork (bib, row and l.38/39 comment); this package changes nothing in the Lu entry or row |
| A3-77 | 32 | Question: do readings and rankings move when the evaluation contract changes, with predictions frozen? | abstract p. 1 | "With predictions frozen, switching only the gold reverses a method ordering" | CONFIRMED (Q) | v2 adds a constructive layer, the audited evaluation reading (AER, "post-freeze"), and releases "EvalLever, a registered audit workflow" (abstract); the cell does not name them, and neither bears on a gold varied on captions |
| A3-78 | 32 | Data and systems: DocRED under two gold versions; HacRED; TACRED revisions, a UD probe, translation, retrieval, QA and code; boundary results on SST-2, NER and XNLI | abstract p. 1; Section 4.1 p. 7; Section 4.4 p. 12; Section 6 p. 16 | "Evidence spans DocRE, HacRED, a UD probe, released gold revisions, and a replication"; "The findings span SST-2 [95], NER [96], XNLI [97]" | CONFIRMED | |
| A3-79 | 32 | Gold used: officially released gold revisions | p. 4, note of Table 1 | "re-annotation under a written protocol, officially released" | CONFIRMED | |
| A3-80 | 32 | Needs new labels: no | – | – | CONFIRMED | |
| A3-81 | 32 | Statistical guarantee: document-paired bootstrap, Holm, no-flip margin lemma; registration with timestamped amendments; gold-switch reversal in the exploratory tier; "confirmatory in discipline rather than prospectively registered" | Section 4.1 p. 7; Section 3.3 p. 5; abstract p. 1 | "All intervals: document-paired bootstrap"; "Lemma B: no-flip margin guarantee"; "147 amendments"; "exploratory tier but Holm-surviving"; "confirmatory in discipline rather than prospectively registered" | CONFIRMED | |
| A3-82 | 32 | Languages: English and Chinese (relation extraction); German–English and Chinese–English (translation) | abstract p. 1; Section 4.1 p. 7 | "58.7–71% de-en, 86–91% zh-en"; "HacRED ... (Chinese, 15 seeds)" | CONFIRMED | |
| A3-83 | 32 | What remains: open-ended captions outside their tested scope | Section 3.2 p. 5; "caption" 1 hit (a table caption) | "open-ended generation is untested scope" | CONFIRMED | the review's question ("whether it still places open-ended generation outside its tested scope") is answered yes |
| A3-84 | 39 | (i): hold predictions fixed, exchange officially released gold versions in a partly registered audit centred on structured prediction; open-ended generation outside the tested scope | Section 2 p. 3; Section 1 p. 2; Section 3.2 p. 5 | "holding predictions fixed, we measure the leverage of switching among released golds"; "structured prediction is the densest testbed" | CONFIRMED | |

**Rashidi, Zobel, Moffat (2024)** — the eight NOT READ cells of the 11-15 record (A-18 to A-25) are now checked in the publisher PDF (the row was rewritten from it on 2026-11-18, `sec2_related_work.md` l.20 comment).

| id | line | statement | place (PDF page = article page 19:n) | quote | verdict | note |
|---|---|---|---|---|---|---|
| A3-85 | 33 | identity: ACM TOIS, doi 10.1145/3596511 | Crossref; BIB_VERIFY row OK (years 2023/2024, documented) | – | CONFIRMED | |
| A3-86 | 33 | Question: how do judgment errors affect retrieval measures, orderings and significance tests? | abstract p. 1 | "a model of systematic errors in binary relevance judgments that can be tuned" | CONFIRMED | |
| A3-87 | 33 | Data and systems: TREC 7 and Robust 2004 binary judgments; top 50 systems; AP, RBP, NDCG, P@10, RR | Table 2 p. 16; Section 5 p. 16; Section 1 p. 2 | "The runs from the top 50 systems"; "precision-at-k-documents-returned (P@k), and reciprocal rank (RR)" | CONFIRMED | |
| A3-88 | 33 | Gold used: TREC judgments as true labels, perturbed in both directions (random flips; rank-dependent flips) | Section 1 p. 2; Section 3 pp. 8-9 | "we call these the judgoids"; "random qrel flips"; "Simulation of Rank-biased Judgment Errors" | CONFIRMED | |
| A3-89 | 33 | Needs new labels: no (simulated errors) | Section 3 | – | CONFIRMED | |
| A3-90 | 33 | Statistical guarantee: distribution of "true" scores, orderings and p values behind perturbed results | Section 4 pp. 14-15 | "attestment-based p values for those same pairs of systems" (p. 16) | CONFIRMED | |
| A3-91 | 33 | Languages: English (TREC Disks 4 and 5); at HEAD "Not stated (TREC Disks 4 and 5)" | p. 11; TREC "English Documents" page (https://trec.nist.gov/data/docs_eng.html, fetched 2026-11-26 UTC, `trec_docs_eng.html` sha256 e952f2e0c96c) | "use Disks 4 and 5 from TREC"; the TREC page lists "Text Research Collection Volume 4" and "Volume 5" among its English documents | CONFIRMED under the new caption | the cell is changed by the package to follow the caption (block A-3); the article does not name the language (its one "English" hit is not about the data) |
| A3-92 | 33 | What remains (our reading) | facts: retrieval, errors in both directions | – | CONFIRMED | |
| A3-93 | 12 | with errors introduced through a model of judge error, orderings that tests report as significant can be incorrect | abstract p. 1 | "orderings of systems that statistical tests report as significant but are nonetheless incorrect" | CONFIRMED | was NOT READ (A-18) |

**Molotkov and Artomov (2023)** — Europe PMC full text (section names; no page numbers).

| id | line | statement | place | quote | verdict | note |
|---|---|---|---|---|---|---|
| A3-94 | 34 | identity: Bioinformatics Advances, doi 10.1093/bioadv/vbad128 | Crossref (BIB_VERIFY OK); PMC10517638 | – | CONFIRMED | |
| A3-95 | 34 | Question: is a validation set a random sample of all positives (SCAR), or is the reported score inflated? | Abstract | "test for the violation of the SCAR assumption"; "causing the inflation of performance estimates" | CONFIRMED | |
| A3-96 | 34 | Data and systems: simulations; validations of five published gene-prioritisation tools | Sections 2.4, 3.1; Section 3.3 and Table 1 | "several previously published gene prioritization tools (Aerts et al. 2006, Linghu et al. 2009, Ning et al. 2015, Isakov et al. 2017, Kolosov et al. 2021)" | CONFIRMED | five references |
| A3-97 | 34 | Gold used: gold-standard gene sets | Section 2; Section 3.3 | validation sets of disease genes | CONFIRMED | |
| A3-98 | 34 | Needs new labels: no, but a lower bound on the number of positives | Abstract; Section 2.2 | "under the weak assumptions of a lower bound on the number of positive examples" | CONFIRMED | |
| A3-99 | 34 | Statistical guarantee: empirical or hypergeometric p-value under SCAR | Section 2.1; Section 2.2 | "Calculate the empirical P-value"; "cumulative distribution function of hypergeometric distribution" | CONFIRMED | |
| A3-100 | 34 | Languages: not applicable | – | – | CONFIRMED | |
| A3-101 | 34 | What remains (our reading) | – | – | CONFIRMED | |
| A3-102 | 12 | tests of the SCAR assumption exist (Molotkov and Artomov) | Abstract | as A3-95 | CONFIRMED | |

**Teisseyre et al. (2024)** — arXiv 2404.00145v1 (the ECAI version was not reachable as a PDF).

| id | line | statement | place | quote | verdict | note |
|---|---|---|---|---|---|---|
| A3-103 | 35 | identity: ECAI, doi 10.3233/faia240675 | Crossref (BIB_VERIFY OK, title equal to arXiv v1) | – | CONFIRMED | cells checked in arXiv v1; the package adds "Teisseyre et al. (2024) ... in their arXiv versions" to the l.39 sentence on what Table 2.1 rests on |
| A3-104 | 35 | Question: does PU data satisfy SCAR? | abstract p. 1 | "a relatively simple and computationally fast test that can be used to determine whether the observed data meet the SCAR assumption" | CONFIRMED | |
| A3-105 | 35 | Data and systems: 7 public and 2 synthetic data sets | Section 5.1 p. 8 | "4 popular tabular datasets"; "3 image datasets"; "two artificial datasets (Art1 and Art2)" | CONFIRMED | |
| A3-106 | 35 | Gold used: class labels, partly hidden | Section 2 p. 4 | – | CONFIRMED | |
| A3-107 | 35 | Needs new labels: no, but the class prior | Section 3 p. 4 | "we assume that the class prior π = P (Y = 1) is known" | CONFIRMED | |
| A3-108 | 35 | Statistical guarantee: resampling test; type I error controlled when the positive set is known | abstract p. 1; Section 4 p. 6; Section 5.3.1 p. 9 | "generating artificial labels conforming to the SCAR case"; "in an idealized situation when the set P̂ coincides with the positive set P" | CONFIRMED (Q) | empirically KS and NB AUC also control type I error on all 7 real sets with P estimated (p. 9) |
| A3-109 | 35 | Languages: not applicable | – | – | CONFIRMED | |
| A3-110 | 35 | What remains (our reading) | – | – | CONFIRMED | |
| A3-111 | 12 | tests of that assumption exist (Teisseyre et al.) | abstract p. 1 | as A3-104 | CONFIRMED | |

**S. Liu et al. (2025)** — cells A-01 to A-08 of the 11-15 record were checked in the same PDF (same sha256) and are carried.

| id | line | statement | place | quote | verdict | note |
|---|---|---|---|---|---|---|
| A3-112 | 36 | identity: JASA, doi 10.1080/01621459.2025.2474266 | Crossref (BIB_VERIFY OK) | – | CONFIRMED | read in arXiv v3, as l.39 says |
| A3-113 to A3-119 | 36 | Question; Data and systems; Gold used; Needs new labels; Statistical guarantee; Languages; What remains | as A-02 to A-08 of the 11-15 record | as there | CONFIRMED | |
| A3-120 | 12 | tests of the SCAR assumption exist (S. Liu et al.) | abstract p. 1; Section 6 p. 30 | "the CD assumption is equivalent to the SCAR assumption" | CONFIRMED | = A-01 |

### 2.2 Totals

120 statements (A3-113 to A3-119 counted as seven): 115 CONFIRMED without qualification, 5 CONFIRMED (Q) (A3-24, A3-30, A3-40, A3-77, A3-108), 0 WRONG, 0 NOT STATED, 0 NOT READ. Eight language cells (A3-07, 16, 25, 34, 43, 51, 72 and 91) are CONFIRMED only under the caption change of l.20 (A3-91 also under the changed cell); at HEAD they would be NOT STATED, as A-33 was.

Not covered: the "This paper" row; the 19-page supplementary material of Lu et al. v2 (not in the PDF); the JASA and ECAI versions of record of S. Liu and Teisseyre; R100 of the dated search (needs the investigator's browser). The record must be re-dated at the submission commit (re-run `scripts/term_search.py` and the arXiv API look-ups; preprints may gain versions).
