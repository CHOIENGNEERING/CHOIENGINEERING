# STL export notes

- Ascii STL only. `mesh/io_stl.py` writes `solid <name>` ... `endsolid <name>`.
- Normals are written per facet from the winding, not stored on the mesh.
- Vertices are written per-facet (no index buffer). Round-trips therefore duplicate
  vertices: `read_ascii()` returns `3 * triangles` vertices, which is expected.
- `read_ascii()` is for verification and tests only. It does not weld vertices, so do
  not run manifold checks on the raw reader output - check the `Mesh` object instead.
- Output paths live under `build/` and are git-ignored except `data/reference.stl`.

## Units

Model units are millimetres. Nothing in the kernel converts or scales; a 60 mm bracket
is `(60.0, 30.0, 8.0)`.
