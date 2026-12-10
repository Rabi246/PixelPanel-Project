"""Run with python -m unittest -v test_player.py; no GPIO or PioMatter needed."""
from pathlib import Path
import types
import unittest
from unittest.mock import patch
import numpy as np
import play_gif as player

GIF = Path(__file__).resolve().with_name('demo_64x64.gif')

class PlayerTests(unittest.TestCase):
    def test_asset_and_transformations(self):
        frames, durations = player.load_frames(GIF, brightness=100)
        self.assertEqual(len(frames), 24)
        self.assertAlmostEqual(sum(durations), 3.36)
        self.assertTrue(all(f.shape == (64,64,3) and f.dtype == np.uint8
                            and f.flags.c_contiguous for f in frames))
        self.assertGreater(len({f.tobytes() for f in frames}), 1)
        self.assertTrue(all(not f[:4].any() and not f[60:].any() for f in frames))
        black, _ = player.load_frames(GIF, brightness=0)
        self.assertTrue(all(not f.any() for f in black))
        rotated, _ = player.load_frames(GIF, brightness=100, rotate=90)
        np.testing.assert_array_equal(rotated[0], np.rot90(frames[0], k=-1))
        bgr, slow = player.load_frames(GIF, brightness=100, bgr=True, speed=0.5)
        np.testing.assert_array_equal(bgr[0], frames[0][:,:,::-1])
        self.assertAlmostEqual(sum(slow), 6.72)

    def test_playback_includes_render_time(self):
        frames, durations = player.load_frames(GIF)
        framebuffer = np.zeros((64,64,3),dtype=np.uint8)
        now=[0.0]; shown=[]
        def show():
            shown.append(framebuffer.copy()); now[0]+=0.01
        def sleep(seconds): now[0]+=seconds
        matrix=types.SimpleNamespace(show=show)
        player.playback(matrix,framebuffer,frames,durations,loops=2,
                        clock=lambda:now[0],sleeper=sleep)
        self.assertEqual(len(shown),48)
        self.assertAlmostEqual(now[0],6.72)
        np.testing.assert_array_equal(shown[0],frames[0])
        np.testing.assert_array_equal(shown[24],frames[0])

    def test_driver_geometry_mapping_and_cleanup(self):
        recorded={}; shown=[]
        def geometry(**kwargs): recorded['geometry']=kwargs; return kwargs
        def matrix(**kwargs):
            recorded['matrix']=kwargs
            return types.SimpleNamespace(show=lambda: shown.append(kwargs['framebuffer'].copy()))
        fake=types.SimpleNamespace(
            Geometry=geometry,PioMatter=matrix,
            Orientation=types.SimpleNamespace(Normal='normal'),
            Colorspace=types.SimpleNamespace(RGB888Packed='rgb888'),
            Pinout=types.SimpleNamespace(AdafruitMatrixBonnet='bonnet'))
        def playback(matrix,framebuffer,frames,durations,loops):
            self.assertEqual(loops,1)
            framebuffer[:]=frames[0];matrix.show()
        with patch.dict('sys.modules',{'adafruit_blinka_raspberry_pi5_piomatter':fake}), \
             patch.object(player,'playback',side_effect=playback):
            self.assertEqual(player.main(['--loops','1']),0)
        self.assertEqual(recorded['geometry']['n_addr_lines'],5)
        self.assertEqual(recorded['geometry']['width'],64)
        self.assertEqual(recorded['geometry']['height'],64)
        self.assertEqual(recorded['matrix']['pinout'],'bonnet')
        self.assertTrue(shown[0].any())
        self.assertFalse(shown[-1].any())

if __name__ == '__main__':
    unittest.main()
