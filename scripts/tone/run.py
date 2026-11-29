"""Entry point under python -I, which adds no implicit sys.path entry:
    python -I -B tone/run.py jobs|read|anchors ARGS..."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tone import anchors, jobs, read  # noqa: E402

{"jobs": jobs.main, "read": read.main, "anchors": anchors.main}[sys.argv.pop(1)]()
