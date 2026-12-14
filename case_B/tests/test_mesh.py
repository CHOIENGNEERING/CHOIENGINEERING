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


if __name__ == "__main__":
    unittest.main()
