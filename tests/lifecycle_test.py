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

    def test_zero_nodes_has_legal_fallback(self):
        output = self.run_engine("position startpos\ngo nodes 0\n")
        self.assertRegex(output, r"bestmove (?:[a-h]2[a-h][34]|[bg]1[achf]3)")

    def test_hash_changes_during_search(self):
        output = self.run_engine(
            "debug on\nposition startpos\ngo infinite\n"
            "setoption name Hash value 513\ngo infinite\n"
            "setoption name Clear Hash\nisready\n"
        )
        self.assertIn("TT resized to 512 MiB", output)
        self.assertIn("TT cleared", output)
        self.assertIn("readyok", output)
        self.assertEqual(output.count("bestmove "), 2)

    def test_ponder_waits_for_hit(self):
        self.check_ponder("nodes 0", "ponderhit")

    def test_ponder_hit_starts_clock(self):
        self.check_ponder("movetime 80", "ponderhit")

    def test_ponder_stop_releases_result(self):
        self.check_ponder("nodes 0", "stop")

    def check_ponder(self, limits, command):
        import queue
        import threading

        with subprocess.Popen([str(BINARY)], stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              text=True) as proc:
            lines = queue.Queue()
            reader = threading.Thread(target=lambda: [lines.put(line) for line in proc.stdout
                                                      if not line.startswith("info ")])
            reader.start()
            try:
                proc.stdin.write(f"position startpos\ngo ponder {limits}\nisready\n")
                proc.stdin.flush()
                self.assertEqual(lines.get(timeout=5).strip(), "readyok")
                with self.assertRaises(queue.Empty):
                    lines.get(timeout=0.1)
                proc.stdin.write(command + "\n")
                proc.stdin.flush()
                self.assertRegex(lines.get(timeout=5), r"^bestmove (?!0000)")
            finally:
                proc.stdin.write("quit\n")
                proc.stdin.flush()
                proc.wait(timeout=5)
                reader.join(timeout=5)
            self.assertEqual(proc.returncode, 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    args = parser.parse_args()
    BINARY = args.binary.resolve()
    unittest.main(argv=[__file__])
