# G1 item 3: re-read of the Aya Vision technical report, sections 2.1-2.4 (UML step A3b)

- Source: arXiv 2505.08751, version v1 (the only version; submitted 2025-05-13T17:03:48Z per the abs page).
- URLs read (network, read-only, no login): https://arxiv.org/html/2505.08751 and https://arxiv.org/abs/2505.08751.
- Retrieved: 2026-12-02, between 16:24:21Z and 16:38:42Z (the nearest `date -u` readings before and after the read).
- Read by a web reader for the G1 builder; quotes below are verbatim from the page text (citations and footnote marks
  left out). The HTML page was truncated at about 40,000 characters; sections 2.1-2.4 lie inside the verbatim part.

| PREREG Section 11 claim | Report text | Verdict |
|---|---|---|
| §2.1: "We constructed our dataset on well-established open-source resources, including Cauldron … and PixMo" | §2.1 (Data Collection): "We constructed our dataset on well-established open-source resources, including Cauldron" … "and PixMo" | holds verbatim |
| §2.2: "Much of the data originates from a narrow set of sources such as MS-COCO …, Visual Genome …, and Open Images …", which were recaptioned | §2.2 (Distillation-based Recaptioning): "Much of the data originates from a narrow set of sources such as MS-COCO" … "Visual Genome" … "Open Images" … "leading to repetitive content and reduced variation in captions for similar images"; recaptioning: "we generate synthetic alternatives to the original completions"; "These prompt strategies are adapted to rewrite captions based on the ground-truth" | holds verbatim |
| §2.4: the English data was machine-translated into 22 languages, Vietnamese among them | §2.4 (Hybrid Translation Pipeline for Multilingual Instruction Data): "we translate our re-annotated English dataset" … "into the following 22 languages"; the list ends "Turkish, Ukrainian, and Vietnamese"; also "we do not translate the full English dataset into all 22 languages" (NLLB-3.3B, then LLM post-editing) | holds, with one precision: the translated data is the re-annotated English dataset, and not all of it is translated into every language |

**Consequence for sentence L (PREREG Section 12).** L says: "Aya-Vision-8B's report names recaptioned MS-COCO and Open
Images data, machine-translated into Vietnamese, among its training sources; whether these images were included is
unknown." Every element is supported: the sources are named (§2.2), they were recaptioned (§2.2), and the
re-annotated data was machine-translated into Vietnamese (§2.4). L does not claim that the whole dataset was
translated. Recommendation to the G1 judge: L stands as written (no rewrite). The registration JSON's `exposure`
block states the §2.4 precision ("in part").
