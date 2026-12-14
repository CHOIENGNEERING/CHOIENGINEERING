"""Aggregate the 3 repetitions of the meta-cognitive-planner A/B (0 model tokens).

Reads results/rep<N>/ab_report.md (behaviour + token tables) and verify.txt
(independent correctness), then prints one comparison table plus a consistency
verdict. Trend is only claimed if every rep agrees in direction.
"""
import re
import sys
from pathlib import Path

ROOT = Path(r"C:/Users/ASUS TUF/ab3d")
RES = ROOT / "results"
METRICS = [
    "tool calls", "read_file calls", "first .py edit at step",
    "official suite re-run after last edit", "acceptance cmd re-run after last edit",
    "scratch probe files written",
]


def parse_report(p: Path):
    """-> (behaviour dict {metric: (A, B)}, token dict {arm: (in, out, total)})"""
    if not p.exists():
        return None, None
    beh, tok = {}, {}
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$", line)
        if m:
            k, a, b = (x.strip() for x in m.groups())
            if k in METRICS:
                beh[k] = (a, b)
            continue
        m = re.match(r"^\|\s*([AB])\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|.*\|\s*([\d.]+)\s*\|$", line)
        if m:
            tok[m.group(1)] = (int(float(m.group(2))), int(float(m.group(3))), int(float(m.group(4))))
    return beh, tok


def parse_verify(p: Path):
    """-> {'A': (suite_ok, cli_ok, tests_added), 'B': ...}"""
    out = {}
    if not p.exists():
        return out
    arm = None
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("===") and "ARM" in line:
            arm = line.split("ARM")[1].strip()[0]
            out[arm] = {}
        elif arm:
            if line.startswith("suite:"):
                out[arm]["suite"] = "OK | OK" in line
            elif line.startswith("cli exit:"):
                out[arm]["cli"] = "exit: 0" in line
            elif line.startswith("tests added for chamfer:"):
                out[arm]["tests"] = line.split(":", 1)[1].strip()
    return out


rows, toks, ver = {}, {}, {}
reps = sorted([d for d in RES.glob("rep*") if d.is_dir()])
if not reps:
    print("no repetitions found under", RES)
    sys.exit(1)

for d in reps:
    n = d.name.replace("rep", "")
    beh, tok = parse_report(d / "ab_report.md")
    if beh is None:
        print(f"rep{n}: NO REPORT (run aborted)")
        continue
    rows[n] = beh
    toks[n] = tok or {}
    ver[n] = parse_verify(d / "verify.txt")

hdr = f"{'metric':<42}" + "".join(f"  rep{k} (A|B)" for k in rows) 
print(hdr)
print("-" * len(hdr))
for metric in METRICS:
    cells = []
    for n in rows:
        a, b = rows[n].get(metric, ("-", "-"))
        cells.append(f"  {a:>9}|{b:<9}")
    print(f"{metric:<42}" + "".join(cells))

print("\ntokens (in|out|total):")
for n in rows:
    t = toks[n]
    a = t.get("A", (0, 0, 0)); b = t.get("B", (0, 0, 0))
    save = 100.0 * (1 - b[2] / a[2]) if a[2] else 0.0
    print(f"  rep{n}: A {a[0]}|{a[1]}|{a[2]}{'':6} B {b[0]}|{b[1]}|{b[2]}   B saves {save:.1f}%")

print("\ncorrectness (independent verify):")
for n in ver:
    v = ver[n]
    print(f"  rep{n}: A suite={v.get('A', {}).get('suite')} cli={v.get('A', {}).get('cli')} tests+={v.get('A', {}).get('tests')!r}"
          f" | B suite={v.get('B', {}).get('suite')} cli={v.get('B', {}).get('cli')} tests+={v.get('B', {}).get('tests')!r}")

# verdict
def dominates(a_val, b_val):
    try:
        return int(b_val) < int(a_val)
    except (TypeError, ValueError):
        return None

checks = []
for n in rows:
    a_tc, b_tc = rows[n].get("tool calls", ("?", "?"))
    checks.append(dominates(a_tc, b_tc))
    a_t, b_t = toks[n].get("A", (0, 0, 0))[2], toks[n].get("B", (0, 0, 0))[2]
    checks.append(b_t < a_t if a_t and b_t else None)
    for k in ("official suite re-run after last edit", "acceptance cmd re-run after last edit"):
        av, bv = rows[n].get(k, ("False", "False"))
        checks.append(bv == "True" and av != "True")

decided = [c for c in checks if c is not None]
print(f"\nconsistency: {sum(1 for c in decided if c)}/{len(decided)} checks favour B")
print("VERDICT:", "B dominates in every rep" if decided and all(decided)
      else "mixed — see the table; do not call this decisive yet")
