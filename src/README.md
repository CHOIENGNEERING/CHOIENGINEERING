# ab3d

A tiny pure-stdlib polygon mesh kernel plus a bracket generator. No numpy, no trimesh,
no boolean engine - just vertices, n-gon faces, and STL out.

    cd src
    ./run_tests.sh                          # full suite, unittest only
    python3 cli.py --out build/bracket.stl  # plain bracket
    python3 cli.py --chamfer 2.0 --json     # chamfered bracket

Layout:

    src/cli.py              bracket generator + report
    src/mesh/mesh.py        Mesh container, triangulation, volume, validate
    src/mesh/primitives.py  box(), prism(profile, height)
    src/mesh/bevel.py       chamfer_box()  <- open, see docs/geometry.md#chamfer
    src/mesh/io_stl.py      ascii STL read/write
    src/mesh/manifold.py    edge counting, watertight report
    src/mesh/legacy_box.py  dead code, do not use (AB3D-118)
    src/tests/              unittest suite
    src/docs/               geometry + export notes

Roadmap: chamfered vertical edges (docs/geometry.md#chamfer), then mounting holes.
Mounting holes need a boolean or a re-triangulated face, so they are blocked on the
chamfer work landing first.
