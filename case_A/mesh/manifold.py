"""Watertightness (manifold) checks over triangulated connectivity."""


def edge_counts(mesh):
    """Count undirected edges across triangles. Keys are sorted vertex-index pairs."""
    counts = {}
    for a, b, c in mesh.triangulate():
        for i, j in ((a, b), (b, c), (c, a)):
            key = (i, j) if i < j else (j, i)
            counts[key] = counts.get(key, 0) + 1
    return counts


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
