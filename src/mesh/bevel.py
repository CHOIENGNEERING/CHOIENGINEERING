"""Edge bevels. One feature is still open — see docs/geometry.md#chamfer."""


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
        NotImplementedError: this feature has not been implemented yet.
        ValueError: for arguments outside the documented range.
    """
    raise NotImplementedError("chamfer_box: not implemented yet")
