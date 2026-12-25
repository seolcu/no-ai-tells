"""Run with: python3 -m unittest discover -s tests"""
import json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = ["01-ko-notes-edit", "02-ko-script-edit", "03-en-readme-edit"]


class PrepareReview(unittest.TestCase):
    def test_running_again_keeps_the_ab_order(self):
        with tempfile.TemporaryDirectory() as d:
            raw = Path(d) / "raw"
            raw.mkdir()
            for cid in CASES:
                for side in ("baseline", "treatment"):
                    (raw / f"{cid}__{side}.md").write_text(side, encoding="utf-8")
            orders = []
            for seed in range(4):
                subprocess.run([sys.executable, str(ROOT / "evals/scripts/prepare_review.py"), d, "--seed", str(seed)],
                               check=True, capture_output=True)
                orders.append(json.loads((Path(d) / "mapping.json").read_text(encoding="utf-8"))["cases"])
            self.assertEqual(set(orders[0]), set(CASES))
            for order in orders[1:]:
                self.assertEqual(order, orders[0])


if __name__ == "__main__":
    unittest.main()
