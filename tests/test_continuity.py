"""Regression tests for the optional prop ledger (not required by the installer)."""
import io
import subprocess
import sys
import tempfile
import unittest
from itertools import permutations
from pathlib import Path

from tools import continuity as c


def ledger(*rows):
    return io.StringIO(",".join(c.FIELDS) + "\n" + "\n".join(rows))


class LedgerTests(unittest.TestCase):
    def test_planned_switch_in_reordered_spreadsheet(self):
        sample = Path(__file__).resolve().parents[1] / "examples/review/lantern.csv"
        header, *rows = sample.read_text(encoding="utf-8-sig").splitlines()
        for order in permutations(rows):
            with self.subTest(order=order):
                self.assertEqual(c.check([header, *order]), ["镜02→03 渡客 灯笼 手 左→右"])

    def test_numeric_order_preserves_labels_and_final_state_across_files(self):
        state = {}
        issues = c.inspect_segment(ledger("10,甲,刀,左,1,", "2,甲,刀,右,1,"), "A", state)
        self.assertEqual([c.describe(x) for x in issues], ["镜2→10 甲 刀 手 右→左"])
        change, = c.inspect_segment(ledger("01,甲,刀,右,1,"), "B", state)
        self.assertEqual(c.describe(change, True), "镜A 10→B 01 甲 刀 手 左→右")

    def test_numeric_alias_collision_rejects_segment(self):
        state = {}
        c.inspect_segment(ledger("01,甲,刀,右,1,"), "A", state)
        before = state.copy()
        with self.assertRaisesRegex(ValueError, "重复"):
            c.inspect_segment(ledger("01,甲,刀,左,1,手", "1,甲,刀,右,1,"), "B", state)
        self.assertEqual(state, before)

    def test_freeform_shot_labels_keep_input_order(self):
        self.assertEqual(c.check(ledger("10,甲,刀,右,1,", "A,甲,刀,左,1,", "2,甲,刀,右,1,")),
                         ["镜10→A 甲 刀 手 右→左", "镜A→2 甲 刀 手 左→右"])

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

    def test_invalid_segment_cannot_hide_a_change_on_retry(self):
        state = {}
        c.inspect_segment(ledger("01,秦明,狼牙棒,右,1,"), "A", state)
        rejected = ledger("01,秦明,狼牙棒,左,2,", "02,花荣,弓,左,两,")
        with self.assertRaises(ValueError):
            c.inspect_segment(rejected, "B", state)

        issues = c.inspect_segment(ledger("01,秦明,狼牙棒,左,2,"), "B-fixed", state)
        self.assertEqual(
            [(i["previous_source"], i["field"], i["previous"], i["current"]) for i in issues],
            [("A", "手", "右", "左"), ("A", "数量", 1, 2)],
        )
        self.assertEqual(c.inspect_segment(ledger("01,秦明,狼牙棒,左,2,"), "C", state), [])

    def test_aborted_read_discards_resets_and_new_props(self):
        def interrupted():
            yield ",".join(c.FIELDS)
            yield "01,秦明,狼牙棒,,,是"
            yield "02,花荣,弓,左,1,"
            raise OSError("source unavailable")

        state = {}
        c.inspect_segment(ledger("01,秦明,狼牙棒,右,1,"), "A", state)
        original = state.copy()
        with self.assertRaises(OSError):
            c.inspect_segment(interrupted(), "B", state)
        self.assertEqual(state, original)

    def test_valid_resets_preserve_unrelated_history(self):
        state = {}
        c.inspect_segment(ledger("01,甲,刀,左,1,", "01,乙,弓,右,1,"), "A", state)
        c.inspect_segment(ledger("01,甲,刀,,,手"), "B", state)
        issues = c.inspect_segment(ledger("01,甲,刀,右,2,", "01,乙,弓,左,1,"), "C", state)
        self.assertEqual([(i["actor"], i["field"]) for i in issues], [("甲", "数量"), ("乙", "手")])
