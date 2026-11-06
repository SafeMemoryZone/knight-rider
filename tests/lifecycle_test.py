"""Run with: python3 tests/lifecycle_test.py build/Knightrider."""

import argparse
from pathlib import Path
import subprocess
import unittest


class LifecycleTest(unittest.TestCase):
    def run_engine(self, commands):
        result = subprocess.run(
            [str(BINARY)], input=commands, text=True, capture_output=True, timeout=5
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_eof_without_search(self):
        self.assertIn("readyok", self.run_engine("isready\n"))

    def test_eof_with_infinite_search(self):
        output = self.run_engine("position startpos\ngo infinite\n")
        self.assertEqual(output.count("bestmove "), 1)

    def test_quit_with_infinite_search(self):
        output = self.run_engine("position startpos\ngo infinite\nquit\n")
        self.assertEqual(output.count("bestmove "), 1)

    def test_stop_then_eof(self):
        output = self.run_engine("position startpos\ngo infinite\nstop\n")
        self.assertEqual(output.count("bestmove "), 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    args = parser.parse_args()
    BINARY = args.binary.resolve()
    unittest.main(argv=[__file__])
