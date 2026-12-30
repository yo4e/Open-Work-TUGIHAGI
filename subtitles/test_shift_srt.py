import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from shift_srt import shift


class TimingTests(unittest.TestCase):
    def test_rollover_and_caption_text(self):
        source = (
            "1\r\n00:59:59,800  -->  01:00:01,000 X1:20\r\n"
            "<i>Chào bạn</i>\r\n00:00:01,000 --> 00:00:02,000\r\n\r\n"
            "4\n99:59:59,900 --> 100:00:00,900\n猫"
        )
        expected = (
            "1\r\n01:00:00,050  -->  01:00:01,250 X1:20\r\n"
            "<i>Chào bạn</i>\r\n00:00:01,000 --> 00:00:02,000\r\n\r\n"
            "4\n100:00:00,150 --> 100:00:01,150\n猫"
        )
        self.assertEqual(shift(source, 250), expected)
        self.assertEqual(shift(expected, -250), source)

    def test_invalid_track(self):
        for track in ("", "1", "WEBVTT", "1\n00:60:00,000 --> 01:00:01,000\nx",
                      "1\n00:00:03,000 --> 00:00:02,000\nx"):
            with self.subTest(track=track), self.assertRaises(ValueError):
                shift(track, 0)

    def test_missing_separator_does_not_leave_a_cue_unshifted(self):
        track = ("1\n00:00:00,100 --> 00:00:00,500\nOne\n"
                 "2\n00:00:01,100 --> 00:00:01,500\nTwo")
        with self.assertRaisesRegex(ValueError, "line 4: missing blank line"):
            shift(track, 100)

    def test_file_safety_and_zero_boundary(self):
        with TemporaryDirectory() as tmp:
            source = Path(tmp) / "before.srt"
            output = Path(tmp) / "after.srt"
            original = b"\xef\xbb\xbf1\r\n00:00:00,500 --> 00:00:01,500\r\nHello\r\n"
            source.write_bytes(original)
            command = [sys.executable, str(Path(__file__).with_name("shift_srt.py")), str(source)]

            def run(offset):
                return subprocess.run(command + [str(offset), str(output)], capture_output=True)

            self.assertNotEqual(run(-501).returncode, 0)
            self.assertFalse(output.exists())
            self.assertEqual(run(-500).returncode, 0)
            self.assertNotEqual(run(500).returncode, 0)
            self.assertEqual(source.read_bytes(), original)
            self.assertEqual(output.read_bytes(), original.replace(b",500", b",000"))


if __name__ == "__main__":
    unittest.main()
