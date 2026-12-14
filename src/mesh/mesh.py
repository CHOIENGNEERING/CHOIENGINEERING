"""Polygon mesh container: vertices plus n-gon faces, with fan triangulation."""

from mesh import vec3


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
        for i, (a, b, c) in enumerate(self.triangulate()):
            if any(idx < 0 or idx >= n for idx in (a, b, c)):
                continue  # already reported as out of range
            area2 = vec3.length(vec3.cross(vec3.sub(self.verts[b], self.verts[a]),
                                           vec3.sub(self.verts[c], self.verts[a])))
            if area2 < 1e-12:
                problems.append(f"degenerate triangle {a},{b},{c}")
        return problems

    def __repr__(self):
        return f"<Mesh {self.name}: {len(self.verts)} verts, {len(self.faces)} faces>"
