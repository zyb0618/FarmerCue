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
