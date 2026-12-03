"""D2: score-only copy of a result JSON (CC-445 ruling 7(b), W6).
Keeps numbers, booleans and null; keeps a string only if it is a hex hash (8-64 lowercase hex) or a single
identifier token (letters, digits, '_', '-', '.', at most 48 characters, no space, no '/'), or a count ratio such
as 3/4, or it sits at a key path that a row of the paper's numbers manifest cites (the authors' own verdict words;
the --check run lists each such string); every other string (free text, descriptions, paths) becomes null. Keys are
kept, so every key path of the original still exists.
Usage: python3 -I -B make_score_only.py <in.json> <out.json> <number_manifest.tsv> <manifest file column value>
       python3 -I -B make_score_only.py --check <orig.json> <copy.json> <number_manifest.tsv> <manifest file column value>"""
import json, re, sys

HEX = re.compile(r'[0-9a-f]{8,64}')
TOKEN = re.compile(r'[A-Za-z0-9_.\-]{1,48}')
RATIO = re.compile(r'\d+/\d+')


def keep(s):
    return bool(HEX.fullmatch(s) or RATIO.fullmatch(s) or (TOKEN.fullmatch(s) and '/' not in s))


def strip(o, cited, p=()):
    if isinstance(o, dict): return {k: strip(v, cited, p + (k,)) for k, v in o.items()}
    if isinstance(o, list): return [strip(v, cited, p + (i,)) for i, v in enumerate(o)]
    if isinstance(o, str): return o if keep(o) or p in cited else None
    return o


def cited_paths(o, manifest, fcol):
    """Leaf paths of o that a manifest row of file fcol resolves to."""
    out = set()
    for r in manifest_rows(manifest, fcol):
        for k in expand(r[3]):
            p = path_of(o, k.split('.'))
            if p is not None: out.add(p)
    return out


def path_of(o, segs, p=()):
    if not segs: return p
    if isinstance(o, list):
        return path_of(o[int(segs[0])], segs[1:], p + (int(segs[0]),)) if segs[0].isdigit() and int(segs[0]) < len(o) else None
    if isinstance(o, dict):
        for n in range(len(segs), 0, -1):
            k = '.'.join(segs[:n])
            if k in o: return path_of(o[k], segs[n:], p + (k,))
    return None


def manifest_rows(manifest, fcol):
    rows = [l.rstrip('\n').split('\t') for l in open(manifest, encoding='utf-8')][1:]
    return [r for r in rows if r[2] == fcol]


def leaves(o, p=()):
    if isinstance(o, dict):
        for k, v in o.items(): yield from leaves(v, p + (k,))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from leaves(v, p + (i,))
    else: yield p, o


def resolve(o, segs):
    """Walk dotted segments; a dict key may itself contain dots (file names), so try the longest join first."""
    if not segs: return True, o
    if isinstance(o, list):
        if segs[0].isdigit() and int(segs[0]) < len(o): return resolve(o[int(segs[0])], segs[1:])
        return False, None
    if isinstance(o, dict):
        for n in range(len(segs), 0, -1):
            k = '.'.join(segs[:n])
            if k in o: return resolve(o[k], segs[n:])
    return False, None


def expand(key):
    key = key.split(' ')[0]  # drop "count==FAIL", "= [..]" and similar suffixes
    m = re.search(r'\[(\d+)\.\.(\d+)\]', key)
    if m: return [p for i in range(int(m[1]), int(m[2]) + 1) for p in expand(key[:m.start()] + '.' + str(i) + key[m.end():])]
    m = re.search(r'\{([^}]*)\}', key)
    if m: return [p for x in m[1].split(',') for p in expand(key[:m.start()] + x.strip() + key[m.end():])]
    return [key]


def check(orig, copy, manifest, fcol):
    a, b = json.load(open(orig)), json.load(open(copy))
    la, lb = dict(leaves(a)), dict(leaves(b))
    assert la.keys() == lb.keys(), 'key paths differ'
    cited = cited_paths(a, manifest, fcol)
    kept_cited = sorted({v for p, v in lb.items() if isinstance(v, str) and not keep(v)})
    bad = [p for p, v in lb.items() if isinstance(v, str) and not keep(v) and p not in cited]
    assert not bad, f'{len(bad)} non-whitelisted strings remain outside cited paths'
    dropped = sum(1 for p in la if isinstance(la[p], str) and lb[p] is None)
    rows = manifest_rows(manifest, fcol)
    ok = miss = 0
    for r in rows:
        hit = False
        for k in expand(r[3]):
            fa, va = resolve(a, k.split('.'))
            if fa:
                fb, vb = resolve(b, k.split('.'))
                assert fb and va == vb, f'value differs or missing at {k}'
                hit = True
        ok += hit; miss += not hit
    print(f'{copy}: leaves {len(lb)}; strings set to null {dropped}; non-whitelisted strings outside cited paths 0; '
          f'manifest rows {len(rows)}: resolved and equal {ok}, not key-resolvable (manual) {miss}; '
          f'cited strings kept verbatim {len(kept_cited)}: {kept_cited}')
    return miss


if __name__ == '__main__':
    if sys.argv[1] == '--check':
        sys.exit(1 if check(*sys.argv[2:6]) else 0)
    src, dst, man, fcol = sys.argv[1:5]
    o = json.load(open(src, encoding='utf-8'))
    with open(dst, 'w', encoding='utf-8') as f:
        json.dump(strip(o, cited_paths(o, man, fcol)), f, ensure_ascii=False, indent=1, sort_keys=False)
        f.write('\n')
