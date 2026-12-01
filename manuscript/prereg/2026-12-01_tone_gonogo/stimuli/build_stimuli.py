"""Laptop step: the go/no-go stimulus set from the v5 rendered stimuli (REG_GONOGO.md section 3).
Selects the MANIFEST rows arm VI, canvas 532, phase 0, h in {8, 10, 12} (3 fonts x 72 families x 6 tones = 3,888),
checks that the re-rendered part rows equal the v5 MANIFEST rows byte for byte, that every PNG's array sha equals the
row's array_sha256, that the bottom 28 px (two patch rows, the regroup fill rows) are white (255), writes
manifest_gonogo.tsv, copies the PNGs to png/ and packs a deterministic tar. Fails closed on any difference.
python3 -I -B build_stimuli.py <v5 MANIFEST.tsv> <build dir> <out dir>"""
import hashlib
import io
import os
import sys
import tarfile

import numpy as np
from PIL import Image

SIZES, N_EXPECTED, FILL_PX = {"8", "10", "12"}, 3888, 28


def main(manifest, build, out):
    lines = open(manifest, encoding="utf-8").read().splitlines()
    hdr = [l for l in lines if l.startswith("#")]
    cols = lines[len(hdr)].split("\t")
    ix = {c: i for i, c in enumerate(cols)}
    rows = [l for l in lines[len(hdr) + 1:] if l]
    sel = [l for l in rows if (lambda f: f[ix["arm"]] == "VI" and f[ix["canvas"]] == "532" and f[ix["phase"]] == "0"
                               and f[ix["h"]] in SIZES)(l.split("\t"))]
    assert len(sel) == N_EXPECTED, len(sel)
    part_rows = set()
    for fn in ("NotoSans", "NotoSerif", "DejaVuSans"):
        part_rows |= set(open(os.path.join(build, "parts", f"VI_Q7_{fn}.tsv"), encoding="utf-8").read().splitlines())
    missing = [l for l in sel if l not in part_rows]
    assert not missing, f"re-rendered rows differ from the v5 MANIFEST: {len(missing)}"
    os.makedirs(os.path.join(out, "png"), exist_ok=True)
    for l in sel:
        f = l.split("\t")
        name = hashlib.sha256(f[0].encode()).hexdigest()[:24] + ".png"
        raw = open(os.path.join(build, "img", name), "rb").read()
        a = np.array(Image.open(io.BytesIO(raw)))
        assert a.shape == (532, 532) and a.dtype == np.uint8, (name, a.shape)
        assert hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest() == f[ix["array_sha256"]], name
        assert (a[-FILL_PX:] == 255).all(), f"bottom fill rows not white: {f[0]}"
        open(os.path.join(out, "png", name), "wb").write(raw)
    with open(os.path.join(out, "manifest_gonogo.tsv"), "w", encoding="utf-8") as fh:
        fh.write("#source\tv5 MANIFEST.tsv sha256\t" + hashlib.sha256(open(manifest, "rb").read()).hexdigest() + "\n")
        fh.write("\t".join(cols) + "\tpng\n")
        for l in sel:
            fh.write(l + "\t" + hashlib.sha256(l.split("\t")[0].encode()).hexdigest()[:24] + ".png\n")
    tar_path = os.path.join(out, "stimuli_gonogo.tar")
    with tarfile.open(tar_path, "w", format=tarfile.GNU_FORMAT) as t:
        for name in sorted(os.listdir(os.path.join(out, "png"))):
            ti = t.gettarinfo(os.path.join(out, "png", name), arcname="png/" + name)
            ti.mtime, ti.uid, ti.gid, ti.uname, ti.gname, ti.mode = 0, 0, 0, "", "", 0o444
            with open(os.path.join(out, "png", name), "rb") as fh:
                t.addfile(ti, fh)
    print("selected", len(sel), "images; all array shas equal; bottom fill rows white; tar",
          hashlib.sha256(open(tar_path, "rb").read()).hexdigest())


if __name__ == "__main__":
    main(*sys.argv[1:4])
