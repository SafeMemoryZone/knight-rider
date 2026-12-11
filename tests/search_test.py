"""Run with: python3 tests/search_test.py build/Knightrider."""

import argparse
from pathlib import Path
import subprocess
import threading
import unittest


class SearchTest(unittest.TestCase):
    def search(self, position, limits, options=""):
        with subprocess.Popen([str(BINARY)], stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              text=True) as proc:
            timer = threading.Timer(5, proc.kill)
            timer.start()
            try:
                proc.stdin.write(f"{options}position {position}\ngo {limits}\n")
                proc.stdin.flush()
                lines = []
                for line in proc.stdout:
                    lines.append(line.strip())
                    if line.startswith("bestmove "):
                        break
                if proc.poll() is None:
                    proc.stdin.write("quit\n")
                    proc.stdin.flush()
                proc.wait(timeout=5)
                self.assertEqual(proc.returncode, 0, proc.stderr.read())
                self.assertTrue(lines[-1].startswith("bestmove "), lines)
                return lines
            finally:
                timer.cancel()
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()

    def test_completed_depth_reports_statistics_and_pv(self):
        lines = self.search("startpos", "depth 3")
        reports = [line.split() for line in lines if line.startswith("info depth ")]
        self.assertEqual([int(row[2]) for row in reports], [1, 2, 3])
        previous_nodes = 0
        for row in reports:
            self.assertEqual(row[3:5], ["score", "cp"])
            int(row[5])
            nodes, elapsed, nps = (int(row[row.index(key) + 1]) for key in ("nodes", "time", "nps"))
            self.assertGreater(nodes, previous_nodes)
            self.assertGreaterEqual(elapsed, 0)
            self.assertEqual(nps, nodes * 1000 // max(1, elapsed))
            pv = row[row.index("pv") + 1:]
            self.assertTrue(pv)
            # The engine validates the entire emitted line when replayed as UCI moves.
            replay = subprocess.run([str(BINARY)], input="debug on\nposition startpos moves " +
                                    " ".join(pv) + "\nisready\nquit\n", text=True,
                                    capture_output=True, timeout=5)
            self.assertEqual(replay.returncode, 0)
            self.assertNotIn("illegal", replay.stdout)
            previous_nodes = nodes
        self.assertEqual(lines[-1].split()[1], reports[-1][reports[-1].index("pv") + 1])

    def test_ponder_reply(self):
        lines = self.search("startpos", "depth 3", "setoption name Ponder value true\n")
        result = lines[-1].split()
        self.assertEqual(len(result), 4)
        self.assertEqual(result[2], "ponder")
        pv = lines[-2].split(" pv ")[1].split()
        self.assertEqual([result[1], result[3]], pv[:2])

    def test_ponder_can_be_disabled(self):
        lines = self.search("startpos", "depth 3", "setoption name Ponder value true\n"
                            "setoption name Ponder value false\n")
        self.assertEqual(len(lines[-1].split()), 2)

    def test_terminal_positions(self):
        for fen in ("7k/6Q1/6K1/8/8/8/8/8 b - - 0 1",
                    "7k/5Q2/6K1/8/8/8/8/8 b - - 0 1"):
            with self.subTest(fen=fen):
                self.assertEqual(self.search("fen " + fen, "depth 2")[-1], "bestmove 0000")

    def test_searchmoves_restricts_result(self):
        self.assertEqual(self.search("startpos", "depth 2 searchmoves e2e4")[-1],
                         "bestmove e2e4")

    def test_mate_score(self):
        lines = self.search("fen 7k/5Q2/6K1/8/8/8/8/8 w - - 0 1", "depth 2")
        self.assertTrue(any("score mate 1 " in line for line in lines), lines)

    def test_late_move_reductions_reach_depth_five_within_node_budget(self):
        # Full-width search needs over 74,000 nodes for this position at depth five.
        lines = self.search("startpos", "depth 5 nodes 50000")
        self.assertIn("info depth 5 score cp 30 ", lines[-2])
        self.assertEqual(lines[-1], "bestmove b1c3")

    def test_deep_search_finds_quiet_mating_move(self):
        lines = self.search("fen 7k/8/8/4K3/8/8/8/3Q4 w - - 0 1", "depth 5")
        self.assertIn("info depth 5 score mate 3 ", lines[-2])
        self.assertEqual(lines[-1], "bestmove e5f6")

    def test_deep_search_preserves_mating_underpromotion(self):
        lines = self.search("fen 7k/P7/6K1/8/8/8/8/8 w - - 0 1", "depth 5")
        self.assertIn("info depth 5 score mate 1 ", lines[-2])
        self.assertEqual(lines[-1], "bestmove a7a8r")

    def test_interrupted_iteration_reports_matching_pv_and_bound(self):
        position = ("fen r1bqkb1r/pppp1ppp/2n2n2/4p3/4P3/2N2N2/"
                    "PPPP1PPP/R1BQKB1R w KQkq - 4 4")
        lines = self.search(position, "nodes 20000")
        report = lines[-2].split()
        self.assertIn("lowerbound", report)
        self.assertEqual(int(report[report.index("nodes") + 1]), 20000)
        self.assertEqual(lines[-1].split()[1], report[report.index("pv") + 1])

    def test_pv_stops_at_fifty_move_draw(self):
        lines = self.search("fen 7k/8/8/4K3/8/8/8/3R4 w - - 96 1", "depth 8")
        for line in lines:
            if " pv " in line:
                self.assertLessEqual(len(line.split(" pv ")[1].split()), 4)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    BINARY = parser.parse_args().binary.resolve()
    unittest.main(argv=[__file__])
