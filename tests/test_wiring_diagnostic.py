"""Check diagnostic cleanup and the hardware-free preview path."""
import contextlib
import importlib.util
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'apps/pixelpanel'))
spec = importlib.util.spec_from_file_location('wiring_diagnostic', ROOT / 'apps/pixelpanel/wiring_test.py')
diagnostic = importlib.util.module_from_spec(spec)
spec.loader.exec_module(diagnostic)


class Sink:
    def __init__(self, fail=False):
        self.frames = []
        self.fail = fail

    def show(self, frame):
        self.frames.append(frame.copy())
        if self.fail and len(self.frames) == 1:
            raise RuntimeError('simulated output failure')


class DiagnosticTests(unittest.TestCase):
    def test_interrupt_blanks_display_after_showing_low_brightness_pattern(self):
        sink = Sink()
        with patch.object(diagnostic.time, 'sleep', side_effect=KeyboardInterrupt), contextlib.redirect_stdout(io.StringIO()):
            result = diagnostic.main(['--brightness', '20', '--seconds', '0'], display_factory=lambda: sink)
        self.assertEqual(result, 0)
        self.assertEqual(len(sink.frames), 2)
        self.assertEqual(sink.frames[0].shape, (64, 64, 3))
        np.testing.assert_array_equal(sink.frames[0][1, 10], [51, 0, 0])
        np.testing.assert_array_equal(sink.frames[0][16, 31], [0, 51, 0])
        np.testing.assert_array_equal(sink.frames[0][31, 31], [0, 0, 51])
        self.assertFalse(sink.frames[-1].any())

    def test_output_failure_reports_failure_and_still_attempts_blanking(self):
        sink = Sink(fail=True)
        errors = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(errors):
            result = diagnostic.main([], display_factory=lambda: sink)
        self.assertEqual(result, 1)
        self.assertIn('simulated output failure', errors.getvalue())
        self.assertFalse(sink.frames[-1].any())

    def test_preview_file_never_opens_the_hardware_driver(self):
        factory = Mock(side_effect=AssertionError('hardware must not open'))
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / 'test.png'
            with contextlib.redirect_stdout(io.StringIO()):
                result = diagnostic.main(['--brightness', '100', '--save-preview', str(output)], display_factory=factory)
            self.assertEqual(result, 0)
            factory.assert_not_called()
            with Image.open(output) as im:
                self.assertEqual(im.size, (64, 64))
                self.assertEqual(im.mode, 'RGB')
                self.assertEqual(im.getpixel((10, 1)), (255, 0, 0))


if __name__ == '__main__':
    unittest.main()
