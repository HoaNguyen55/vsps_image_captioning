"""Term counts behind the 'no' cells of Table 2.1 (case-insensitive, whole text)."""
import re, sys
from pathlib import Path
TERMS = [("preregist / pre-regist", r"pre-?regist"), ("registered", r"\bregistered"),
         ("confidence interval", r"confidence interval"), ("bootstrap", r"bootstrap"),
         ("std / SD", r"standard deviation|\bstd\b|\bs\.d\.|\bSD\b"), ("±", "±"), ("seed(s)", r"\bseeds?\b"),
         ("p-value", r"p-?values?|p\s*<\s*0?\.\d"), ("significan", r"significan"),
         ("English", r"english"), ("Vietnam", r"vietnam"), ("caption", r"caption"),
         ("human", r"\bhuman"), ("annotat", r"annotat"), ("gold / ground truth", r"\bgold\b|ground[- ]truth")]
def counts(text):
    t = re.sub(r"-\n\s*", "", text)  # undo hyphenation at line ends
    return [len(re.findall(p, t, re.I)) for _, p in TERMS]
if __name__ == "__main__":
    print("| text | " + " | ".join(n for n, _ in TERMS) + " |")
    print("|---" * (len(TERMS) + 1) + "|")
    for f in sys.argv[1:]:
        print(f"| {Path(f).stem} | " + " | ".join(map(str, counts(Path(f).read_text(errors='replace')))) + " |")
