"""ASCII STL read/write. Binary STL is deliberately unsupported (see docs/export.md)."""

from mesh.mesh import tri_normal


def write_ascii(mesh, path):
    lines = [f"solid {mesh.name}"]
    for a, b, c in mesh.triangulate():
        va, vb, vc = mesh.verts[a], mesh.verts[b], mesh.verts[c]
        try:
            nx, ny, nz = tri_normal(va, vb, vc)
        except ValueError:
            # Degenerate facet: STL allows a zero normal, readers fall back to the
            # winding. Mesh.validate() reports these before export.
            nx = ny = nz = 0.0
        lines.append(f"  facet normal {nx:.6e} {ny:.6e} {nz:.6e}")
        lines.append("    outer loop")
        for v in (va, vb, vc):
            lines.append(f"      vertex {v[0]:.6e} {v[1]:.6e} {v[2]:.6e}")
        lines.append("    endloop")
        lines.append("  endfacet")
    lines.append(f"endsolid {mesh.name}")
    with open(path, "w", encoding="ascii", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    return path


def read_ascii(path):
    """Return (vertices, triangles) as plain tuples, preserving duplicate vertices."""
    verts, tris, cur = [], [], []
    with open(path, "r", encoding="ascii") as fh:
        for raw in fh:
            parts = raw.split()
            if not parts:
                continue
            if parts[0] == "vertex":
                verts.append((float(parts[1]), float(parts[2]), float(parts[3])))
                cur.append(len(verts) - 1)
                if len(cur) == 3:
                    tris.append(tuple(cur))
                    cur = []
    return verts, tris
