# Changelog

## Unreleased
- `bevel.chamfer_box()` implemented: box with 45-degree chamfers on the four vertical
  edges, built on `primitives.prism`. `cli.py --chamfer` now produces the solid.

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
