import unittest

from mesh import manifold
from mesh.primitives import box, prism


class TestPrimitives(unittest.TestCase):
    def test_box_topology(self):
        m = box((10, 6, 4))
        self.assertEqual(len(m.verts), 8)
        self.assertEqual(len(m.faces), 6)
        self.assertEqual(len(m.triangulate()), 12)

    def test_box_volume_positive_and_exact(self):
        m = box((10, 6, 4))
        self.assertAlmostEqual(m.volume(), 240.0, places=9)

    def test_box_watertight(self):
        rep = manifold.report(box((10, 6, 4)))
        self.assertTrue(rep["watertight"], rep)
        self.assertEqual(rep["boundary_edges"], 0)

    def test_box_validate_clean(self):
        self.assertEqual(box((10, 6, 4)).validate(), [])

    def test_prism_hexagon_watertight(self):
        import math
        prof = [(math.cos(2 * math.pi * i / 6), math.sin(2 * math.pi * i / 6)) for i in range(6)]
        m = prism(prof, 5.0)
        self.assertEqual(len(m.faces), 8)
        self.assertTrue(manifold.is_watertight(m))

    def test_prism_rejects_short_profile(self):
        with self.assertRaises(ValueError):
            prism([(0, 0), (1, 0)], 3.0)


if __name__ == "__main__":
    unittest.main()
