#!/usr/bin/env python3
"""The one W25 adapter of ruling CC-547a. It serves RELATION (L-545a, query = its pool) and XLING (L-545c, query = the
drawn 3,000). The rule that binds is RULE.md section 3 (289c0a59). This file holds none of it: it imports, unchanged and
sha-checked, the committed scripts/w25/w25.py (d6d12780: decide = per-set rule and union, load, ok_sscd) and through
w25.bm() scripts/c_stage1/build_memory.py (e771b92d: features, near) with scripts/match_openviic.py (c0d9dd30).

    w25_adapt.py decide --code-root R --karpathy dataset_coco.zip --query-list Q --query-images DIR --query-sha SHA256S
                        --kv-feats NPZ --kv-sha HEX (--ut-feats NPZ --ut-sha HEX | --ut-images DIR --ut-sha-list SHA256S)
                        --restval-images-dir DIR --sscd PT --out OUT [--workers N]
    w25_adapt.py names  --karpathy dataset_coco.zip (--split restval | --ids FILE) --out FILE   file paths (val2014/...)
    w25_adapt.py gate   --w25 OUT/w25.json --query-list Q --night-t0 FILE
    w25_adapt.py --selftest --code-root R --sscd PT                                                synthetic images only

Sets: KV (the file the judge binds, by path and sha), every Karpathy "restval" id of dataset_coco.json (features computed
here from the staged images; never written), UT-2,402 (the CC-153 feature file at its sha, or features of its staged,
sha-checked images; N7). Any lost or unreadable image of any set is a FAULT and no record is written. A W25 hit removes
the image from the query pool (L-545a "a hit leaves this pool"); it does not block night_t0. Only an incomplete pass
does: the gate writes night_t0 only for a w25.json with complete=true on this query list.
Outputs (one look; a folder holding w25_decide.json is refused): w25_excluded_ids.txt, w25_decide.json (vsps.w25.v1 as
w25.decide writes it, plus the input shas), and last w25.json = {drawn_sha256, complete, removed, w25_decide_sha256,
rule_sha256, w25_py_sha256}. Counts only on screen.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import zipfile
from pathlib import Path

import numpy as np

PINS = {  # repo path under --code-root -> sha256; checked before any import
    "scripts/w25/w25.py": "d6d127807929c0534e6140d77831b682e3a7202484fa074d56229e0d091316c0",
    "scripts/c_stage1/build_memory.py": "e771b92df9096e286e8d5de207d3adafe49c8e5e59eab276978b0236cc0eeab9",
    "scripts/match_openviic.py": "c0d9dd30e3222ab6542a7e1acfbb9bd3899e4b6db5c896b0adc4d805c1005a8b",
    "manuscript/prereg/2026-10-28_w25_neardup/RULE.md": "289c0a595e0141fa40ad80c62b4f0d0d42970429b5b5900bf5a0f510ca7ec174",
    "scripts/grl/common.py": "bbe7ee61f659b1a7bfc3cab418d83ed779b76187107708fef2d8ab44df0ad23a",
    "scripts/c_en/cen_fetch.py": "e51918e958ad86e832dd34fbf5ed86d2f7fc13cf41b602dfe537afa43af4c673",
    "scripts/c_stage1/decode_icl.py": "fa5a251160d4fd4fb0cd130af33614283863a84e6ed7905f3da81bb6255010db",
    "scripts/lb/decode_hf_vlm.py": "e2de18811e2ffeb61ed72cb2399d41123e9a8f6ccd73a5ec35f778dcbe2f5ac4",
    "scripts/g2b/decode_qwen3vl.py": "8a855ef483c933621776099b6f9de3b60c4fbfaaf706bb40c74e7d84d9dfb5e5",
    "scripts/evaluate.py": "a68d56826d90d8a409493cd6f49007e906c6cb4f5668314edb9b8e7a632e8236",
    "manuscript/prereg/2026-10-27_grl_pilot/ut2402.txt": "3969bfd448de7cf9e5749c40d510e25221fbc6783a4b8961b33ad5a53824ac5c",
}
KARPATHY_SHA = "4cfd70132527b80933105e5829dc9034eaab9573482e2e680abbab6130244817"
KV_SHA = "32e42476ea98995252e72cf3607330b7c904f6c8ef481505764473db631bf057"  # CC-549 R2: tier3.npz = KV-4,224 rows of 9783f7a6
RULE_MD = "manuscript/prereg/2026-10-28_w25_neardup/RULE.md"
OUTS = ("w25_excluded_ids.txt", "w25_decide.json", "w25.json")


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def fault(msg: str):
    raise SystemExit(f"FAULT: {msg}; no record written")


def load_w25(root: Path, pins: dict):
    for rel, want in pins.items():
        if not (root / rel).is_file() or sha_file(root / rel) != want:
            raise SystemExit(f"REFUSED: {rel} differs from its pin {want[:8]}")
    sys.path.insert(0, str(root / "scripts/w25"))
    import w25 as W

    if Path(W.__file__).resolve() != (root / "scripts/w25/w25.py").resolve():
        raise SystemExit("REFUSED: another w25 module was imported")
    return W


def karpathy(p: Path, want: str) -> dict[int, tuple[str, str]]:
    """cocoid -> (Karpathy split, 'filepath/filename')."""
    if sha_file(p) != want:
        raise SystemExit("REFUSED: dataset_coco.zip differs from its pin 4cfd7013")
    imgs = json.loads(zipfile.ZipFile(p).read("dataset_coco.json"))["images"]
    return {im["cocoid"]: (im["split"], f"{im['filepath']}/{im['filename']}") for im in imgs}


def id_list(p: Path) -> list[int]:
    ids = [int(x) for x in p.read_text().split()]
    if len(set(ids)) != len(ids) or not ids:
        fault(f"{p.name} is empty or has a repeated id")
    return ids


def sha_map(p: Path) -> dict[str, str]:
    """sha256sum lines -> {file name: sha}."""
    out = {}
    for line in p.read_text().splitlines():
        h, name = line.split(maxsplit=1)
        out[Path(name.lstrip("*")).name] = h
    return out


def featured(W, ids: list[int], paths: list[Path], sscd: str, workers: int, what: str, shas: dict | None) -> dict:
    """Features of staged images; a lost, unreadable or (if shas) unexpected image is a FAULT."""
    lost = sum(not p.is_file() for p in paths)
    if lost:
        fault(f"{lost} {what} image(s) lost")
    if shas is not None:
        bad = sum(shas.get(p.name) != sha_file(p) for p in paths)
        if bad:
            fault(f"{bad} {what} image(s) missing from or differing from its sha list")
    f = W.bm().features(paths, sscd, workers=workers)
    if f["unreadable"] or not np.isfinite(f["sscd"]).all():
        fault(f"{max(len(f['unreadable']), 1)} {what} image(s) unreadable")
    return {"ids": ids, **f, "unreadable": []}


def loaded(W, p: Path, want: str, what: str) -> dict:
    if sha_file(p) != want:
        raise SystemExit(f"REFUSED: {what} {p.name} differs from its required sha {want[:8]}")
    y = W.load(p)
    if not y["ids"] or y["unreadable"] or not np.isfinite(y["sscd"]).all():
        fault(f"{what} has unreadable rows")
    y["ids"] = [int(i) for i in y["ids"]]
    return y


def decide(a, pins: dict = PINS, karpathy_sha: str = KARPATHY_SHA, ut_ids: list[int] | None = None,
           kv_want: str = KV_SHA) -> dict:
    out = Path(a.out)
    if (out / "w25_decide.json").exists():
        raise SystemExit("REFUSED: w25_decide.json exists (one look)")
    if a.kv_sha != kv_want:
        raise SystemExit(f"REFUSED: --kv-sha is not the bound KV-4,224 file {kv_want[:8]} (CC-549 R2)")
    root = Path(a.code_root)
    W = load_w25(root, pins)
    sscd = W.ok_sscd(Path(a.sscd))
    kp = karpathy(Path(a.karpathy), karpathy_sha)
    path = lambda d, i: Path(d) / Path(kp[i][1]).name  # noqa: E731
    q = id_list(Path(a.query_list))
    if any(i not in kp or kp[i][0] != "train" for i in q):
        fault("a query id is not in Karpathy train")
    qf = featured(W, q, [path(a.query_images, i) for i in q], sscd, a.workers, "query", sha_map(Path(a.query_sha)))
    kv = loaded(W, Path(a.kv_feats), a.kv_sha, "KV feature file")
    want_ut = ut_ids if ut_ids is not None else W.K.ids("ut2402")
    if a.ut_feats:
        ut = loaded(W, Path(a.ut_feats), a.ut_sha, "UT feature file")
        ut_src = {"ut_feats": a.ut_sha}
    else:
        ut = featured(W, want_ut, [path(a.ut_images, i) for i in want_ut], sscd, a.workers, "UT",
                      sha_map(Path(a.ut_sha_list)))
        ut_src = {"ut_sha_list": sha_file(Path(a.ut_sha_list))}
    if sorted(ut["ids"]) != sorted(want_ut):
        raise SystemExit("REFUSED: the UT set is not UT-2,402")
    rv_ids = sorted(i for i, (s, _) in kp.items() if s == "restval")
    rv = featured(W, rv_ids, [path(a.restval_images_dir, i) for i in rv_ids], sscd, a.workers, "restval", None)
    ids, rec = W.decide(qf, {"kv": kv, "restval": rv, "ut2402": ut}, 0, W.bm().near)  # committed rule and union
    rec |= {"schema": "vsps.w25.v1", "rule": "RULE §3 (289c0a59): (C1 byte-identical OR C2 min(pHash,dHash)<=10 AND "
            "SSCD>=0.5, the query's mirrored hashes) OR C3 SSCD>0.75; committed w25.decide on the query list",
            "note": "n_ut, n_excluded, pool_after count the QUERY images (w25.decide's key names); oiv7_lost is unused "
                    "(0): every set has 0 lost images, else FAULT",
            "n_query": len(q), "n_sets": {"kv": len(kv["ids"]), "restval": len(rv_ids), "ut2402": len(ut["ids"])},
            "inputs_sha256": {"query_list": sha_file(Path(a.query_list)), "query_sha_list": sha_file(Path(a.query_sha)),
                              "kv_feats": a.kv_sha, **ut_src, "karpathy_zip": karpathy_sha,
                              "restval_image_shas": hashlib.sha256("\n".join(rv["sha"]).encode()).hexdigest(),
                              "query_image_shas": hashlib.sha256("\n".join(qf["sha"]).encode()).hexdigest(),
                              **{k: v for k, v in pins.items()}, "sscd": W.SSCD_SHA},
            "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "label": "W25 leakage exclusion of L-545a/L-545c: query side only, ids and counts"}
    out.mkdir(parents=True, exist_ok=True)
    tmp = {n: out / f".{n}.tmp" for n in OUTS}
    tmp["w25_excluded_ids.txt"].write_text("".join(f"{i}\n" for i in ids))
    tmp["w25_decide.json"].write_text(json.dumps(rec, indent=1) + "\n")
    w = {"drawn_sha256": sha_file(Path(a.query_list)), "complete": True, "removed": ids,
         "w25_decide_sha256": sha_file(tmp["w25_decide.json"]), "rule_sha256": pins[RULE_MD],
         "w25_py_sha256": pins["scripts/w25/w25.py"]}
    tmp["w25.json"].write_text(json.dumps(w, indent=1) + "\n")
    for n in OUTS:  # w25.json last
        tmp[n].rename(out / n)
    print(json.dumps({"n_query": len(q), "removed": len(ids), "pool_after": rec["pool_after"],
                      "per_set_excluded": {s: c["excluded"] for s, c in rec["counts"].items()}, "n_sets": rec["n_sets"]}))
    return w


def gate(w25: Path, query_list: Path, night_t0: Path, drop: Path, base_drop: Path) -> None:
    """night_t0 only after a complete pass on this query list; hits leave the pool and do not block. RELATION's frozen
    prep removes images only through --drop, so the drop list must be exactly base_drop + removed (CC-549 B03)."""
    if night_t0.exists():
        raise SystemExit("REFUSED: night_t0 exists")
    if not w25.is_file():
        raise SystemExit("REFUSED: no w25.json; the W25 pass is not complete, night_t0 is not started")
    w = json.loads(w25.read_text())
    dec = w25.parent / "w25_decide.json"
    if (w.get("complete") is not True or w.get("drawn_sha256") != sha_file(query_list) or not dec.is_file()
            or w.get("w25_decide_sha256") != sha_file(dec)):
        raise SystemExit("REFUSED: w25.json is not a complete pass on this query list; night_t0 is not started")
    drop_ids, base = set(id_list(drop)), set(id_list(base_drop))
    if not set(w["removed"]) <= drop_ids or drop_ids != base | set(w["removed"]):
        raise SystemExit("REFUSED: the drop list is not the base drop list plus every W25 hit; night_t0 is not started")
    night_t0.write_text(f"{int(time.time())}\n")
    print(json.dumps({"w25_removed": len(w["removed"]), "drop_sha256": sha_file(drop), "night_t0": "written"}))


def names(kpath: Path, split: str | None, ids_file: Path | None, out: Path, karpathy_sha: str = KARPATHY_SHA) -> None:
    kp = karpathy(kpath, karpathy_sha)
    ids = sorted(i for i, (s, _) in kp.items() if s == split) if split else id_list(ids_file)
    out.write_text("".join(f"{kp[i][1]}\n" for i in ids))
    print(json.dumps({"names": len(ids)}))


# ------------------------------------------------------------------------------------------------ selftest
def selftest(root: Path, sscd: Path) -> None:
    import io
    import shutil
    import tempfile
    from types import SimpleNamespace

    from PIL import Image, ImageDraw, ImageEnhance, ImageOps

    def scene(seed: int) -> Image.Image:  # 40 random shapes: distinct seeds stay apart under SSCD and the hashes
        r = np.random.default_rng(seed)
        im = Image.new("RGB", (640, 480), tuple(int(c) for c in r.integers(0, 255, 3)))
        d = ImageDraw.Draw(im)
        for _ in range(40):
            x0, y0 = int(r.integers(0, 600)), int(r.integers(0, 440))
            box = [x0, y0, x0 + int(r.integers(20, 240)), y0 + int(r.integers(20, 200))]
            [d.ellipse, d.rectangle][int(r.integers(0, 2))](box, fill=tuple(int(c) for c in r.integers(0, 255, 3)))
        return im

    def jpg(im: Image.Image, q: int = 90) -> bytes:
        b = io.BytesIO()
        im.save(b, "JPEG", quality=q)
        return b.getvalue()

    t = Path(tempfile.mkdtemp())
    try:
        W = load_w25(root, PINS)
        name = lambda i, folder: f"COCO_{folder}_{i:012d}.jpg"  # noqa: E731
        kp = [{"cocoid": i, "split": "train", "filepath": "train2014", "filename": name(i, "train2014")}
              for i in (1, 2, 3, 4, 21, 22, 23, 24, 31, 32, 33, 34)]
        kp += [{"cocoid": i, "split": "restval", "filepath": "val2014", "filename": name(i, "val2014")}
               for i in range(11, 17)]
        kp += [{"cocoid": 99, "split": "test", "filepath": "val2014", "filename": name(99, "val2014")}]
        zp = t / "dataset_coco.zip"
        with zipfile.ZipFile(zp, "w") as z:
            z.writestr("dataset_coco.json", json.dumps({"images": kp}))
        dirs = {k: t / k for k in ("q", "rv", "ut", "kv")}
        for d in dirs.values():
            d.mkdir()
        kvb = {i: jpg(scene(100 + i)) for i in (31, 32, 33, 34)}
        for i, b in kvb.items():
            (dirs["kv"] / name(i, "train2014")).write_bytes(b)
        for i in range(11, 17):
            (dirs["rv"] / name(i, "val2014")).write_bytes(jpg(scene(200 + i)))
        for i in (21, 22, 23, 24):
            (dirs["ut"] / name(i, "train2014")).write_bytes(jpg(scene(300 + i)))
        # query: 1 = exact byte copy of KV 32 (C1); 2 = mirror of restval 14 (C2 by mirrored hashes);
        # 3 = cropped, desaturated UT 23 (C3 only: SSCD > 0.75, hashes far); 4 = unrelated (kept)
        (dirs["q"] / name(1, "train2014")).write_bytes(kvb[32])
        (dirs["q"] / name(2, "train2014")).write_bytes(jpg(ImageOps.mirror(scene(214))))
        (dirs["q"] / name(3, "train2014")).write_bytes(
            jpg(ImageEnhance.Color(scene(323).crop((160, 120, 640, 480))).enhance(0.6), 80))
        (dirs["q"] / name(4, "train2014")).write_bytes(jpg(scene(77)))
        ql = t / "query.txt"
        ql.write_text("3\n1\n4\n2\n")  # unsorted, as drawn.txt is: a row/id misalignment changes `removed`

        def sums(d: Path) -> Path:
            p = t / f"{d.name}.sha256"
            p.write_text("".join(f"{sha_file(f)}  {d.name}/{f.name}\n" for f in sorted(d.iterdir())))
            return p

        qs, us = sums(dirs["q"]), sums(dirs["ut"])
        kvf = W.bm().features(sorted(dirs["kv"].iterdir()), W.ok_sscd(sscd), workers=1)
        kvp = t / "kv.npz"
        W.save(kvp, [31, 32, 33, 34], kvf)
        kv_sha = sha_file(kvp)
        utp = t / "ut.npz"
        W.save(utp, [21, 22, 23, 24], W.bm().features(sorted(dirs["ut"].iterdir()), W.ok_sscd(sscd), workers=1))

        def args(out: str, **kw) -> SimpleNamespace:
            base = dict(code_root=str(root), karpathy=str(zp), query_list=str(ql), query_images=str(dirs["q"]),
                        query_sha=str(qs), kv_feats=str(kvp), kv_sha=kv_sha, ut_feats=None, ut_sha=None,
                        ut_images=str(dirs["ut"]), ut_sha_list=str(us), restval_images_dir=str(dirs["rv"]),
                        sscd=str(sscd), out=str(t / out), workers=1)
            return SimpleNamespace(**(base | kw))

        run = lambda a: decide(a, karpathy_sha=sha_file(zp), ut_ids=[21, 22, 23, 24], kv_want=kv_sha)  # noqa: E731

        def refused(a, word: str, what: str) -> None:
            try:
                run(a)
            except SystemExit as e:
                assert word in str(e), (what, str(e))
                assert not any((Path(a.out) / n).exists() for n in OUTS), f"{what}: a record was written"
                return
            raise AssertionError(f"{what}: not refused")

        # 1. the pass: exact, mirrored and C3-only copies removed, the unrelated image kept
        w = run(args("o1"))
        rec = json.loads((t / "o1/w25_decide.json").read_text())
        c = rec["counts"]
        assert w["removed"] == [1, 2, 3] and rec["pool_after"] == 1 and rec["n_excluded"] == 3, (w, rec)
        assert (c["kv"]["C1_C2_registered"], c["restval"]["C1_C2_registered"]) == (1, 1), c
        assert c["ut2402"]["C1_C2_registered"] == 0 and c["ut2402"]["C3_sscd_0.75"] == 1 == c["ut2402"]["excluded"], c
        assert rec["n_sets"] == {"kv": 4, "restval": 6, "ut2402": 4} and rec["schema"] == "vsps.w25.v1", rec
        assert (t / "o1/w25_excluded_ids.txt").read_text() == "1\n2\n3\n"
        assert set(w) == {"drawn_sha256", "complete", "removed", "w25_decide_sha256", "rule_sha256", "w25_py_sha256"}
        assert w["drawn_sha256"] == sha_file(ql) and w["complete"] is True
        assert w["w25_decide_sha256"] == sha_file(t / "o1/w25_decide.json") and w["rule_sha256"] == PINS[RULE_MD]
        assert w["w25_py_sha256"] == PINS["scripts/w25/w25.py"] == rec["inputs_sha256"]["scripts/w25/w25.py"]
        assert json.loads((t / "o1/w25.json").read_text()) == w
        # 2. one look: a second run into the same folder is refused and changes nothing
        before = {n: sha_file(t / "o1" / n) for n in OUTS}
        try:
            run(args("o1"))
        except SystemExit as e:
            assert "one look" in str(e)
        else:
            raise AssertionError("second run not refused")
        assert before == {n: sha_file(t / "o1" / n) for n in OUTS}
        # 3. the UT set from the feature file at its sha gives the same removal
        assert run(args("o2", ut_feats=str(utp), ut_sha=sha_file(utp), ut_images=None))["removed"] == [1, 2, 3]
        refused(args("o3", ut_feats=str(utp), ut_sha="0" * 64, ut_images=None), "REFUSED", "UT feature sha")
        # 4. FAULTs: unreadable and lost images of each kind, no record
        bad = dirs["rv"] / name(13, "val2014")
        keep = bad.read_bytes()
        bad.write_bytes(b"\xff\xd8 not a jpeg")
        refused(args("o4"), "FAULT", "unreadable restval")
        bad.unlink()
        refused(args("o5"), "FAULT", "lost restval")
        bad.write_bytes(keep)
        qbad = dirs["q"] / name(4, "train2014")
        qkeep = qbad.read_bytes()
        qbad.write_bytes(b"\xff\xd8 not a jpeg")
        refused(args("o6", query_sha=str(sums(dirs["q"]))), "FAULT", "unreadable query")
        qbad.write_bytes(qkeep)
        sums(dirs["q"])
        ubad = dirs["ut"] / name(22, "train2014")
        ukeep = ubad.read_bytes()
        ubad.unlink()
        refused(args("o7"), "FAULT", "lost UT")
        ubad.write_bytes(jpg(scene(399)))
        refused(args("o7b"), "FAULT", "UT image differs from its sha list")
        ubad.write_bytes(ukeep)
        try:
            decide(args("o14"), karpathy_sha=sha_file(zp), ut_ids=[21, 22, 23, 24])
        except SystemExit as e:
            assert "CC-549" in str(e) and not (t / "o14").exists(), str(e)
        else:
            raise AssertionError("a KV file other than the bound one was accepted")
        names(zp, "restval", None, t / "rv_names.txt", sha_file(zp))
        assert (t / "rv_names.txt").read_text().splitlines() == [f"val2014/{name(i, 'val2014')}" for i in range(11, 17)]
        # 5. sha and set refusals
        qbad.write_bytes(jpg(scene(78)))
        refused(args("o8"), "FAULT", "query image differs from its sha list")
        qbad.write_bytes(qkeep)
        refused(args("o9", kv_sha="0" * 64), "REFUSED", "KV sha")
        try:
            decide(args("o10", ut_feats=str(utp), ut_sha=sha_file(utp), ut_images=None), karpathy_sha=sha_file(zp),
                   ut_ids=[21, 22, 23], kv_want=kv_sha)
        except SystemExit as e:
            assert "UT-2,402" in str(e) and not (t / "o10/w25.json").exists()
        else:
            raise AssertionError("a UT set other than the expected ids was accepted")
        ql2 = t / "query_test.txt"
        ql2.write_text("1\n99\n")
        (dirs["q"] / name(99, "val2014")).write_bytes(jpg(scene(99)))  # present and sha-listed: only the split refuses
        refused(args("o11", query_list=str(ql2), query_sha=str(sums(dirs["q"]))), "Karpathy train",
                "query id outside Karpathy train")
        (dirs["q"] / name(99, "val2014")).unlink()
        sums(dirs["q"])
        kvu = t / "kv_unreadable.npz"
        W.save(kvu, [31, 32, 33, 34], kvf | {"unreadable": [2]})
        try:
            decide(args("o13", kv_feats=str(kvu), kv_sha=sha_file(kvu)), karpathy_sha=sha_file(zp),
                   ut_ids=[21, 22, 23, 24], kv_want=sha_file(kvu))
        except SystemExit as e:
            assert "FAULT" in str(e) and not (t / "o13").exists(), str(e)
        else:
            raise AssertionError("a KV feature file with an unreadable row was accepted")
        try:
            decide(args("o12"), karpathy_sha="0" * 64, ut_ids=[21, 22, 23, 24], kv_want=kv_sha)
        except SystemExit as e:
            assert "4cfd7013" in str(e)
        else:
            raise AssertionError("an unpinned dataset_coco.zip was accepted")
        # 6. pins: a changed w25.py is refused before any import
        r2 = t / "root2"
        for rel in PINS:
            (r2 / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / rel, r2 / rel)  # writable copy (the source tree is 444)
        with open(r2 / "scripts/w25/w25.py", "a") as fh:
            fh.write("\n# changed\n")
        try:
            load_w25(r2, PINS)
        except SystemExit as e:
            assert "w25.py differs" in str(e)
        else:
            raise AssertionError("a changed w25.py was accepted")
        shutil.copyfile(root / "scripts/w25/w25.py", r2 / "scripts/w25/w25.py")
        with open(r2 / "scripts/grl/common.py", "a") as fh:
            fh.write("\n# changed\n")
        try:
            load_w25(r2, PINS)
        except SystemExit as e:
            assert "common.py differs" in str(e)
        else:
            raise AssertionError("a changed common.py was accepted")
        # 7. gate: complete pass with hits -> night_t0; no record, incomplete, other list, edited decide -> refused
        t0 = t / "night_t0"
        bp, dp, dshort, dextra = (t / f"{n}.txt" for n in ("base_drop", "drop", "drop_short", "drop_extra"))
        bp.write_text("77\n")
        dp.write_text("1\n2\n3\n77\n")
        dshort.write_text("1\n2\n77\n")
        dextra.write_text("1\n2\n3\n77\n88\n")
        try:
            gate(t / "o1/w25.json", ql, t0, dshort, bp)
        except SystemExit as e:
            assert "drop list" in str(e) and not t0.exists(), str(e)
        else:
            raise AssertionError("gate passed with a W25 hit missing from the drop list")
        try:
            gate(t / "o1/w25.json", ql, t0, dextra, bp)
        except SystemExit as e:
            assert "drop list" in str(e) and not t0.exists(), str(e)
        else:
            raise AssertionError("gate passed with a drop list that is not base + hits")
        for wpath, ql_, what in ((t / "o4/w25.json", ql, "no record"), (t / "o1/w25.json", ql2, "other query list")):
            try:
                gate(wpath, ql_, t0, dp, bp)
            except SystemExit as e:
                assert "REFUSED" in str(e) and not t0.exists(), what
            else:
                raise AssertionError(f"gate passed: {what}")
        inc = t / "inc"
        inc.mkdir()
        shutil.copy(t / "o1/w25_decide.json", inc)
        (inc / "w25.json").write_text(json.dumps(w | {"complete": False}))
        try:
            gate(inc / "w25.json", ql, t0, dp, bp)
        except SystemExit as e:
            assert "REFUSED" in str(e) and not t0.exists()
        else:
            raise AssertionError("gate passed an incomplete record")
        (inc / "w25.json").write_text(json.dumps(w))
        (inc / "w25_decide.json").write_text("{}\n")
        try:
            gate(inc / "w25.json", ql, t0, dp, bp)
        except SystemExit as e:
            assert "REFUSED" in str(e) and not t0.exists()
        else:
            raise AssertionError("gate passed with a w25_decide.json other than the recorded one")
        gate(t / "o1/w25.json", ql, t0, dp, bp)  # 3 hits, all in the drop list: night_t0 starts
        assert t0.read_text().strip().isdigit()
        try:
            gate(t / "o1/w25.json", ql, t0, dp, bp)
        except SystemExit as e:
            assert "night_t0 exists" in str(e)
        else:
            raise AssertionError("second gate passed")
    finally:
        shutil.rmtree(t, ignore_errors=True)
    print("w25_adapt selftest ok")


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--selftest"]:
        ap = argparse.ArgumentParser()
        ap.add_argument("--selftest", action="store_true")
        ap.add_argument("--code-root", required=True)
        ap.add_argument("--sscd", required=True)
        a = ap.parse_args(argv)
        return selftest(Path(a.code_root), Path(a.sscd))
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    d = sp.add_parser("decide")
    for k in ("--code-root", "--karpathy", "--query-list", "--query-images", "--query-sha", "--kv-feats", "--kv-sha",
              "--restval-images-dir", "--sscd", "--out"):
        d.add_argument(k, required=True)
    u = d.add_mutually_exclusive_group(required=True)
    u.add_argument("--ut-feats")
    u.add_argument("--ut-images")
    d.add_argument("--ut-sha", help="required sha256 of --ut-feats")
    d.add_argument("--ut-sha-list", help="sha256sum list of --ut-images")
    d.add_argument("--workers", type=int, default=4)
    n = sp.add_parser("names")
    n.add_argument("--karpathy", required=True)
    n.add_argument("--out", required=True)
    g1 = n.add_mutually_exclusive_group(required=True)
    g1.add_argument("--split")
    g1.add_argument("--ids")
    g = sp.add_parser("gate")
    for k in ("--w25", "--query-list", "--night-t0", "--drop", "--base-drop"):
        g.add_argument(k, required=True)
    a = ap.parse_args(argv)
    if a.cmd == "decide":
        if (a.ut_feats and not a.ut_sha) or (a.ut_images and not a.ut_sha_list):
            ap.error("--ut-feats needs --ut-sha; --ut-images needs --ut-sha-list")
        decide(a)
    elif a.cmd == "names":
        names(Path(a.karpathy), a.split, Path(a.ids) if a.ids else None, Path(a.out))
    else:
        gate(Path(a.w25), Path(a.query_list), Path(a.night_t0), Path(a.drop), Path(a.base_drop))


if __name__ == "__main__":
    main()
