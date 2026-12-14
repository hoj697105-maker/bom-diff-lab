import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).parent


class CLI(unittest.TestCase):
    def run_cli(self, old, new):
        return subprocess.run([sys.executable, str(ROOT / "bomdiff.py"), str(old), str(new)],
                              capture_output=True, text=True)

    def test_example(self):
        out = self.run_cli(ROOT / "examples/old.csv", ROOT / "examples/new.csv")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout, (ROOT / "examples/expected.csv").read_text())

    def test_invalid_inputs(self):
        for row in ("A,1,PCS\nA,2,PCS\n", "A,NaN,PCS\n", "A,-1,PCS\n", "A,1,\n"):
            with self.subTest(row=row), tempfile.TemporaryDirectory() as tmp:
                path = pathlib.Path(tmp) / "bad.csv"
                path.write_text("part,quantity,unit\n" + row)
                out = self.run_cli(path, ROOT / "examples/new.csv")
                self.assertEqual(out.returncode, 2)
                self.assertEqual(out.stdout, "")

    def test_formula_escaping(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "new.csv"
            path.write_text("part,quantity,unit\n=DEMO,1,PCS\n")
            out = self.run_cli(ROOT / "examples/old.csv", path)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertIn("'=DEMO,ADDED", out.stdout)


if __name__ == "__main__":
    unittest.main()
