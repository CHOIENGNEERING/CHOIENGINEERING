import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(*args):
    return subprocess.run([sys.executable, os.path.join(HERE, "cli.py"), *args],
                          cwd=HERE, capture_output=True, text=True)


class TestCli(unittest.TestCase):
    def test_plain_bracket_is_watertight(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "bracket.stl")
            r = run("--out", out, "--json")
            self.assertEqual(r.returncode, 0, r.stderr)
            rep = json.loads(r.stdout)
            self.assertTrue(rep["watertight"], rep)
            self.assertTrue(os.path.exists(out))

    def test_bad_size_exits_nonzero(self):
        r = run("--size", "not,a,size")
        self.assertNotEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
