"""اختبارات واجهة التيرمنال: اللوجو، العربي، التخطيط، والمفاتيح."""
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

os.environ.setdefault("PEACOCK_HOME", "/tmp/peacock-tui-test-home")
os.environ.setdefault("PEACOCK_WORKSPACE", "/tmp/peacock-tui-test-ws")

from peacock_cli.tui import arabic
from peacock_cli.tui.app import PANES, PeacockUI
from peacock_cli.tui.logo import logo_path, render_logo
from peacock_cli.tui.render import Renderer
from peacock_cli.tui.terminal import Key, detect_color_level


class TestArabic(unittest.TestCase):
    def test_shaping_uses_joined_forms(self):
        shaped = arabic.shape("بيكوك")
        self.assertNotEqual(shaped, "بيكوك")
        self.assertTrue(all(0xFE70 <= ord(ch) <= 0xFEFF for ch in shaped))

    def test_lam_alef_becomes_one_letter(self):
        self.assertEqual(len(arabic.shape("لا")), 1)

    def test_rtl_line_is_reversed_for_display(self):
        self.assertEqual(arabic.visual("المحادثة"), "".join(reversed(arabic.shape("المحادثة"))))

    def test_latin_line_stays_in_order(self):
        self.assertEqual(arabic.visual("peacock ui"), "peacock ui")

    def test_numbers_and_dates_keep_their_order(self):
        visual = arabic.visual("التاريخ 2026-12-19 الساعة 13:10")
        self.assertIn("2026-12-19", visual)
        self.assertIn("13:10", visual)

    def test_latin_inside_arabic_is_not_split(self):
        visual = arabic.visual("الموديل nemotron-3.5-lightning-30b-a3b")
        self.assertIn("nemotron-3.5-lightning-30b-a3b", visual)

    def test_display_width_counts_cells(self):
        self.assertEqual(arabic.display_width("abc"), 3)
        self.assertEqual(arabic.display_width(arabic.visual("المحادثة")), len("المحادثة"))


class TestLogo(unittest.TestCase):
    def test_logo_asset_is_found(self):
        self.assertIsNotNone(logo_path())

    def test_logo_fills_the_requested_cells(self):
        rows = render_logo(40, 12, "truecolor")
        self.assertEqual(len(rows), 12)
        self.assertEqual(len(rows[0]), 40)

    def test_truecolor_cells_carry_two_colours(self):
        rows = render_logo(10, 4, "truecolor")
        cell = rows[0][0]
        self.assertEqual(cell.char, "\u2580")
        self.assertIsInstance(cell.fg, tuple)

    def test_mono_uses_shading_only(self):
        rows = render_logo(20, 6, "mono")
        chars = {cell.char for row in rows for cell in row}
        self.assertTrue(chars <= set(" \u2591\u2592\u2593\u2588"))
        self.assertTrue(all(cell.fg is None for row in rows for cell in row))


class TestRenderer(unittest.TestCase):
    def test_levels_emit_expected_sequences(self):
        from peacock_cli.tui.cells import Cell

        cell = Cell("x", (1, 2, 3), (4, 5, 6))
        self.assertIn("38;2;1;2;3", Renderer("truecolor").style(cell))
        self.assertIn("38;5;", Renderer("256").style(cell))
        self.assertIn("30", Renderer("16").style(cell))
        self.assertEqual(Renderer("mono").style(cell), "")

    def test_lines_are_crlf_separated(self):
        from peacock_cli.tui.cells import new_frame

        text = Renderer("mono").frame(new_frame(3, 2))
        self.assertIn("\r\n", text)

    def test_colour_detection(self):
        class Tty:
            def isatty(self):
                return True

            def fileno(self):
                return 1

        self.assertEqual(detect_color_level(Tty(), {"COLORTERM": "truecolor"}), "truecolor")
        # ويندوز 10+ بيدعم truecolor أصلًا، فالتيرمنال العادي بياخد truecolor
        plain = "truecolor" if os.name == "nt" else "256"
        self.assertEqual(detect_color_level(Tty(), {"TERM": "xterm-256color"}), plain)
        self.assertEqual(detect_color_level(Tty(), {"NO_COLOR": "1"}), "mono")
        self.assertEqual(detect_color_level(Tty(), {"PEACOCK_COLOR": "16"}), "16")
        self.assertEqual(detect_color_level(None, {}), "mono")


class TestLayout(unittest.TestCase):
    def setUp(self):
        self.ui = PeacockUI(version="2.0.0")

    def frame_text(self, cols, rows):
        frame = self.ui.frame(cols, rows, "mono")
        return frame, ["".join(cell.char for cell in row) for row in frame]

    def test_frame_matches_requested_size(self):
        for cols, rows in ((120, 30), (100, 28), (80, 24), (40, 12)):
            frame, _ = self.frame_text(cols, rows)
            self.assertEqual(len(frame), rows)
            for row in frame:
                self.assertEqual(len(row), cols)

    def test_status_line_shows_version(self):
        _, lines = self.frame_text(120, 30)
        self.assertTrue(any("2.0.0" in line for line in lines))

    def test_logo_shows_in_a_full_window_and_hides_in_a_small_one(self):
        shading = ("\u2580", "\u2591", "\u2592", "\u2593", "\u2588")
        _, big = self.frame_text(120, 30)
        self.assertTrue(any(char in line for line in big for char in shading))
        _, small = self.frame_text(60, 18)
        self.assertFalse(any(char in line for line in small for char in shading))

    def test_every_pane_renders(self):
        for index in range(len(PANES)):
            self.ui.pane = index
            frame, _ = self.frame_text(120, 30)
            self.assertEqual(len(frame), 30)


class TestKeys(unittest.TestCase):
    def setUp(self):
        self.ui = PeacockUI(version="2.0.0")

    def test_tab_moves_between_panes(self):
        self.assertEqual(self.ui.pane, 0)
        self.ui.handle(Key("tab"))
        self.assertEqual(self.ui.pane, 1)
        self.ui.handle(Key("backtab"))
        self.assertEqual(self.ui.pane, 0)

    def test_digits_select_a_pane_when_not_typing(self):
        self.ui._select(4)
        self.assertFalse(self.ui.typing)
        self.ui.handle(Key("text", "2"))
        self.assertEqual(self.ui.pane, 1)

    def test_typing_goes_into_the_input(self):
        self.ui._select(0)
        for char in "abc":
            self.ui.handle(Key("text", char))
        self.assertEqual(self.ui.input, "abc")
        self.ui.handle(Key("backspace"))
        self.assertEqual(self.ui.input, "ab")

    def test_q_quits_only_when_not_typing(self):
        self.ui._select(0)
        self.ui.handle(Key("text", "q"))
        self.assertFalse(self.ui.quit)
        self.ui.handle(Key("esc"))
        self.assertFalse(self.ui.typing)
        self.ui.handle(Key("text", "q"))
        self.assertTrue(self.ui.quit)

    def test_ctrl_c_quits(self):
        self.assertFalse(self.ui.handle(Key("ctrl-c")))
        self.assertTrue(self.ui.quit)

    def test_help_overlay_toggles(self):
        self.ui._select(3)
        self.ui.handle(Key("text", "?"))
        self.assertTrue(self.ui.help)
        self.ui.handle(Key("esc"))
        self.assertFalse(self.ui.help)


class TestNonInteractive(unittest.TestCase):
    def test_piped_output_prints_one_frame_and_exits(self):
        env = dict(os.environ)
        env["PEACOCK_COLOR"] = "mono"
        env["PEACOCK_HOME"] = "/tmp/peacock-tui-test-home"
        env["PEACOCK_WORKSPACE"] = "/tmp/peacock-tui-test-ws"
        result = subprocess.run(
            [sys.executable, "-m", "peacock_cli", "ui", "--size", "80x20"],
            cwd=str(ROOT), env=env, capture_output=True, timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace")[:400])
        text = result.stdout.decode("utf-8", "replace")
        self.assertIn("Peacock Codex", text)
        self.assertIn("peacock ui", text)


if __name__ == "__main__":
    unittest.main()
