#!/usr/bin/env python3
"""Play an animated GIF on a Pi 5 + Adafruit RGB Matrix Bonnet + 64x64 HUB75."""
import argparse
from pathlib import Path
import signal
import sys
import time

import numpy as np
from PIL import Image, ImageOps

SIZE = (64, 64)


def brightness_value(value):
    number = float(value)
    if not 0 <= number <= 100:
        raise argparse.ArgumentTypeError('brightness must be between 0 and 100')
    return number


def load_frames(path, brightness=20.0, rotate=0, bgr=False, speed=1.0):
    """Decode GIF disposal/transparency through Pillow; precompute contiguous buffers."""
    frames, durations = [], []
    lut = [round(v * brightness / 100) for v in range(256)] * 3
    with Image.open(path) as gif:
        for index in range(getattr(gif, 'n_frames', 1)):
            gif.seek(index)
            rgba = gif.convert('RGBA')
            rgb = Image.new('RGB', rgba.size, (0, 0, 0))
            rgb.paste(rgba, mask=rgba.getchannel('A'))
            if rgb.size != SIZE:
                rgb = ImageOps.pad(rgb, SIZE, method=Image.Resampling.NEAREST,
                                   color=(0, 0, 0), centering=(0.5, 0.5))
            if rotate:
                # CLI rotation is clockwise; Pillow positive angles are counterclockwise.
                rgb = rgb.rotate(-rotate, resample=Image.Resampling.NEAREST)
            rgb = rgb.point(lut)
            array = np.array(rgb, dtype=np.uint8, copy=True)
            if bgr:
                array = array[:, :, ::-1].copy()
            frames.append(np.ascontiguousarray(array))
            ms = gif.info.get('duration', 100)
            durations.append(max(10, ms if ms else 100) / 1000 / speed)
    if not frames:
        raise ValueError('The file contains no frames')
    return frames, durations


def color_test(brightness, bgr=False):
    image = np.zeros((64, 64, 3), dtype=np.uint8)
    level = round(255 * brightness / 100)
    image[:32, :32, 0] = level       # top-left: red
    image[:32, 32:, 1] = level       # top-right: green
    image[32:, :32, 2] = level       # bottom-left: blue
    image[32:, 32:, :] = level       # bottom-right: white
    return np.ascontiguousarray(image[:, :, ::-1] if bgr else image)


def playback(matrix, framebuffer, frames, durations, loops=0,
             clock=time.monotonic, sleeper=time.sleep):
    """loops=0 repeats forever; render time is included in each frame duration."""
    completed = 0
    while loops == 0 or completed < loops:
        for frame, duration in zip(frames, durations):
            started = clock()
            framebuffer[:] = frame
            matrix.show()
            remaining = duration - (clock() - started)
            if remaining > 0:
                sleeper(remaining)
        completed += 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gif', type=Path,
                        default=Path(__file__).resolve().with_name('demo_64x64.gif'))
    parser.add_argument('--brightness', type=brightness_value, default=20,
                        help='software brightness percentage, default 20')
    parser.add_argument('--rotate', type=int, choices=(0, 90, 180, 270), default=0,
                        help='clockwise image rotation')
    parser.add_argument('--bgr', action='store_true', help='swap red and blue')
    parser.add_argument('--speed', type=float, default=1,
                        help='playback multiplier; e.g. 0.5 for half speed')
    parser.add_argument('--loops', type=int, default=0, help='0=repeat forever')
    parser.add_argument('--test-pattern', action='store_true',
                        help='display red/green/blue/white quadrants for 10 seconds')
    parser.add_argument('--check', action='store_true',
                        help='validate GIF without importing the hardware driver')
    args = parser.parse_args(argv)
    if not np.isfinite(args.speed) or args.speed <= 0 or args.loops < 0:
        parser.error('--speed must be finite and positive; --loops must be nonnegative')
    try:
        frames, durations = load_frames(args.gif, args.brightness, args.rotate,
                                        args.bgr, args.speed)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f'{len(frames)} frames, 64x64, {sum(durations):.3f}s per loop, '
          f'{args.brightness:g}% brightness', flush=True)
    if args.check:
        return 0
    try:
        import adafruit_blinka_raspberry_pi5_piomatter as piomatter
    except ImportError as error:
        print(f'PioMatter is unavailable: {error}\n'
              'Install the PixelPanel dependencies on your Pi 5, then use .venv/bin/python.', file=sys.stderr)
        return 1
    framebuffer = np.zeros((64, 64, 3), dtype=np.uint8)
    matrix = None
    try:
        geometry = piomatter.Geometry(width=64, height=64, n_addr_lines=5,
                                      rotation=piomatter.Orientation.Normal)
        matrix = piomatter.PioMatter(colorspace=piomatter.Colorspace.RGB888Packed,
                                    pinout=piomatter.Pinout.AdafruitMatrixBonnet,
                                    framebuffer=framebuffer, geometry=geometry)
        if args.test_pattern:
            framebuffer[:] = color_test(args.brightness, args.bgr)
            matrix.show()
            time.sleep(10)
        else:
            print('Playing. Press Ctrl+C to stop.', flush=True)
            playback(matrix, framebuffer, frames, durations, args.loops)
    except KeyboardInterrupt:
        pass
    except Exception as error:
        print(f'Display error: {error}\n'
              'Check /dev/pio0, gpio group membership, the Address E jumper, '
              'panel model and power. See README.md.', file=sys.stderr)
        return 1
    finally:
        if matrix is not None:
            framebuffer.fill(0)
            try:
                matrix.show()
            except Exception:
                pass
    return 0


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    raise SystemExit(main())
