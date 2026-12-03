"""Exercise provenance checks against a real checkout and a different commit."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "verify_source_checkout.py"


class SourceCheckoutTests(unittest.TestCase):
    def test_exact_head_passes_and_a_different_committed_revision_fails(self):
        with tempfile.TemporaryDirectory() as root:
            def git(*args):
                return subprocess.check_output(["git", *args], cwd=root, text=True).strip()

            git("init", "-q")
            git("-c", "user.name=ScratchPad CI", "-c", "user.email=ci@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-qm", "First")
            first = git("rev-parse", "HEAD")
            git("-c", "user.name=ScratchPad CI", "-c", "user.email=ci@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-qm", "Second")
            second = git("rev-parse", "HEAD")
            for supplied, expected in ((second, None), (first, "Checkout/source mismatch"),
                                       ("HEAD", "Expected a full Git commit SHA")):
                with self.subTest(supplied=supplied):
                    result = subprocess.run([sys.executable, str(SCRIPT), supplied],
                                            cwd=root, text=True, capture_output=True)
                    if expected is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(result.stdout.strip(), second)
                    else:
                        self.assertEqual(result.returncode, 1)
                        self.assertIn(expected, result.stderr)


if __name__ == "__main__":
    unittest.main()
