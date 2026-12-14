"""Edge bevels. See docs/geometry.md#chamfer."""

from mesh.mesh import Mesh
from mesh.primitives import prism


def _octagon(w, d, r):
    """Counter-clockwise XY outline of the box with its four corners cut by *r*."""
    x0, x1 = -w / 2.0, w / 2.0
    y0, y1 = -d / 2.0, d / 2.0
    return [
        (x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r),
        (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r),
    ]


def _sliced_prism(profile, height, layers, center, name):
    """Extrude a CCW profile in *layers* coplanar Z-slices, keeping the caps as n-gons.

    Slicing in Z (rather than inserting points along the profile) is what lets
    *segments* > 1 split a chamfer into coplanar facets without putting collinear
    vertices on the cap outlines, where fan triangulation would make zero-area
    triangles.
    """
    h = float(height)
    n = len(profile)
    verts = []
    for j in range(layers + 1):
        z = -h / 2.0 + h * j / layers
        verts.extend((float(x), float(y), z) for x, y in profile)
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(layers * n, layers * n + n))]
    for j in range(layers):
        for i in range(n):
            k = (i + 1) % n
            faces.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
    m = Mesh(verts, faces, name=name)
    m.translate(center)
    return m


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
    if not (0.0 < r < min(w, d) / 2.0):
        raise ValueError(f"chamfer r must be in (0, {min(w, d) / 2.0}), got {r}")
    if int(segments) != segments or segments < 1:
        raise ValueError("segments must be an integer >= 1")
    segments = int(segments)

    profile = _octagon(w, d, r)
    if segments == 1:
        return prism(profile, h, center=center, name="bracket_chamfer")
    return _sliced_prism(profile, h, segments, center, "bracket_chamfer")
