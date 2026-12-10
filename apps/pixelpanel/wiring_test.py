#!/usr/bin/env python3
"""Check one 64x64 Pi 5/Bonnet panel without running the web or Spotify app."""
import argparse
import math
from pathlib import Path
import signal
import sys
import time

import numpy as np
from PIL import Image, ImageDraw
from display import PiDisplay, transform


def make_pattern():
    """Recreate the photographed geometry, independently of the display driver."""
    canvas = Image.new('RGB', (64, 64), (0, 0, 0))
    pen = ImageDraw.Draw(canvas)
    pen.rectangle((1, 1, 62, 62), outline=(255, 0, 0))
    pen.ellipse((16, 16, 47, 47), outline=(0, 255, 0))
    pen.line((0, 0, 63, 63), fill=(0, 0, 255), width=1)
    return np.array(canvas, dtype=np.uint8, copy=True)


def main(argv=None, display_factory=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--brightness', type=int, default=20, help='1-100 percent; default 20')
    parser.add_argument('--seconds', type=float, default=30, help='Display duration; 0 waits for Ctrl+C')
    parser.add_argument('--rotate', type=int, choices=[0, 90, 180, 270], default=0)
    parser.add_argument('--bgr', action='store_true', help='Swap red and blue if the physical test requires it')
    parser.add_argument('--save-preview', type=Path, help='Save the pattern as a PNG and exit without GPIO')
    args = parser.parse_args(argv)
    if not 1 <= args.brightness <= 100:
        parser.error('brightness must be between 1 and 100')
    if not math.isfinite(args.seconds) or args.seconds < 0:
        parser.error('seconds must be finite and nonnegative')
    frame = transform(make_pattern(), dict(brightness=args.brightness,
                                          rotation=args.rotate, bgr=args.bgr))
    if args.save_preview:
        Image.fromarray(frame).save(args.save_preview, format='PNG')
        print(f'Saved {args.save_preview}; no panel driver was opened.')
        return 0
    print('Stop PixelPanel, Spotify, and other panel programs before this test.', flush=True)
    sink = None
    try:
        sink = (display_factory or PiDisplay)()
        sink.show(frame)
        print('Expected: red inset border, green center circle, blue top-left to bottom-right diagonal.', flush=True)
        print('The diagonal overwrites the other colors where the lines intersect.', flush=True)
        print('Press Ctrl+C to stop; the panel will be blanked on normal exit.', flush=True)
        if args.seconds:
            time.sleep(args.seconds)
        else:
            while True:
                time.sleep(0.2)
    except KeyboardInterrupt:
        pass
    except Exception as error:
        print(f'Display test failed: {error}', file=sys.stderr)
        print('See docs/display-test.md for power, IN connector, E selection, and PIO checks.', file=sys.stderr)
        return 1
    finally:
        if sink is not None:
            try:
                sink.show(np.zeros((64, 64, 3), dtype=np.uint8))
            except Exception:
                pass
    return 0


def stop_signal(*_):
    raise KeyboardInterrupt


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, stop_signal)
    raise SystemExit(main())
