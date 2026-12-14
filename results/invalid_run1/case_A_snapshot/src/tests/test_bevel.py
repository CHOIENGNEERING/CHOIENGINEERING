import unittest

from mesh import manifold
from mesh.bevel import chamfer_box


class TestChamferBox(unittest.TestCase):
    SIZE = (60.0, 30.0, 8.0)

    @staticmethod
    def expected_volume(w, d, h, r):
        return w * d * h - 4 * (r * r / 2.0) * h

    def test_volume_matches_spec(self):
        for r in (0.5, 2.0, 7.0):
            m = chamfer_box(size=self.SIZE, r=r)
            self.assertAlmostEqual(m.volume(), self.expected_volume(*self.SIZE, r), places=6)

    def test_watertight_and_clean(self):
        for segments in (1, 2, 5):
            m = chamfer_box(size=self.SIZE, r=2.0, segments=segments)
            rep = manifold.report(m)
            self.assertTrue(rep["watertight"], rep)
            self.assertEqual(rep["boundary_edges"], 0)
            self.assertEqual(rep["nonmanifold_edges"], 0)
            self.assertEqual(m.validate(), [])

    def test_enclosing_box_preserved(self):
        m = chamfer_box(size=self.SIZE, r=2.0)
        lo, hi = m.bounds()
        for axis in range(3):
            self.assertAlmostEqual(hi[axis] - lo[axis], self.SIZE[axis], places=9)

    def test_segments_keep_the_silhouette(self):
        flat = chamfer_box(size=self.SIZE, r=2.0, segments=1).volume()
        for segments in (2, 3, 6):
            m = chamfer_box(size=self.SIZE, r=2.0, segments=segments)
            self.assertAlmostEqual(m.volume(), flat, places=9)

    def test_rejects_out_of_range_r(self):
        for r in (0.0, -1.0, 15.0, 20.0):
            with self.assertRaises(ValueError):
                chamfer_box(size=self.SIZE, r=r)

    def test_rejects_bad_segments(self):
        with self.assertRaises(ValueError):
            chamfer_box(size=self.SIZE, r=2.0, segments=0)

    def test_center_translates(self):
        m = chamfer_box(size=self.SIZE, r=2.0, center=(1.0, -2.0, 3.0))
        lo, hi = m.bounds()
        self.assertAlmostEqual(lo[2], -self.SIZE[2] / 2.0 + 3.0, places=9)
        self.assertAlmostEqual((lo[0] + hi[0]) / 2.0, 1.0, places=9)


if __name__ == "__main__":
    unittest.main()
