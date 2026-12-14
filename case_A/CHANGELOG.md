# Changelog

## Unreleased
- `bevel.chamfer_box()` implemented: the four vertical edges become 45-degree chamfers,
  built as an octagonal prism. `segments > 1` slices the cut in Z into coplanar facets
  without moving the silhouette. Range-checked; raises `ValueError` outside `0 < r < min(w,d)/2`.
- `cli.py --chamfer` now produces a watertight STL.

## 0.3.1
- `Mesh.volume()` added (signed volume via divergence theorem), used by the manifold
  report so an inside-out solid is obvious.
- `cli.py --json` prints the full manifold report.

## 0.3.0
- Faces are n-gons. `box()` now emits 6 quads instead of 12 triangles.
- `primitives.prism(profile, height)` added (general extruded polygon).
- `legacy_box` deprecated (AB3D-118): bottom face winding was inverted.

## 0.2.1
- Ascii STL writer no longer emits `-0.000000e+00` for axis-aligned normals.

## 0.2.0
- `manifold.report()`: boundary and non-manifold edge counts.
- Test suite moved to `unittest discover`.
