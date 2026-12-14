# Geometry notes

## Winding convention

Every face is counter-clockwise when viewed from **outside** the solid. This makes
`Mesh.volume()` positive and guarantees STL normals point outward. If a new primitive
comes out inside-out you will see a negative volume and the STL will shade inverted in
any viewer.

## Faces are n-gons

Faces are stored as index tuples of any length >= 3. Only `triangulate()` assumes the
face is convex (fan from the first vertex). Curved features therefore have to be built
as several planar facets rather than one polygon with a curve in it.

## Chamfer

Status: **implemented** in `mesh/bevel.py::chamfer_box`, which extrudes the octagonal
outline with `primitives.prism`.

Specification, agreed with the mechanical team:

- The four vertical (Z-parallel) edges of the box are replaced by 45-degree chamfers.
- `r` is the leg length measured along X and along Y from the sharp corner, so an
  `r = 2.0` chamfer removes a 2x2 mm triangular prism from each of the four vertical
  corners.
- Height is unchanged; the top and bottom faces become octagons.
- Valid range: `0 < r < min(width, depth) / 2`. Outside that range raise `ValueError`.
- `segments = 1` is a single flat facet (a true 45-degree cut). `segments > 1` splits
  the same cut into that many coplanar facets; it must not change the silhouette.
- The result must be watertight: every edge shared by exactly two triangles.
- An octagonal prism is the obvious implementation — `primitives.prism` already does
  exactly this given a profile. Do not build the solid by boolean-subtracting
  triangles from the six box quads; there is no boolean engine in this kernel.

## Volume check

`chamfer_box(size, r)` must satisfy, to within 1e-6:

    volume = w*d*h - 4 * (r*r/2) * h

i.e. the chamfer removes one right triangle of legs `r` from each vertical corner, over
the full height. This is the cheapest independent check that the outline is actually
octagonal and not, say, square.
