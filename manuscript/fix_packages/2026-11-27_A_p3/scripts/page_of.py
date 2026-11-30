"""Print the PDF page (form-feed count + 1) and txt line of each quote in a pdftotext file."""
import sys, re
t = open(sys.argv[1], encoding="utf8", errors="replace").read()
flat = re.sub(r"\s+", " ", t)
for q in sys.argv[2:]:
    m = re.search(r"\s+".join(map(re.escape, q.split())), t)
    i = m.start() if m else -1
    if i < 0:
        print(f"NOT FOUND: {q!r}"); continue
    print(f"p.{t.count(chr(12), 0, i) + 1} l.{t.count(chr(10), 0, i) + 1}: {q!r}")
