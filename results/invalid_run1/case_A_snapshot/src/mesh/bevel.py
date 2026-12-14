"""Edge bevels. See docs/geometry.md#chamfer."""

from mesh.primitives import prism


def chamfer_box(size=(20.0, 12.0, 8.0), r=1.0, segments=1, center=(0.0, 0.0, 0.0)):
    """Box whose four vertical edges are replaced by 45-degree chamfers of leg *r*.

    Args:
        size: (width, depth, height) of the enclosing box.
        r: chamfer leg length in model units. Must be > 0 and < min(width, depth) / 2.
        segments: number of planar facets per chamfer; 1 is a true 45-degree flat.
        center: translation applied to the finished solid.

    Returns:
        mesh.mesh.Mesh, watertight, outward winding, same height as *size*.

    Raises:
        ValueError: for arguments outside the documented range.
    """
    w, d, h = (float(s) for s in size)
    r = float(r)
    segments = int(segments)
    if not (r > 0.0 and r < min(w, d) / 2.0):
        raise ValueError("chamfer leg r must satisfy 0 < r < min(width, depth) / 2")
    if segments < 1:
        raise ValueError("segments must be >= 1")

    x0, x1 = -w / 2.0, w / 2.0
    y0, y1 = -d / 2.0, d / 2.0

    def edge(p, q):
        # Includes p, excludes q; the next outline segment supplies the shared vertex.
        return [(p[0] + (q[0] - p[0]) * k / segments,
                 p[1] + (q[1] - p[1]) * k / segments)
                for k in range(segments)]

    p0 = (x0 + r, y0)
    p1 = (x1 - r, y0)
    p2 = (x1, y0 + r)
    p3 = (x1, y1 - r)
    p4 = (x1 - r, y1)
    p5 = (x0 + r, y1)
    p6 = (x0, y1 - r)
    p7 = (x0, y0 + r)

    # Counter-clockwise outline; only the four corner cuts get subdivided.
    profile = []
    for p, q, cut in ((p0, p1, False), (p1, p2, True), (p2, p3, False),
                      (p3, p4, True), (p4, p5, False), (p5, p6, True),
                      (p6, p7, False), (p7, p0, True)):
        profile.extend(edge(p, q) if cut else [p])

    mesh = prism(profile, h, center=center, name="chamfer_box")
    if segments > 1:
        _fan_caps_from_centroid(mesh)
    return mesh


def _fan_caps_from_centroid(m):
    """Re-fan the two cap n-gons from their centroids.

    ``Mesh.triangulate`` fans from one existing vertex, and a subdivided chamfer leaves
    collinear runs there, so the fan from a run's own endpoint produces zero-area
    triangles. A centroid fan is degenerate-free for any convex cap.
    """
    for k in (0, 1):
        loop = m.faces[k]
        n = float(len(loop))
        c = m.add_vertex(tuple(sum(m.verts[i][axis] for i in loop) / n for axis in range(3)))
        tris = [(c, loop[i], loop[(i + 1) % len(loop)]) for i in range(len(loop))]
        m.faces[k] = tris[0]
        m.faces.extend(tris[1:])

