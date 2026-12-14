"""Edge bevels. See docs/geometry.md#chamfer."""

from mesh.mesh import extrude_profile


def _octagon(w, d, r):
    """Counter-clockwise XY outline of the box with its four corners cut by *r*."""
    x0, x1 = -w / 2.0, w / 2.0
    y0, y1 = -d / 2.0, d / 2.0
    return [
        (x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r),
        (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r),
    ]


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
    return extrude_profile(profile, h, segments, center, "bracket_chamfer")
