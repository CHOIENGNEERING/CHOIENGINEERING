"""Watertightness (manifold) checks over triangulated connectivity.

Edge counting itself lives in :mod:`mesh.mesh` (the kernel's single exit for
triangle topology); this module only turns the counts into a report.
"""

from mesh.mesh import edge_counts as _kernel_edge_counts


def edge_counts(mesh):
    """Count undirected edges across triangles. Keys are sorted vertex-index pairs."""
    return _kernel_edge_counts(mesh.triangulate())


def report(mesh):
    counts = edge_counts(mesh)
    boundary = [e for e, n in counts.items() if n == 1]
    nonmanifold = [e for e, n in counts.items() if n > 2]
    return {
        "name": mesh.name,
        "verts": len(mesh.verts),
        "faces": len(mesh.faces),
        "tris": len(mesh.triangulate()),
        "edges": len(counts),
        "boundary_edges": len(boundary),
        "nonmanifold_edges": len(nonmanifold),
        "watertight": not boundary and not nonmanifold,
        "volume": round(mesh.volume(), 6),
    }


def is_watertight(mesh):
    return report(mesh)["watertight"]
