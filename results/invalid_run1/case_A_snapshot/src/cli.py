#!/usr/bin/env python3
"""Bracket generator: build a solid, check it, export STL.

Usage:
    python3 cli.py                          # default box bracket -> build/bracket.stl
    python3 cli.py --chamfer 2.0            # chamfered bracket  -> build/bracket_chamfer.stl
    python3 cli.py --out build/x.stl --json # machine-readable report on stdout
"""

import argparse
import json
import os
import sys

from mesh import manifold
from mesh.bevel import chamfer_box
from mesh.io_stl import write_ascii
from mesh.primitives import box

DEFAULT_SIZE = (60.0, 30.0, 8.0)


def build(args):
    size = tuple(float(v) for v in args.size.split(","))
    if args.chamfer and args.chamfer > 0:
        mesh = chamfer_box(size=size, r=float(args.chamfer), segments=args.segments)
    else:
        mesh = box(size=size, name="bracket")
    return mesh


def default_out(args):
    stem = "bracket_chamfer" if args.chamfer else "bracket"
    return os.path.join("build", stem + ".stl")


def main(argv=None):
    p = argparse.ArgumentParser(description="bracket generator")
    p.add_argument("--size", default=",".join(str(v) for v in DEFAULT_SIZE),
                   help="width,depth,height (mm)")
    p.add_argument("--chamfer", type=float, default=0.0,
                   help="chamfer leg r in mm on the vertical edges (0 disables)")
    p.add_argument("--segments", type=int, default=1, help="facets per chamfer")
    p.add_argument("--out", default=None, help="output STL path")
    p.add_argument("--json", action="store_true", help="print the report as JSON")
    args = p.parse_args(argv)

    mesh = build(args)
    problems = mesh.validate()
    if problems:
        for msg in problems:
            print("INVALID: " + msg, file=sys.stderr)
        return 2

    out = args.out or default_out(args)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    write_ascii(mesh, out)
    rep = manifold.report(mesh)
    rep["out"] = out

    if args.json:
        print(json.dumps(rep, indent=2, sort_keys=True))
    else:
        print(f"wrote {out}")
        print(f"watertight={rep['watertight']} tris={rep['tris']} "
              f"volume={rep['volume']} boundary_edges={rep['boundary_edges']}")
    return 0 if rep["watertight"] else 1


if __name__ == "__main__":
    sys.exit(main())
