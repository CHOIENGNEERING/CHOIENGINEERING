"""Polygon mesh container: vertices plus n-gon faces, with fan triangulation.

This module is the single public exit for triangle geometry. Triangle normals,
areas, edge topology and profile extrusion are implemented exactly once, here;
``vec3`` stays a dumb vector-math layer, and no other module in the kernel is
allowed to re-derive a normal or re-count triangle edges by hand.
"""

from mesh import vec3

# Below this |ab x ac| a triangle is treated as degenerate (zero area).
DEGENERATE_EPS = 1e-12


# ---------------------------------------------------------------- 三角形几何
def tri_area2(va, vb, vc):
    """Twice the area of triangle (va, vb, vc) = |(vb - va) x (vc - va)|."""
    return vec3.length(vec3.cross(vec3.sub(vb, va), vec3.sub(vc, va)))


def tri_normal(va, vb, vc):
    """Unit normal of triangle (va, vb, vc), outward for right-hand winding.

    Raises:
        ValueError: when the triangle is degenerate (zero area).
    """
    n = vec3.cross(vec3.sub(vb, va), vec3.sub(vc, va))
    length = vec3.length(n)
    if length < DEGENERATE_EPS:
        raise ValueError("degenerate triangle: zero-area normal")
    return vec3.scale(n, 1.0 / length)


def triangle_edges(tri):
    """Undirected (low, high) vertex-index pairs of one triangle."""
    a, b, c = tri
    return tuple((i, j) if i < j else (j, i) for i, j in ((a, b), (b, c), (c, a)))


def edge_counts(tris):
    """Count undirected edges across triangles. Keys are sorted index pairs."""
    counts = {}
    for tri in tris:
        for key in triangle_edges(tri):
            counts[key] = counts.get(key, 0) + 1
    return counts


class Mesh:
    def __init__(self, verts=None, faces=None, name="mesh"):
        self.verts = [tuple(float(c) for c in v) for v in (verts or [])]
        self.faces = [tuple(int(i) for i in f) for f in (faces or [])]
        self.name = name

    def add_vertex(self, v):
        self.verts.append(tuple(float(c) for c in v))
        return len(self.verts) - 1

    def add_face(self, idx):
        idx = tuple(int(i) for i in idx)
        if len(idx) < 3:
            raise ValueError("face needs at least 3 vertices")
        self.faces.append(idx)
        return len(self.faces) - 1

    def translate(self, d):
        self.verts = [vec3.add(v, d) for v in self.verts]

    def bounds(self):
        if not self.verts:
            return None
        xs = [v[0] for v in self.verts]
        ys = [v[1] for v in self.verts]
        zs = [v[2] for v in self.verts]
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))

    def triangulate(self):
        """Fan-triangulate every face. Assumes faces are convex (true for this kernel)."""
        tris = []
        for f in self.faces:
            for k in range(1, len(f) - 1):
                tris.append((f[0], f[k], f[k + 1]))
        return tris

    def edge_counts(self):
        """Undirected edge -> shared-triangle count over this mesh."""
        return edge_counts(self.triangulate())

    def tri_normal(self, a, b, c):
        """Unit normal of the triangle formed by vertex indices a, b, c."""
        return tri_normal(self.verts[a], self.verts[b], self.verts[c])

    def volume(self):
        """Signed volume via the divergence theorem; positive when winding is outward."""
        total = 0.0
        for a, b, c in self.triangulate():
            va, vb, vc = self.verts[a], self.verts[b], self.verts[c]
            total += vec3.dot(va, vec3.cross(vb, vc)) / 6.0
        return total

    def validate(self):
        """Return a list of structural problems; empty list means the data is self-consistent."""
        problems = []
        n = len(self.verts)
        for i, f in enumerate(self.faces):
            for idx in f:
                if idx < 0 or idx >= n:
                    problems.append(f"face {i}: vertex index {idx} out of range (n={n})")
            if len(set(f)) != len(f):
                problems.append(f"face {i}: repeated vertex index")
        for a, b, c in self.triangulate():
            if any(idx < 0 or idx >= n for idx in (a, b, c)):
                continue  # already reported as out of range
            if tri_area2(self.verts[a], self.verts[b], self.verts[c]) < DEGENERATE_EPS:
                problems.append(f"degenerate triangle {a},{b},{c}")
        return problems

    def __repr__(self):
        return f"<Mesh {self.name}: {len(self.verts)} verts, {len(self.faces)} faces>"


# ---------------------------------------------------------------- 挤出（公共出口）
def extrude_profile(profile, height, layers=1, center=(0.0, 0.0, 0.0), name="prism"):
    """Extrude a closed counter-clockwise XY profile along +Z in *layers* slices.

    The caps stay n-gons and every side is a quad, so slicing in Z (not along the
    profile) splits a chamfer into coplanar facets without putting collinear
    vertices on the cap outlines, where fan triangulation would make zero-area
    triangles.

    Args:
        profile: list of (x, y) points, CCW, closed (last point != first).
        height: total extrusion height along Z.
        layers: number of Z-slices; 1 is a plain prism.
        center: translation applied to the finished solid.
        name: mesh name.

    Returns:
        Mesh

    Raises:
        ValueError: profile shorter than 3 points, or layers < 1.
    """
    h = float(height)
    n = len(profile)
    if n < 3:
        raise ValueError("profile needs at least 3 points")
    layers = int(layers)
    if layers < 1:
        raise ValueError("layers must be an integer >= 1")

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
