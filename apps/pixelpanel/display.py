"""One worker owns all matrix calls; web requests never touch GPIO directly."""
import threading
import time
import numpy as np


class PiDisplay:
    def __init__(self):
        import adafruit_blinka_raspberry_pi5_piomatter as pio
        self.buffer = np.zeros((64, 64, 3), dtype=np.uint8)
        geometry = pio.Geometry(width=64, height=64, n_addr_lines=5,
                                rotation=pio.Orientation.Normal)
        self.matrix = pio.PioMatter(colorspace=pio.Colorspace.RGB888Packed,
                                    pinout=pio.Pinout.AdafruitMatrixBonnet,
                                    framebuffer=self.buffer, geometry=geometry)

    def show(self, frame):
        self.buffer[:] = frame
        self.matrix.show()


class PreviewDisplay:
    def show(self, frame):
        pass


def transform(frame, settings):
    result = np.rot90(frame, k=-(settings['rotation'] // 90))
    if settings['bgr']:
        result = result[:, :, ::-1]
    return np.ascontiguousarray(np.rint(result * (settings['brightness'] / 100)).astype(np.uint8))


class DisplayWorker:
    def __init__(self, factory=PiDisplay, mock=False):
        self.factory = factory
        self.mock = mock
        self.condition = threading.Condition()
        self.ready = threading.Event()
        self.stopping = False
        self.version = 0
        self.frames = None
        self.durations = None
        self.settings = dict(brightness=20, rotation=0, bgr=False)
        self.error = None
        self.thread = threading.Thread(target=self._run, name='matrix-owner', daemon=True)

    def start(self):
        self.thread.start()
        self.ready.wait(10)

    def update(self, frames, durations, settings):
        with self.condition:
            self.frames, self.durations = frames, durations
            self.settings = dict(settings)
            self.version += 1
            self.condition.notify_all()

    def status(self):
        with self.condition:
            return dict(ready=self.ready.is_set(), error=self.error, mock=self.mock)

    def close(self):
        with self.condition:
            self.stopping = True
            self.condition.notify_all()
        self.thread.join(timeout=5)

    def _run(self):
        sink = None
        try:
            sink = self.factory()
            self.ready.set()
            version = -1
            index = 0
            transformed = None
            while True:
                with self.condition:
                    if self.stopping:
                        break
                    changed = version != self.version
                    if changed:
                        version = self.version
                        frames, durations = self.frames, self.durations
                        settings = dict(self.settings)
                        index = 0
                if changed:
                    transformed = ([transform(f, settings) for f in frames]
                                   if frames is not None else None)
                started = time.monotonic()
                sink.show(transformed[index] if transformed is not None
                          else np.zeros((64, 64, 3), dtype=np.uint8))
                with self.condition:
                    if transformed is None or len(transformed) == 1:
                        self.condition.wait_for(lambda: self.stopping or self.version != version)
                    else:
                        wait = max(0, float(durations[index]) - (time.monotonic() - started))
                        self.condition.wait_for(lambda: self.stopping or self.version != version,
                                                timeout=wait)
                        index = (index + 1) % len(transformed)
        except Exception as error:
            with self.condition:
                self.error = str(error) or type(error).__name__
        finally:
            self.ready.set()
            if sink is not None:
                try:
                    sink.show(np.zeros((64, 64, 3), dtype=np.uint8))
                except Exception:
                    pass
