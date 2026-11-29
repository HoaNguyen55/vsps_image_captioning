"""Mutation check: each mutant edits a COPY of the package (never the package itself); the copy's test_tone.py must
fail on every one.

    TONE_STAGE=... VSPS_REPO=... HF_HUB_OFFLINE=1 python -I -B tone/mutants.py
exit 0 iff every mutation site exists exactly once and every mutant is killed."""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent

MUTANTS = [
    # core.py (C01-C03, C09, C10, C12, C19, C20)
    ("M00 margin CI lo ignored", "core.py", 'return 100 * s["net"] >= s["n"] and s["lo_pts"] > 0', 'return 100 * s["net"] >= s["n"] and True'),
    ("M01 margin net strict >", "core.py", 'return 100 * s["net"] >= s["n"] and s["lo_pts"] > 0', 'return 100 * s["net"] > s["n"] and s["lo_pts"] > 0'),
    ("M02 margin broken strict <", "core.py", 'and 200 * s["broken"] <= s["right0"]\n\n\ndef passes_floor', 'and 200 * s["broken"] < s["right0"]\n\n\ndef passes_floor'),
    ("M03 margin CI lo >= 0", "core.py", 'return 100 * s["net"] >= s["n"] and s["lo_pts"] > 0', 'return 100 * s["net"] >= s["n"] and s["lo_pts"] >= 0'),
    ("M04 floor strict >", "core.py", "return 5 * n_right >= n", "return 5 * n_right > n"),
    ("M05 eligible all syllables", "core.py", "return any(v for *_x, v in legal_sets(l1a, l1b, a))", "return all(v for *_x, v in legal_sets(l1a, l1b, a))"),
    ("M06 lock ignores non-unique forms", "core.py", "if len({key(s) for s in hit}) != 1:", "if not hit:"),
    ("M07 lock skips the skeleton test", "core.py", "hit = [s for s in spans if tuple(l1a.sig(x)[0] for x in s) == ka]", "hit = [s for s in spans]"),
    ("M08 lock last occurrence", "core.py", 'return " ".join(hit[0])', 'return " ".join(hit[-1])'),
    ("M09 (d1') strict <", "core.py", 'out["fires"] = out["evaluable"] and 4 * dh <= 5 * df', 'out["fires"] = out["evaluable"] and 4 * dh < 5 * df'),
    ("M10 evaluable on lo >= 0", "core.py", 'out["evaluable"] = bool(lo > 0) and df > 0', 'out["evaluable"] = bool(lo >= 0) and df > 0'),
    ("M11 base-right in full only", "core.py", 'brb = [q for q in pop if cf[q] != "base" and ch[q] != "base"]', 'brb = [q for q in pop if cf[q] != "base"]'),
    ("M12 KILL-F on 1 evaluable", "core.py", "    if len(ev) < 2:\n        return \"NEEDS_PI\"", "    if len(ev) < 1:\n        return \"NEEDS_PI\""),
    ("M13 KILL-F on any", "core.py", 'return "KILL_F" if all(r["fires"] for r in ev) else "NO_KILL"', 'return "KILL_F" if any(r["fires"] for r in ev) else "NO_KILL"'),
    ("M14 DF4 without the skeleton test", "core.py", '"DF4": int(not allsame and one_skel)', '"DF4": int(not allsame)'),
    ("M15 vote ties to the last", "core.py", "win = p00 if p00 in top else (top[0] if len(top) == 1 else p00)", "win = top[-1]"),
    ("M16 V-lock off", "core.py", "if tuple(x[0] for x in win) != tuple(x[0] for x in p00):", "if False:"),
    ("M17 border bottom edge ignored", "core.py", "return x2 <= resized_hw[1] - border_px and y2 <= resized_hw[0] - border_px", "return x2 <= resized_hw[1] - border_px"),
    ("M18 P-FREQ tie not kept", "core.py", "return top[0] if len(top) == 1 else None", "return top[0]"),
    ("M19 P-FREQ whole answer skipped", "core.py", "    if hit:\n        choice = _top(hit)", "    if False:\n        choice = _top(hit)"),
    ("M20 A(S) unsmoothed", "core.py", "(c[t] + 1) / (sum(c.values()) + len(tones))", "c[t] / sum(c.values())"),
    ("M21 R_A inverted", "core.py", "return (sum(top) / len(top)) / (sum(bot) / len(bot))", "return (sum(bot) / len(bot)) / (sum(top) / len(top))"),
    ("M22 band minimum 299", "core.py", "MIN_BAND = 300", "MIN_BAND = 299"),
    ("M23 M-1 hold at +3", "core.py", 'out["holds"] = (any(b["diff_pts"] >= 5 and', 'out["holds"] = (any(b["diff_pts"] >= 3 and'),
    ("M24 M-1 K1 at +5", "core.py", 'out["K1"] = bool(read) and all(b["diff_pts"] < 2 for b in read)', 'out["K1"] = bool(read) and all(b["diff_pts"] < 5 for b in read)'),
    ("M25 M-1 inverted U dropped", "core.py", "                    and last[\"diff_pts\"] < 2)", "                    )"),
    ("M26 T-F4 strict >", "core.py", "5 * fix_ge * n_lt >= 4 * fix_lt * n_ge", "5 * fix_ge * n_lt > 4 * fix_lt * n_ge"),
    ("M27 dose bins exclusive below", "core.py", "r = [x for x in items if x[0] >= lo and (hi is None or x[0] < hi)]", "r = [x for x in items if x[0] > lo and (hi is None or x[0] <= hi)]"),
    ("M28 ceiling ignores eligibility", "core.py", 'c0[q] == "diac" and q in elig and q in down', 'c0[q] == "diac" and q in down'),
    ("M29 broken counts F0-wrong items", "core.py", 'broken = sum(c0[q] == "correct" and cx[q] != "correct" for q in ids)', 'broken = sum(cx[q] != "correct" for q in ids)'),
    ("M30 M-2 selectivity dropped", "core.py", "return a_probe - a_prior >= 10 and selectivity >= 10", "return a_probe - a_prior >= 10"),
    # geom.py (C04, C05, C08, C17)
    ("G01 padding 20%", "geom.py", "PAD_V, PAD_H = 0.25, 0.10", "PAD_V, PAD_H = 0.20, 0.10"),
    ("G02 min box 55 px", "geom.py", "MIN_BOX_PX, S_MAX = 56, 4", "MIN_BOX_PX, S_MAX = 55, 4"),
    ("G03 s max 5", "geom.py", "MIN_BOX_PX, S_MAX = 56, 4", "MIN_BOX_PX, S_MAX = 56, 5"),
    ("G04 information cut 0.8", "geom.py", "INFO_CUT = (3, 5)", "INFO_CUT = (4, 5)"),
    ("G05 half target off by one", "geom.py", "return round(th / 2), round(tw / 2)", "return th // 2 + 1, tw // 2"),
    ("G06 information factor ignores native size", "geom.py", "INFO_CUT[1] * min(n, x) <= INFO_CUT[0] * min(n, t)", "INFO_CUT[1] * x <= INFO_CUT[0] * t"),
    ("G07 LOC axes swapped", "geom.py", 'sy, sx = (h / resized_hw[0], w / resized_hw[1]) if convention == "abs_resized"', 'sy, sx = (w / resized_hw[1], h / resized_hw[0]) if convention == "abs_resized"'),
    ("G08 two boxes under rule none kept", "geom.py", 'if not bx or (len(bx) > 1 and multi == "none"):', "if not bx:"),
    ("G09 zero-area box kept", "geom.py", "    if x2 - x1 <= 0 or y2 - y1 <= 0:\n        return None\n    return x1, y1, x2, y2", "    return x1, y1, x2, y2"),
    ("G10 scale on width", "geom.py", "if r is not None and box_h * r[0] >= MIN_BOX_PX * ch:", "if r is not None and box_h * r[1] >= MIN_BOX_PX * ch:"),
    ("G11 scale starts above 1", "geom.py", "for hh in range(ch, S_MAX * ch + 1):", "for hh in range(ch + 1, S_MAX * ch + 1):"),
    ("G12 phase factor inverted", "geom.py", "return round(dx * hw[1] / resized_hw[1]), round(dy * hw[0] / resized_hw[0])", "return round(dx * resized_hw[1] / hw[1]), round(dy * resized_hw[0] / hw[0])"),
    ("G13 phase padded on the wrong side", "geom.py", "pad = ((py, 0), (px, 0))", "pad = ((0, py), (0, px))"),
    ("G14 O-09 pilot rule off (a side below the factor reaches the processor)", "geom.py", "    if h < factor or w < factor:\n        raise ValueError", "    if False:\n        raise ValueError"),
    ("G15 degenerate crop kept", "geom.py", "return (l, t, r, b) if r > l and b > t else None", "return (l, t, r, b)"),
    ("G16 J0 compares the processor with the pilot rule", "jobs.py", "rule = geom.resized_fn(model, cfg or None, pilot=False)", "rule = geom.resized_fn(model, cfg or None)"),
    ("G17 smart_resize keeps 4.51.3's side minimum", "geom.py", "    if max(h, w) / min(h, w) > 200:", "    if h < factor or w < factor or max(h, w) / min(h, w) > 200:"),
    ("G18 pilot rule ignores the loaded factor", "geom.py", "    if h < factor or w < factor:\n        raise ValueError(f\"pilot rule", "    if h < 28 or w < 28:\n        raise ValueError(f\"pilot rule"),
    # plan.py (C14, C15, C16, C18)
    ("P01 KILL-1 ignores NOT_ASSESSABLE", "plan.py", "if len(meet) + len(na) < 2:", "if len(meet) < 2:"),
    ("P02 H1 eraser strict >", "plan.py", '>= 4 * h1["v1_on_h1"]["net"]:', '> 4 * h1["v1_on_h1"]["net"]:'),
    ("P03 P-FREQ eraser on 1", "plan.py", '>= 4 * inp["v1"][b]["net"] for b in meet) >= 2:', '>= 4 * inp["v1"][b]["net"] for b in meet) >= 1:'),
    ("P04 PIVOT on lo < 0", "plan.py", 'if sum(inp["bocr_diff"][b][0] <= 0 for b in assessed) >= 2:', 'if sum(inp["bocr_diff"][b][0] < 0 for b in assessed) >= 2:'),
    ("P05 KILL-F NEEDS_PI allows GO", "plan.py", '    if inp["kill_f"] != "NO_KILL":\n        why.append', '    if False:\n        why.append'),
    ("P06 I8 labelled Qwen backbone", "plan.py", "QWEN_BACKBONES = (Q7, Q3)", "QWEN_BACKBONES = (Q7, Q3, I8)"),
    ("P07 K4 >=", "plan.py", 'if 200 * inp["f0"]["count"] > inp["f0"]["n"]:', 'if 200 * inp["f0"]["count"] >= inp["f0"]["n"]:'),
    ("P08 K1 strict >", "plan.py", 'if 5 * inp["f28"] >= 4 * inp["f7"]:', 'if 5 * inp["f28"] > 4 * inp["f7"]:'),
    ("P09 K3 at +0.2", "plan.py", '    if 1000 * v["net"] < 3 * v["n"] or 200 * v["broken"] > v["right0"]:', '    if 1000 * v["net"] < 2 * v["n"] or 200 * v["broken"] > v["right0"]:'),
    ("P10 DF4 ratio 2x", "plan.py", 'd["lt1"][0] * d["ge2"][1] >= 3 * d["ge2"][0] * d["lt1"][1]', 'd["lt1"][0] * d["ge2"][1] >= 2 * d["ge2"][0] * d["lt1"][1]'),
    ("P11 ratio CI <= 0.8", "plan.py", 'inp["f_ratio_hi"] < 0.8', 'inp["f_ratio_hi"] <= 0.8'),
    ("P12 R_A cut 1.2", "plan.py", "if ra is not None and ra < 1.3:", "if ra is not None and ra < 1.2:"),
    ("P13 draw unsorted", "plan.py", "return sorted(int(x) for x in np.random.default_rng(seed).choice(n, k, replace=False))", "return [int(x) for x in np.random.default_rng(seed).choice(n, k, replace=False)]"),
    ("P14 R00 may draw the short slice", "plan.py", "full = [s for s in slices(ids, batch) if len(s) == batch]", "full = slices(ids, batch)"),
    ("P15 determinism tolerates 1", "plan.py", 'return {"n": len(ids), "differ": len(diff), "pass": not diff}', 'return {"n": len(ids), "differ": len(diff), "pass": len(diff) <= 1}'),
    ("P16 drop order skips the J6 cut", "plan.py", '        c["J6"] = j6_half\n', '        c["J6"] = counts["J6"]\n'),
    ("P17 J4p on the passing backbone", "plan.py", 'jobs += ["J4p_" + Q7] if not det[Q7]["pass"] else []', 'jobs += ["J4p_" + Q7] if det[Q7]["pass"] else []'),
    ("P18 slots not detected", "plan.py", 'SLOT = re.compile(r"^<slot")', 'SLOT = re.compile(r"^<slotX")'),
    ("P19 G4 with any one hash", "plan.py", 'all(re.fullmatch(r"[0-9a-f]{64}", str(v or ""))', 'any(re.fullmatch(r"[0-9a-f]{64}", str(v or ""))'),
    ("P20 J3 cap 0.45", "plan.py", '"J3": 0.3,', '"J3": 0.45,'),
    ("P21 MP K1 ignored", "plan.py", '    if m1.get("K1"):\n        return {"outcome": "KILL"', '    if False:\n        return {"outcome": "KILL"'),
    ("P22 eraser NOT_ASSESSABLE allows GO", "plan.py", '    if h1_na:\n        why.append("H1 eraser not assessable")', '    if False:\n        why.append("H1 eraser not assessable")'),
    # mask.py (C07)
    ("K01 a member never completes", "mask.py", '            if alt == p:\n                nxt.add((i + 1, b""))', '            if alt == p:\n                nxt.add((i, p))'),
    ("K02 no token allowed", "mask.py", "                out.extend(child.get(None, ()))", "                pass"),
    ("K03 EOS always allowed", "mask.py", "+ (sorted(self.eos) if accepting(segs, st) else [])", "+ sorted(self.eos)"),
    ("K04 variants dropped from L(a)", "mask.py", "out.append([m.group().encode()] + [unicodedata.normalize(\"NFC\", v).encode() for v in l1b.variants(m.group())])", "out.append([m.group().encode()])"),
    ("K05 special tokens kept", "mask.py", "if i in special or t is None or", "if t is None or"),
    # mp.py (C11)
    ("X01 cells floor end", "mp.py", "c2, r2 = min(gw, math.ceil(x2 / cell)), min(gh, math.ceil(y2 / cell))", "c2, r2 = min(gw, math.floor(x2 / cell)), min(gh, math.floor(y2 / cell))"),
    ("X02 pooling order", "mp.py", "return np.concatenate([t.mean(0), t.max(0)])", "return np.concatenate([t.max(0), t.mean(0)])"),
    ("X03 folds not grouped", "mp.py", "    return [f[x] for x in groups]", "    return [i % k for i, x in enumerate(groups)]"),
    ("X04 control across classes", "mp.py", "            out[i] = y[idx[j]]", "            out[i] = y[j]"),
    ("X05 tau at 90%", "mp.py", "PRECISION = (19, 20)", "PRECISION = (18, 20)"),
    ("X06 override ignores tau", "mp.py", "if posterior[best] < t or", "if posterior[best] < 0 or"),
    ("X07 split not proportional", "mp.py", "out.append((x1 + (x2 - x1) * acc / tot, y1, x1 + (x2 - x1) * (acc + k) / tot, y2))", "out.append((x1 + (x2 - x1) * acc / (tot + 1), y1, x1 + (x2 - x1) * (acc + k) / tot, y2))"),
    # jobs.py (C06, C13) and read.py
    ("J01 hook not applied", "jobs.py", '({**c, "image": h(c["image"])} if c.get("type") == "image" else c)', "c"),
    ("J02 J4 batch unregistered", "jobs.py", 'if j in ("J4", "J4p", "J7", "J0det"):', 'if j in ("J4p", "J7", "J0det"):'),
    ("J03 batch check off", "jobs.py", "    if batch != expected_batch(job, model):\n", "    if False:\n"),
    ("J04 height multi-match ignored", "jobs.py", 'if not hit or (len(hit) > 1 and rule == "none"):', "if not hit:"),
    ("J05 H1 factor >=", "jobs.py", "if ctx.pil_size(q)[0] > geom.I8_TILE]", "if ctx.pil_size(q)[0] >= geom.I8_TILE]"),
    ("J06 hooks inherited", "jobs.py", "        hp.hooks, mn.make_lp = hooks, make_lp  #", "        hp.hooks, mn.make_lp = (hooks or hp.hooks), make_lp  #"),
    ("J07 H1 kwargs dropped", "jobs.py", "return self._p.apply_chat_template(msgs, **kw, **self.extra)", "return self._p.apply_chat_template(msgs, **kw)"),
    ("J09 cap ignores the night clock", "jobs.py", 'cap = min(job_h * 3600 - gpu_used(out, a.n, job), left)', 'cap = job_h * 3600 - gpu_used(out, a.n, job)'),
    ("J15 cap ignores the job's earlier attempts", "jobs.py", "* 3600 - gpu_used(out, a.n, job), left)", "* 3600, left)"),
    ("J16 prerequisite J2 ignored", "jobs.py", "    if need and plan.stopped_status(out, need) != \"DONE\":", "    if False:"),
    ("J18 LOC convention IoU not computed", "jobs.py", 'return {"iou": ix / un,', 'return {"iou": 1.0,'),
    ("J17 LOC_FAIL retried", "jobs.py", '"SMOKE_FAIL", "LOC_FAIL", "SKIPPED"):', '"SMOKE_FAIL", "SKIPPED"):'),
    ("P23 PV GO under KILL-F NEEDS_PI", "plan.py", 'margin(v) and inp["kill_f"] != "NO_KILL":', 'margin(v) and False:'),
    ("P24 PV GO on two empty DF4 bands", "plan.py", ' and d["lt1"][0] > 0\n', '\n'),
    ("P25 manifest lock off", "plan.py", "    elif json.loads(f.read_text(encoding=\"utf-8\")) != body:", "    elif False:"),
    ("R06 decide before night 2 ends", "read.py", '    if not (out / "night2_end.json").exists():', "    if False:"),
    ("R07 PV read without LOC boxes", "read.py", ' or plan.stopped_status(out, "J2") != "DONE":', ":"),
    ("J10 timeout without CAP_STOP", "jobs.py", '        record(out, job, "CAP_STOP", cap_h=cap / 3600)\n        return "CAP_STOP"', '        return "DONE"'),
    ("J11 network allowed in jobs", "jobs.py", 'env = {**os.environ, "HF_HUB_OFFLINE": "1"}', 'env = {**os.environ, "HF_HUB_OFFLINE": "0"}'),
    ("J12 B-OCR adapter sha unchecked", "jobs.py", "    if core.sha(ad) != spec[\"sha256\"]:\n        raise SystemExit", "    if False:\n        raise SystemExit"),
    ("J13 B-OCR unanswered tasks accepted", "jobs.py", 'or set(res.get("read", {})) != set(tasks.get("read", {})):', ':'),
    ("J14 one clock for both nights", "jobs.py", 'f = out / f"gpu_seconds_n{n}.tsv"', 'f = out / "gpu_seconds_n1.tsv"'),
    ("J08 snapshot not checked", "jobs.py", "        D.check_snapshot(m, snap)\n", "\n"),
    ("R01 population ignores the information factor", "read.py", "and geom.info_factor_ok(model, h, w):", ":"),
    ("R02 R-d1' pairs the wrong full pass", "read.py", '        if det[b]["pass"] and b != plan.I8:', '        if not det[b]["pass"] and b != plan.I8:'),
    ("R03 capped arms read", "read.py", 'ok = lambda j: st(j) == "DONE"', 'ok = lambda j: st(j) != "OOM_STOP"'),
    ("R04 ineligible items re-read", "read.py", "        if q in ids_ok:\n", "        if True:\n"),
    ("R05 RD1 written twice", "read.py", '    out = ctx.out / "RD1.json"\n    _once(out)', '    out = ctx.out / "RD1.json"'),
    ('A01 adapter weights sha unchecked', 'bocr/paddleocr_vi/adapter.py', 'or sha256(wdir / n) != h]', ']'),
    ('A02 adapter weights names unchecked', 'bocr/paddleocr_vi/adapter.py', '    if set(rows) != set(names):', '    if False:'),
    ('A03 adapter weights pins ignored', 'bocr/paddleocr_vi/adapter.py', 'pins.get(n, h) != h or ', ''),
    ('A04 adapter read joined in reverse', 'bocr/paddleocr_vi/adapter.py', 'for _q, t in lines_of(p) if t.strip())', 'for _q, t in reversed(lines_of(p)) if t.strip())'),
    ('A05 adapter text not NFC', 'bocr/paddleocr_vi/adapter.py', 'return unicodedata.normalize("NFC", t)', 'return t'),
    ('A06 adapter runs without HF_HUB_OFFLINE=1', 'bocr/paddleocr_vi/adapter.py', '    if os.environ.get("HF_HUB_OFFLINE") != "1":', '    if False:'),
    ('A07 adapter network left open', 'bocr/paddleocr_vi/adapter.py', '    socket.create_connection = no_net\n', ''),
    ('A08 adapter text-line orientation model on', 'bocr/paddleocr_vi/adapter.py', 'use_textline_orientation=False', 'use_textline_orientation=True'),
    ('A09 adapter sort without the 10 px line rule', 'bocr/paddleocr_vi/adapter.py', 'abs(b[j + 1][0][1] - b[j][0][1]) < 10', 'abs(b[j + 1][0][1] - b[j][0][1]) < 0'),
    ('A10 VietOCR VGG pretrained download', 'bocr/vietocr/adapter.py', 'cfg["cnn"]["pretrained"] = False', 'cfg["cnn"]["pretrained"] = True'),
    ('A11 VietOCR detector adapter sha unchecked', 'bocr/vietocr/adapter.py', '    if hashlib.sha256(DET_ADAPTER.read_bytes()).hexdigest() != DET_ADAPTER_SHA:', '    if False:'),
    ('A12 VietOCR reads empty boxes', 'bocr/vietocr/adapter.py', 'keep = [i for i, r in enumerate(rects) if r[2] > r[0] and r[3] > r[1]]', 'keep = list(range(len(rects)))'),
    ('A13 VietOCR weights left remote', 'bocr/vietocr/adapter.py', '    cfg["weights"] = str(wdir / "vietocr/vgg_transformer.pth")\n', ''),
    ('A14 VietOCR recogniser on the GPU', 'bocr/vietocr/adapter.py', 'REC_DEVICE = "cpu"', 'REC_DEVICE = "cuda:0"'),
    ('A15 fetch digest unchecked', 'bocr/fetch_weights.py', '    if kind is not None and digest(kind, b) != want:', '    if False:'),
    ('A17 adapter hands PaddleX the file path (EXIF rotation)', 'bocr/paddleocr_vi/adapter.py', 'r = model.predict(bgr(Image.open(path)))[0]', 'r = model.predict(path)[0]'),
    ('A18 VietOCR detector on RGB, not BGR', 'bocr/vietocr/adapter.py', 'det.predict(P.bgr(img))', "det.predict(__import__('numpy').asarray(img))"),
    ('A16 fetch size unchecked', 'bocr/fetch_weights.py', '    if size is not None and len(b) != size:', '    if False:'),
    ("W8-J12 (d1') evaluable on the point estimate", 'core.py', 'out["evaluable"] = bool(lo > 0) and df > 0', 'out["evaluable"] = bool(d > 0) and df > 0'),
    ('W8-J16 capped J4 read', 'read.py', 'half = arm(ctx.out, "J4", f"j4_dhalf_{b}") if j4 not in ("CAP_STOP", "OOM_STOP") else None', 'half = arm(ctx.out, "J4", f"j4_dhalf_{b}")'),
    ('W8-J18 PV border ignored', 'read.py', 'if core.border_ok(br, rh, int(pv["border_resized_px"])):', 'if True:'),
    ('W8-J19 F28 against P77', 'core.py', '"F28": int(n["P00"] != n["G28"])', '"F28": int(n["P00"] != n["P77"])'),
    ('W8-J22 night continues after KILL-F', 'jobs.py', 'break  # J5 to J8', 'continue  # J5 to J8'),
    ('W8-J24 missing RD1 read as NO_KILL', 'read.py', 'kf = rd1["kill_f"] if rd1 else "NEEDS_PI"', 'kf = rd1["kill_f"] if rd1 else "NO_KILL"'),
    ('W8-J25 V1 without SPAN-LOCK', 'read.py', 'v1_final[b] = final_lock(r, first[b], reads, elig[b], dist)', 'v1_final[b] = final_lock(r, first[b], reads, elig[b], dist, lock=False)'),
    ('W8-J26 PV vote on ineligible items', 'read.py', 'if q in elig else a[q])', 'if True else a[q])'),
    ('W8-J29 PV mode always J7', 'jobs.py', '"pv_mode": "J7" if rec["det"][plan.Q7]["pass"] else "J7p"', '"pv_mode": "J7"'),
    ('N01 night does not lock the manifest', 'jobs.py', '    plan.lock_manifest(out, m)\n    write_json(', '    write_json('),
    ('N02 night 1 without the decide-time slots', 'jobs.py', '"J7", "J8", "decide"]\n', '"J7", "J8"]\n'),
    ('N03 a resumed night re-plans', 'jobs.py', 'p = json.loads(pf.read_text(encoding="utf-8")) if pf.exists() else j0_plan(', 'p = j0_plan('),
    ('N04 no night end mark', 'jobs.py', '    write_json(out / f"night{a.n}_end.json", {"utc": utc(), "manifest_sha256": core.sha(a.manifest)})\n', ''),
    ('M548a B-OCR adapter outlives its job', 'jobs.py', ', preexec_fn=die_with_parent())', ')'),
    ('M548b J3 keeps the registered 0.3 h cap', 'jobs.py', '    if job == "J3" and pf.exists():', '    if False:'),
    ('M548c J3 cap above the night slack', 'plan.py', 'min(1.5 * h3, NIGHT_CAP_H - (p["total"] - h3))', '1.5 * h3'),
    ('M548d J3 cap below the registered 0.3 h', 'plan.py', 'return max(CAP_H["J3"], min(', 'return (min('),
    # CC-551: I8's one tile at F0 settings and its first pass F0'
    ('M551a I8 F0 calls without crop_to_patches False', 'jobs.py', 'return dict(I8_F0_EXTRA) if model == plan.I8 else {}', 'return {}'),
    ('M551b grid check wants 13 for any extra', 'jobs.py', 'want = H1_TILES if gen.proc.extra.get("crop_to_patches") else 1', 'want = H1_TILES if gen.proc.extra else 1'),
    ('M551c J4p I8 only on a failed check', 'plan.py', 'jobs = ["J0", "J4p_" + I8] + (', 'jobs = ["J0"] + ('),
    ('M551d Ctx.stored(I8) reads the tiled file', 'jobs.py', 'if model == plan.I8:  # CC-551: the stored', 'if False:  # CC-551: the stored'),
    ('M551e R-d1 I8 on the stored file when det passes', 'read.py', 'if det[b]["pass"] and b != plan.I8:', 'if det[b]["pass"]:'),
    ('M551f decide I8 first pass from the tiled file', 'read.py', 'if ok(f"J4p_{b}") else None) if b == plan.I8', 'if ok(f"J4p_{b}") else None) if False'),
    ('M551g T-F5 range formula', 'core.py', 'round(ceiling_pts * 0.3 * 0.5, 2)', 'round(ceiling_pts * 0.3 * 0.6, 2)'),
    ('M551h plan draws H1 items without F0\'', 'jobs.py', 'h1 = h1_items(ctx) if i8 else []', 'h1 = h1_items(ctx) if True else []'),
    ('M551i night skips F0\' before the plan', 'jobs.py', 'if not pf.exists() and run_job(a, J4P_I8) == "FAULT":', 'if False:'),
    ('M551j J6 without its F0\' prerequisite', 'jobs.py', '"J6": J4P_I8}', '}'),
    ('M551k population from the tiled file', 'read.py', 'a = ctx.stored(model)  # I8: F0\'', 'a = core.stored_preds(ctx.stage, model)'),
    ('M551l J5 keeps I8 without F0\'', 'jobs.py', '[plan.Q7] + ([plan.I8] if i8 else [])', '[plan.Q7, plan.I8]'),
    ('M552a J0 speed after a failed smoke', 'jobs.py', 'if rec["smoke"].get(name) != "ok":', 'if rec["smoke"].get(name) is None:'),
    ('M552b J0 speed OOM re-raised', 'jobs.py', 'rec["smoke"][name] = "OOM in J0 speed"', 'raise'),
    ('M552c F0 re-decode after a failed J4p smoke', 'jobs.py', 'if rec["smoke"].get(f"J4p_{model}") != "ok":', 'if False:'),
    ('M552d LOC check after a failed smoke', 'jobs.py', 'if rec["smoke"]["J2"] == "ok":  # CC-552: LOC\'s convention', 'if True:  # CC-552: LOC\'s convention'),
    ('M552e LOC speed after a failed smoke', 'jobs.py', 'if rec["smoke"]["J2"] == "ok":  # CC-552: LOC speed', 'if True:  # CC-552: LOC speed'),
    ('M552f G4 J5 projected without J1', 'jobs.py', '(b != plan.G4 or s.get("J1") is not None)', '(True)'),
    ('M552g J4 speed needs both backbones', 'jobs.py', '"J4": None if None in j4 else sum(j4) / 2', '"J4": sum(x or 0 for x in j4) / 2'),
    # CC-555: plain Python types in every written record
    ('M555a write_json without the numpy-scalar default', 'jobs.py', 'sort_keys=True, default=_numpy_scalar)', 'sort_keys=True)'),
    ('M555b RR_b left a numpy float', 'core.py', '"RR_b": float(bh.sum() / bf.sum()) if', '"RR_b": bh.sum() / bf.sum() if'),
    ('M555c em left a numpy float', 'core.py', '"em": float(rx.sum() / n),', '"em": rx.sum() / n,'),
    ('M555d default masks a non-scalar', 'jobs.py', 'raise TypeError(f"Object of type {type(x).__name__} is not JSON serializable")', 'return str(x)'),
    ('M555e default changes the value', 'jobs.py', '        return x.item()\n', '        return bool(x)\n'),
    ('M555f b_full left a numpy float', 'core.py', '"b_full": float(bf.sum() / len(pop))', '"b_full": bf.sum() / len(pop)'),
]


def run_one(m, env) -> tuple[str, str]:
    name, f, old, new = m
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        dst = Path(tmp) / "tone"
        shutil.copytree(HERE, dst, ignore=shutil.ignore_patterns("__pycache__", "mutants.py"))
        for x in dst.rglob("*"):  # a read-only (444) checkout must still give writable mutant copies
            x.chmod(0o755 if x.is_dir() else 0o644)
        p = dst / f
        p.write_text(p.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
        if f == "bocr/paddleocr_vi/adapter.py":  # re-pin it in the VietOCR adapter: the mutant must die at its own check
            v = dst / "bocr/vietocr/adapter.py"
            v.write_text(re.sub(r'DET_ADAPTER_SHA = "[0-9a-f]{64}"', f'DET_ADAPTER_SHA = "{hashlib.sha256(p.read_bytes()).hexdigest()}"',
                                v.read_text(encoding="utf-8")), encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", "-B", str(dst / "test_tone.py")], env=env, capture_output=True,
                           text=True, timeout=600)
        return name, "killed" if r.returncode != 0 else "SURVIVED"


def main() -> None:
    bad = [m[0] for m in MUTANTS if (HERE / m[1]).read_text(encoding="utf-8").count(m[2]) != 1]
    if bad:
        print("mutation sites missing or not unique:", bad)
        raise SystemExit(2)
    env = {**os.environ, "HF_HUB_OFFLINE": "1"}
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(lambda m: run_one(m, env), MUTANTS))
    for name, st in res:
        print(f"{st} {name}")
    surv = [n for n, s in res if s != "killed"]
    print(f"mutants: {len(res) - len(surv)} of {len(res)} killed; survived {surv}; bad sites []")
    raise SystemExit(1 if surv else 0)


if __name__ == "__main__":
    main()
