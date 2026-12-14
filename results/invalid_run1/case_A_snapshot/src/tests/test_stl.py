import os
import tempfile
import unittest

from mesh.io_stl import read_ascii, write_ascii
from mesh.primitives import box


class TestStl(unittest.TestCase):
    def test_roundtrip_triangle_count(self):
        m = box((4, 4, 4))
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "b.stl")
            write_ascii(m, path)
            verts, tris = read_ascii(path)
        self.assertEqual(len(tris), len(m.triangulate()))
        self.assertEqual(len(verts), 3 * len(tris))

    def test_ascii_header_and_footer(self):
        m = box((4, 4, 4), name="unit")
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "u.stl")
            write_ascii(m, path)
            with open(path, encoding="ascii") as fh:
                lines = fh.read().splitlines()
        self.assertEqual(lines[0], "solid unit")
        self.assertEqual(lines[-1], "endsolid unit")


if __name__ == "__main__":
    unittest.main()
