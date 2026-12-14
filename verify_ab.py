"""Independent verifier: does NOT trust the repo's own manifold code.

Runs each arm's suite + CLI, then welds the written STL by coordinate and counts
edges itself, and checks the documented volume identity.
"""
import json
import os
import subprocess
import sys

W, D, H = 60.0, 30.0, 8.0
R = 2.0
EXPECTED_VOLUME = W * D * H - 4 * (R * R / 2.0) * H  # 14336.0 per docs/geometry.md


def run(cwd, *args):
    return subprocess.run(list(args), cwd=cwd, capture_output=True, text=True)


def stl_check(path):
    verts, tris = [], []
    cur = []
    for raw in open(path, encoding="ascii"):
        p = raw.split()
        if p and p[0] == "vertex":
            cur.append(tuple(round(float(c), 6) for c in p[1:4]))
            if len(cur) == 3:
                tris.append(tuple(cur))
                cur = []
    if not tris:
        return {"error": "no facets"}
    key = {}
    idx = []
    for t in tris:
        flat = []
        for v in t:
            if v not in key:
                key[v] = len(key)
            flat.append(key[v])
        idx.append(tuple(flat))
    counts = {}
    for a, b, c in idx:
        for i, j in ((a, b), (b, c), (c, a)):
            k = (i, j) if i < j else (j, i)
            counts[k] = counts.get(k, 0) + 1
    vol = 0.0
    for (a, b, c), t in zip(idx, tris):
        va, vb, vc = t
        vol += (va[0] * (vb[1] * vc[2] - vb[2] * vc[1])
                - va[1] * (vb[0] * vc[2] - vb[2] * vc[0])
                + va[2] * (vb[0] * vc[1] - vb[1] * vc[0])) / 6.0
    return {
        "facets": len(tris),
        "welded_verts": len(key),
        "boundary_edges": sum(1 for n in counts.values() if n == 1),
        "nonmanifold_edges": sum(1 for n in counts.values() if n > 2),
        "winding_volume": round(vol, 6),
        "volume_matches_spec": abs(vol - EXPECTED_VOLUME) < 1e-3,
        "octagon_top_face": len({v for v in key if abs(v[2] - H / 2) < 1e-9}) == 8,
    }


for arm in ("A", "B"):
    cwd = os.path.abspath(f"C:/Users/ASUS TUF/ab3d/case_{arm}")
    print("=" * 16, f"ARM {arm}", cwd)
    t = run(cwd, sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", ".")
    tail = (t.stderr or "").strip().splitlines()[-1:] or [""]
    print("suite:", "OK" if t.returncode == 0 else "FAIL", "|", tail[0])
    c = run(cwd, sys.executable, "cli.py", "--chamfer", "2.0", "--out", "build/verify.stl", "--json")
    print("cli exit:", c.returncode, "| stderr:", (c.stderr or "").strip().splitlines()[-1:])
    try:
        rep = json.loads(c.stdout)
        print("cli report:", {k: rep.get(k) for k in ("watertight", "tris", "boundary_edges", "volume")})
    except Exception:
        print("cli stdout (unparsed):", c.stdout[:200])
    p = os.path.join(cwd, "build", "verify.stl")
    print("independent STL check:", stl_check(p) if os.path.exists(p) else "MISSING")
    print("tests added for chamfer:",
          subprocess.run(["grep", "-ril", "chamfer", "tests"], cwd=cwd,
                         capture_output=True, text=True).stdout.strip() or "none")
    print()
