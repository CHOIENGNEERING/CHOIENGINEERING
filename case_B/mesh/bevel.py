"""Edge bevels. See docs/geometry.md#chamfer for the agreed specification."""

from mesh.mesh import Mesh


def _profile(w, d, r, segments):
    """Octagonal XY outline (counter-clockwise) with every chamfer edge split
    into ``segments`` coplanar facets. Extra points on a chamfer edge are
    collinear by construction, so the silhouette is unchanged."""
    x0, x1 = -w / 2.0, w / 2.0
    y0, y1 = -d / 2.0, d / 2.0
    p = [
        (x1 - r, y0),  # bottom edge
        (x1, y0 + r),  # -- chamfer (bottom-right)
        (x1, y1 - r),  # right edge
        (x1 - r, y1),  # -- chamfer (top-right)
        (x0 + r, y1),  # top edge
        (x0, y1 - r),  # -- chamfer (top-left)
        (x0, y0 + r),  # left edge
        (x0 + r, y0),  # -- chamfer (bottom-left)
    ]
    is_chamfer = [True, False, True, False, True, False, True, False]

    out = []
    for i in range(8):
        out.append(p[i])
        if is_chamfer[i] and segments > 1:
            ax, ay = p[i]
            nx, ny = p[(i + 1) % 8]
            for k in range(1, segments):
                t = k / float(segments)
                out.append((ax + (nx - ax) * t, ay + (ny - ay) * t))
    return out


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
    w, d, h = (float(v) for v in size)
    r = float(r)
    if not (0.0 < r < min(w, d) / 2.0):
        raise ValueError("chamfer leg r must satisfy 0 < r < min(width, depth) / 2")
    segments = int(segments)
    if segments < 1:
        raise ValueError("segments must be >= 1")

    prof = _profile(w, d, r, segments)
    n = len(prof)
    z0, z1 = -h / 2.0, h / 2.0

    verts = [(x, y, z0) for x, y in prof]
    verts += [(x, y, z1) for x, y in prof]
    cb = len(verts)  # bottom centroid
    verts.append((0.0, 0.0, z0))
    ct = len(verts)  # top centroid
    verts.append((0.0, 0.0, z1))

    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces.append((cb, j, i))            # bottom cap (outward -Z)
        faces.append((ct, i + n, j + n))    # top cap    (outward +Z)
        faces.append((i, j, j + n, i + n))  # side wall  (outward)

    m = Mesh(verts, faces, name="chamfer_box")
    m.translate(center)
    return m
