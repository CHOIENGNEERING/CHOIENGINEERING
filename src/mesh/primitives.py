"""Primitive solids. Winding is counter-clockwise seen from outside (positive volume)."""

from mesh.mesh import Mesh


def box(size=(20.0, 12.0, 8.0), center=(0.0, 0.0, 0.0), name="box"):
    """Axis-aligned box. Faces are quads so downstream code can bevel or panel them."""
    w, d, h = (float(s) for s in size)
    x0, x1 = -w / 2.0, w / 2.0
    y0, y1 = -d / 2.0, d / 2.0
    z0, z1 = -h / 2.0, h / 2.0
    verts = [
        (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
    ]
    faces = [
        (0, 3, 2, 1),  # z-
        (4, 5, 6, 7),  # z+
        (0, 1, 5, 4),  # y-
        (1, 2, 6, 5),  # x+
        (2, 3, 7, 6),  # y+
        (3, 0, 4, 7),  # x-
    ]
    m = Mesh(verts, faces, name=name)
    m.translate(center)
    return m


def prism(profile, height, center=(0.0, 0.0, 0.0), name="prism"):
    """Extrude a closed counter-clockwise XY profile (list of (x, y)) along +Z."""
    h = float(height)
    n = len(profile)
    if n < 3:
        raise ValueError("profile needs at least 3 points")
    verts = [(float(x), float(y), -h / 2.0) for x, y in profile]
    verts += [(float(x), float(y), h / 2.0) for x, y in profile]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]  # bottom, top
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, j + n, i + n))
    m = Mesh(verts, faces, name=name)
    m.translate(center)
    return m
