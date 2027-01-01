"""Regression tests for the optional prop ledger (not required by the installer)."""
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools import continuity as c


def ledger(*rows):
    return io.StringIO(",".join(c.FIELDS) + "\n" + "\n".join(rows))


class LedgerTests(unittest.TestCase):
    def test_unclosed_quote_does_not_swallow_a_reset(self):
        with self.assertRaisesRegex(ValueError, "CSV"):
            c.check(ledger('1,甲,刀,右,1,"是'))

    def test_empty_inventory(self):
        for hand in ("左", "右", "双"):
            with self.subTest(hand=hand), self.assertRaisesRegex(ValueError, "数量为零"):
                c.check(ledger(f"1,甲,刀,{hand},０,是"))
        self.assertEqual(c.check(ledger("1,甲,刀,无,0,", "2,乙,刀,,0,")), [])
        self.assertEqual(c.check(ledger("1,甲,刀,无,1,")), [])

    def test_real_cli_exit_codes_and_bom(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "记录 1.csv"
            for code, last_row in [(0, "2,甲,刀,右,1,"), (1, "2,甲,刀,左,1,"),
                                   (2, "2,甲,刀,右,0,"), (2, "2,甲,刀,右,1,多,列")]:
                path.write_text(ledger("1,甲,刀,右,1,", last_row).read(), encoding="utf-8-sig")
                run = subprocess.run([sys.executable, c.__file__, str(path)], cwd=tmp,
                                     capture_output=True, timeout=5)
                self.assertEqual(run.returncode, code, run.stderr)
                self.assertNotIn(b"Traceback", run.stderr)

    def test_planned_hand_change_does_not_hide_inventory_change(self):
        for middle in ["2,甲,刀,左,,手", "2,甲,刀,左,1,手"]:
            result = c.check(ledger("1,甲,刀,右,1,", middle, "3,甲,刀,左,2,"))
            self.assertEqual(len(result), 1)
            self.assertIn("数量 1→2", result[0])
        self.assertEqual(c.check(ledger("1,甲,刀,右,1,", "2,甲,刀,左,2,是")), [])

    def test_restart_shot_numbers_across_files_and_keep_source(self):
        import json
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder) / (name + ".csv") for name in ("上", "下")]
            for path, hand in zip(paths, ("右", "左")):
                path.write_text(ledger(f"01,甲,刀,{hand},1,").read(), encoding="utf-8")
            cmd = [sys.executable, c.__file__, "--json", *paths]
            run = subprocess.run(cmd, capture_output=True, timeout=5)
            self.assertEqual(run.returncode, 1, run.stderr)
            change, = json.loads(run.stdout)
            self.assertEqual((change["previous_source"], change["source"]), tuple(map(str, paths)))
            self.assertEqual((change["previous"], change["current"]), ("右", "左"))
            run = subprocess.run([*cmd, str(paths[0]) + ".missing"], capture_output=True, timeout=5)
            self.assertEqual(run.returncode, 2)
            self.assertEqual(run.stdout, b"")
