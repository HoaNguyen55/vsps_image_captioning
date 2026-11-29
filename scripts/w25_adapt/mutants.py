"""Own mutants of w25_adapt.py (killed by its --selftest) and host_w25.sh (killed by test_host_w25.sh).
    python3 -I -B mutants.py PY CODE_ROOT SSCD [OUT.json]        every mutant must make its test fail"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = [  # (name, old, new) on w25_adapt.py
    ("one_look_off", 'if (out / "w25_decide.json").exists():', "if False:"),
    ("pin_check_off", "if not (root / rel).is_file() or sha_file(root / rel) != want:", "if False:"),
    ("lost_check_off", "    if lost:\n", "    if False:\n"),
    ("unreadable_check_off", 'if f["unreadable"] or not np.isfinite(f["sscd"]).all():', "if False:"),
    ("image_sha_check_off", "        if bad:\n", "        if False:\n"),
    ("feature_file_sha_off", 'if sha_file(p) != want:\n        raise SystemExit(f"REFUSED: {what}',
     'if False:\n        raise SystemExit(f"REFUSED: {what}'),
    ("feature_file_unreadable_off", 'if not y["ids"] or y["unreadable"] or not np.isfinite(y["sscd"]).all():',
     'if not y["ids"]:'),
    ("drop_restval_set", '{"kv": kv, "restval": rv, "ut2402": ut}', '{"kv": kv, "ut2402": ut}'),
    ("drop_ut_set", '{"kv": kv, "restval": rv, "ut2402": ut}', '{"kv": kv, "restval": rv}'),
    ("drop_kv_set", '{"kv": kv, "restval": rv, "ut2402": ut}', '{"restval": rv, "ut2402": ut}'),
    ("drawn_sha_of_other_file", 'w = {"drawn_sha256": sha_file(Path(a.query_list))', 'w = {"drawn_sha256": sha_file(Path(a.query_sha))'),
    ("removed_short", '"complete": True, "removed": ids,', '"complete": True, "removed": ids[:-1],'),
    ("ut_set_check_off", 'if sorted(ut["ids"]) != sorted(want_ut):', "if False:"),
    ("karpathy_pin_off", 'if sha_file(p) != want:\n        raise SystemExit("REFUSED: dataset_coco.zip',
     'if False:\n        raise SystemExit("REFUSED: dataset_coco.zip'),
    ("query_split_check_off", 'if any(i not in kp or kp[i][0] != "train" for i in q):', "if False:"),
    ("restval_takes_test", 'if s == "restval")', 'if s in ("restval", "test"))'),
    ("gate_complete_off", 'w.get("complete") is not True or ', ""),
    ("gate_drawn_off", 'w.get("drawn_sha256") != sha_file(query_list) or ', ""),
    ("gate_decide_sha_off", '\n            or w.get("w25_decide_sha256") != sha_file(dec)', ""),
    ("gate_t0_exists_off", 'if night_t0.exists():\n        raise SystemExit("REFUSED: night_t0 exists")',
     'if False:\n        raise SystemExit("REFUSED: night_t0 exists")'),
    ("decide_sha_of_other_file", '"w25_decide_sha256": sha_file(tmp["w25_decide.json"])',
     '"w25_decide_sha256": sha_file(tmp["w25_excluded_ids.txt"])'),
    ("c3_only_dropped_from_union", 'ids, rec = W.decide(qf, {"kv": kv, "restval": rv, "ut2402": ut}, 0, W.bm().near)',
     'ids, rec = W.decide(qf, {"kv": kv, "restval": rv, "ut2402": ut}, 0, W.bm().near)\n'
     '    ids = [i for i in ids if i != max(ids)]'),
]
H = [  # (name, old, new) on host_w25.sh
    ("no_trap", "trap cleanup EXIT", ":"),
    ("one_fetch_pass", "for pass in 1 2 3; do", "for pass in 1; do"),
    ("shm_exists_check_off", '[ ! -e "$SHM" ] || { say "REFUSED: $SHM exists"; exit 1; }', ":"),
    ("rc_masked", '|| rc=$?', "|| true"),
]


def run_one(src: Path, old: str, new: str, cmd) -> bool:
    s = src.read_text()
    if s.count(old) != 1:
        raise SystemExit(f"mutant anchor not unique in {src.name}: {old[:50]!r}")
    with tempfile.TemporaryDirectory() as d:
        m = Path(d) / src.name
        m.write_text(s.replace(old, new))
        if src.suffix == ".sh":  # the test reads host_w25.sh from its own folder
            shutil.copyfile(HERE / "test_host_w25.sh", Path(d) / "test_host_w25.sh")
        r = subprocess.run(cmd(m), capture_output=True, text=True, timeout=900)
    return r.returncode != 0  # killed


def main() -> None:
    py, root, sscd = sys.argv[1:4]
    res = {}
    for name, old, new in A:
        res[name] = run_one(HERE / "w25_adapt.py", old, new,
                            lambda m: [py, "-I", "-B", str(m), "--selftest", "--code-root", root, "--sscd", sscd])
        print(f"{name}: {'killed' if res[name] else 'SURVIVED'}", flush=True)
    for name, old, new in H:
        res[name] = run_one(HERE / "host_w25.sh", old, new, lambda m: ["bash", str(m.parent / "test_host_w25.sh"), py])
        print(f"{name}: {'killed' if res[name] else 'SURVIVED'}", flush=True)
    out = {"mutants": len(res), "killed": sum(res.values()), "survived": [k for k, v in res.items() if not v]}
    if len(sys.argv) > 4:
        Path(sys.argv[4]).write_text(json.dumps({"result": out, "each": res}, indent=1) + "\n")
    print(json.dumps(out))
    raise SystemExit(0 if not out["survived"] else 1)


if __name__ == "__main__":
    main()
