import unittest

from mesh import manifold
from mesh.bevel import chamfer_box


def expected_volume(w, d, h, r):
    return w * d * h - 4 * (r * r / 2.0) * h


class TestChamferBox(unittest.TestCase):
    def test_volume_matches_spec(self):
        for size, r in [((60.0, 30.0, 8.0), 2.0), ((20.0, 12.0, 8.0), 1.0),
                        ((10.0, 10.0, 4.0), 4.99)]:
            m = chamfer_box(size, r)
            self.assertAlmostEqual(m.volume(), expected_volume(*size, r), delta=1e-6)

    def test_watertight_and_valid(self):
        m = chamfer_box((60.0, 30.0, 8.0), 2.0)
        rep = manifold.report(m)
        self.assertTrue(rep["watertight"], rep)
        self.assertEqual(rep["boundary_edges"], 0)
        self.assertEqual(m.validate(), [])

    def test_bounds_match_enclosing_box(self):
        m = chamfer_box((60.0, 30.0, 8.0), 2.0)
        self.assertEqual(m.bounds(), ((-30.0, -15.0, -4.0), (30.0, 15.0, 4.0)))

    def test_segments_do_not_change_silhouette(self):
        base = chamfer_box((60.0, 30.0, 8.0), 2.0)
        for segments in (2, 5):
            m = chamfer_box((60.0, 30.0, 8.0), 2.0, segments=segments)
            self.assertTrue(manifold.is_watertight(m), segments)
            self.assertEqual(m.validate(), [], segments)
            self.assertEqual(m.bounds(), base.bounds(), segments)
            self.assertAlmostEqual(m.volume(), base.volume(), places=6)

    def test_rejects_out_of_range(self):
        for r in (0.0, -1.0, 15.0, 20.0):
            with self.assertRaises(ValueError):
                chamfer_box((60.0, 30.0, 8.0), r)
        for segments in (0, -2):
            with self.assertRaises(ValueError):
                chamfer_box((60.0, 30.0, 8.0), 2.0, segments=segments)


if __name__ == "__main__":
    unittest.main()
