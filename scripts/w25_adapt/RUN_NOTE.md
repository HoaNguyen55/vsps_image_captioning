# W25 adapter (CC-547a): host commands for RELATION (L-545a) and XLING (L-545c)

Binding rule: RULE.md section 3 (289c0a59), through the committed `w25.py` (d6d12780) and `build_memory.py` (e771b92d),
imported unchanged by `w25_adapt.py`. Owed first (CC-547a W5): one judge reads `w25_adapt.py` and `host_w25.sh` as code,
and the selftest passes on the host for both pilots. The KV file is bound by CC-549 R2: `tier3.npz` 32e42476 (the exact
KV-4,224 rows of C-EN's 9783f7a6), pinned as KV_SHA in `w25_adapt.py`; any other file is refused. Runs on the rented
host, never the PI's PC;
CPU only; before night_t0 (RELATION) or before the first GPU step (XLING). Every command inside tmux; logs hold counts.

## 0. What is pushed
| on the host | from the laptop | sha256 |
|---|---|---|
| `$WORK/adapter/` | `w25_adapt.py`, `host_w25.sh` (this folder) | adapter/SHA256SUMS |
| `$WORK/w25code/` | `tar -xf w25code.tar` (the W25 import closure + RULE.md + ut2402.txt + the feature-venv freeze) | `w25code.sha256` |
| `$IN/dataset_coco.zip` | as staged for the pilot | 4cfd7013 |
| `$IN/sscd_disc_mixup.torchscript.pt` | ~/vsps_out/o31_host/stage/ | 9f26bd4c |
| `$IN/kv_feats.npz` | `tier3.npz` (KV-4,224 rows of C-EN's 9783f7a6; bound by CC-549 R2, pinned in `w25_adapt.py`) | 32e42476ea98995252e72cf3607330b7c904f6c8ef481505764473db631bf057 |
| `$IN/feats_ut.npz` | ~/vsps_out/p_rel_stage/step2/feats_ut.npz (CC-153's file, M1 = M3 copy) | 17d3ebf07ebf95bcd0c8bf123ff65fb8f2df65c52cd4e17ac492e05976b98c1d |
| RELATION: `$IN/coco_train2014/`, `$IN/images.sha256`, `$IN/pool_query.txt` | p_rel_stage/in/, p_rel_stage/pool_pre_w25_ids.txt | images.sha256 ee40974e; pool_query.txt fa1fa53d |

## 1. Feature venv and selftest (both pilots)
```bash
mkdir -p $WORK/w25code && tar -xf $WORK/w25code.tar -C $WORK/w25code && (cd $WORK/w25code && sha256sum -c --quiet ../w25code.sha256)
python3.12 -m venv $WORK/venvW && $WORK/venvW/bin/pip install --no-cache-dir \
    --extra-index-url https://download.pytorch.org/whl/cpu -r $WORK/w25code/manuscript/prereg/2026-10-27_c_en/cenfeat_venv_freeze.txt
$WORK/venvW/bin/pip freeze | sort | diff - <(grep -v '^#' $WORK/w25code/manuscript/prereg/2026-10-27_c_en/cenfeat_venv_freeze.txt | grep . | sort) \
    && echo FREEZE EQUAL
P=$WORK/venvW/bin/python; AD=$WORK/adapter/w25_adapt.py; KZ=$IN/dataset_coco.zip; PT=$IN/sscd_disc_mixup.torchscript.pt
$P -I -B $AD --selftest --code-root $WORK/w25code --sscd $PT          # "w25_adapt selftest ok" (about 1 min)
$P -I -B $AD names --karpathy $KZ --split restval --out $WORK/restval_names.txt   # {"names": 30504}
```

## 2. RELATION (query = the pool, 4,172 Karpathy-train images; their sha list is images.sha256)
```bash
O=$WORK/w25_relation
bash $WORK/adapter/host_w25.sh $WORK/w25_relation.log $WORK/restval_names.txt http://images.cocodataset.org \
    /dev/shm/w25_restval $P $AD -- --code-root $WORK/w25code --karpathy $KZ --sscd $PT --out $O --workers 8 \
    --query-list $IN/pool_query.txt --query-images $IN/coco_train2014 --query-sha $IN/images.sha256 \
    --kv-feats $IN/kv_feats.npz --kv-sha 32e42476ea98995252e72cf3607330b7c904f6c8ef481505764473db631bf057 --ut-feats $IN/feats_ut.npz \
    --ut-sha 17d3ebf07ebf95bcd0c8bf123ff65fb8f2df65c52cd4e17ac492e05976b98c1d
# a hit leaves the pool: prep takes the union as its drop list (no change to the frozen prep code)
sort -n -u $IN/drop_ids.txt $O/w25_excluded_ids.txt > $IN/drop_ids_w25.txt && sha256sum $IN/drop_ids_w25.txt
# night_t0 replaces RUN_NOTE step 5's `date +%s > $WORK/night_t0`; refused without a complete pass on this pool and
# unless drop_ids_w25.txt is exactly drop_ids.txt plus every W25 hit (CC-549 B03); it prints drop_sha256
$P -I -B $AD gate --w25 $O/w25.json --query-list $IN/pool_query.txt --night-t0 $WORK/night_t0 \
    --drop $IN/drop_ids_w25.txt --base-drop $IN/drop_ids.txt
```
Separate step, AFTER prep (step 5) and BEFORE step 6: prep must have read that same drop list, else no GPU job starts.
```bash
python3 -I -c "import json,sys,hashlib; d=json.load(open(sys.argv[1]))['inputs']['drop']; \
h=hashlib.sha256(open(sys.argv[2],'rb').read()).hexdigest(); print('DROP OK' if d == h else 'DROP MISMATCH'); \
sys.exit(d != h)" $WORK/run/prep.json $IN/drop_ids_w25.txt
```
Then RELATION's RUN_NOTE step 5 (with step2/RUN_NOTE_FIX.md's `-E -s`) runs prep with `--drop $IN/drop_ids_w25.txt`.
`images.sha256` may stay as staged: prep checks only the images of kept statements, and a superset passes
`sha256sum -c`. The printed W25 removed count of L-545a is `w25.json` `removed` (length), with
`w25_decide.json` `counts` per set.

## 3. XLING (query = `drawn.txt`, the drawn 3,000 of its step 5a)
```bash
# after XLING's step 5a: stage the 3,000 train2014 images of drawn.txt and their sha list
mkdir -p $IN/coco_train2014_drawn && $P -I -B $AD names --karpathy $KZ --ids $WORK/run/drawn.txt --out $WORK/drawn_names.txt
xargs -P 16 -I{} sh -c 'curl -sSf --retry 3 -A generic-client -o "$1/$(basename "$2")" "http://images.cocodataset.org/$2"' \
    _ $IN/coco_train2014_drawn {} < $WORK/drawn_names.txt
(cd $IN && ls coco_train2014_drawn | sed 's#^#coco_train2014_drawn/#' | xargs sha256sum > drawn_images.sha256)
O=$WORK/w25_xling
bash $WORK/adapter/host_w25.sh $WORK/w25_xling.log $WORK/restval_names.txt http://images.cocodataset.org \
    /dev/shm/w25_restval $P $AD -- --code-root $WORK/w25code --karpathy $KZ --sscd $PT --out $O --workers 8 \
    --query-list $WORK/run/drawn.txt --query-images $IN/coco_train2014_drawn --query-sha $IN/drawn_images.sha256 \
    --kv-feats $IN/kv_feats.npz --kv-sha 32e42476ea98995252e72cf3607330b7c904f6c8ef481505764473db631bf057 --ut-feats $IN/feats_ut.npz \
    --ut-sha 17d3ebf07ebf95bcd0c8bf123ff65fb8f2df65c52cd4e17ac492e05976b98c1d
cp $O/w25.json $IN/w25.json        # XLING's prepare reads drawn_sha256, complete, removed (5b)
```
Then XLING's step 5c: stage the kept images (drawn minus `removed`) as `$IN/coco_train2014` by copying them from
`$IN/coco_train2014_drawn` (the bytes W25 compared; no refetch), write `images.sha256` from the lines of
`drawn_images.sha256` for the kept files (path prefix changed only), and run `prepare`, which refuses a record that is
not complete or is for another `drawn.txt`. A lost or unreadable drawn image is a FAULT of the adapter (no record is
written): refetch it, rewrite `drawn_images.sha256`, and rerun into the same `$O`.

## 4. Rules that hold in both
- One look: a second decide into a folder holding `w25_decide.json` is refused. A FAULT (lost or unreadable image in any
  set, a sha that differs, a UT set that is not UT-2,402) writes no record; fix the input and rerun into the same `$O`.
- Restval bytes exist only in `/dev/shm/w25_restval` during one `host_w25.sh` call and are deleted on every exit
  (`deleted ... restval file(s)` in the log); restval descriptors are never written. Each pilot's call stages and
  features restval again (about 4.9 GB fetch; about 1.2 h of features at M3's 0.14 s per image).
- Outputs that leave the host: `w25_decide.json`, `w25_excluded_ids.txt` (query ids only), `w25.json`, the log.
- No GPU is used; `nvidia-smi --query-compute-apps=pid --format=csv,noheader` must be empty while it runs.
- After the pass (complete or FAULT with no rerun), `$IN/kv_feats.npz` and `$IN/feats_ut.npz` are deleted from the
  host and the deletion is logged (CC-549 N3); they are never copied anywhere else from the host.
- RELATION: the laptop's KV and UT legs on the same 4,172 images gave 0 and 0 (STAGE_RECORD, step2). The host pass
  of record binds; if its `kv` or `ut2402` excluded count differs from 0, record both numbers in the log line (CC-549 N4).
