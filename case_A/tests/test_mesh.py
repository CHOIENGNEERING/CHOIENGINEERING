import unittest

from mesh.mesh import Mesh


class TestMesh(unittest.TestCase):
    def test_add_vertex_and_face(self):
        m = Mesh()
        for v in [(0, 0, 0), (1, 0, 0), (0, 1, 0)]:
            m.add_vertex(v)
        m.add_face((0, 1, 2))
        self.assertEqual(len(m.verts), 3)
        self.assertEqual(len(m.triangulate()), 1)

    def test_face_needs_three_vertices(self):
        m = Mesh([(0, 0, 0), (1, 0, 0)], [])
        with self.assertRaises(ValueError):
            m.add_face((0, 1))

    def test_triangulate_ngon(self):
        m = Mesh([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [(0, 1, 2, 3)])
        self.assertEqual(m.triangulate(), [(0, 1, 2), (0, 2, 3)])

    def test_bounds(self):
        m = Mesh([(0, 0, 0), (2, 3, 4)], [])
        self.assertEqual(m.bounds(), ((0, 0, 0), (2, 3, 4)))

    def test_validate_flags_bad_index(self):
        m = Mesh([(0, 0, 0), (1, 0, 0), (0, 1, 0)], [(0, 1, 9)])
        self.assertTrue(any("out of range" in p for p in m.validate()))

    def test_tri_normal_is_unit_and_rejects_degenerate(self):
        from mesh.mesh import tri_normal
        self.assertEqual(tri_normal((0, 0, 0), (1, 0, 0), (0, 1, 0)), (0.0, 0.0, 1.0))
        with self.assertRaises(ValueError):
            tri_normal((0, 0, 0), (1, 1, 1), (2, 2, 2))

    def test_edge_counts_via_kernel_exit(self):
        from mesh import manifold
        from mesh.mesh import edge_counts
        # two triangles sharing edge (0, 1): 5 undirected edges, one counted twice
        tris = [(0, 1, 2), (0, 1, 3)]
        counts = edge_counts(tris)
        self.assertEqual(counts[(0, 1)], 2)
        self.assertEqual(len(counts), 5)
        m = Mesh([(0, 0, 0), (1, 0, 0), (0, 1, 0)], [(0, 1, 2)])
        self.assertEqual(m.edge_counts(), {(0, 1): 1, (0, 2): 1, (1, 2): 1})
        self.assertEqual(manifold.edge_counts(m), m.edge_counts())

    def test_extrude_profile_matches_prism_and_slices(self):
        from mesh.mesh import extrude_profile
        from mesh.primitives import prism
        prof = [(0.0, 0.0), (2.0, 0.0), (2.0, 1.0), (0.0, 1.0)]
        one = extrude_profile(prof, 3.0)
        ref = prism(prof, 3.0)
        self.assertEqual(one.verts, ref.verts)
        self.assertEqual(one.faces, ref.faces)
        three = extrude_profile(prof, 3.0, layers=3)
        self.assertEqual(len(three.faces), len(one.faces) + 2 * len(prof))
        self.assertAlmostEqual(three.volume(), ref.volume(), places=9)
        with self.assertRaises(ValueError):
            extrude_profile(prof[:2], 3.0)
        with self.assertRaises(ValueError):
            extrude_profile(prof, 3.0, layers=0)


if __name__ == "__main__":
    unittest.main()
