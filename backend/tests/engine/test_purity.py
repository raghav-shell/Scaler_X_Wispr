"""engine/ does no I/O: no files, env, clock, randomness or network (CLAUDE.md §3)."""
import pathlib
import re

ENGINE = pathlib.Path(__file__).resolve().parents[2] / "app" / "engine"
FORBIDDEN = [r"\bopen\(", r"os\.environ", r"getenv", r"datetime\.now", r"datetime\.utcnow", r"date\.today",
             r"time\.time\(", r"\bimport random\b", r"\brandom\.", r"\bhttpx\b", r"\brequests\b", r"\burllib\b",
             r"\bsocket\b", r"uuid", r"secrets", r"\bprint\(", r"logging", r"Path\(", r"read_text"]


def test_no_io_in_engine():
    bad = []
    for f in ENGINE.glob("*.py"):
        src = f.read_text(encoding="utf-8")
        for pat in FORBIDDEN:
            if re.search(pat, src):
                bad.append(f"{f.name}: {pat}")
    assert not bad, bad
