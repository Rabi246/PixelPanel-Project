"""Integration tests with a simulated display; no GPIO hardware needed."""
from io import BytesIO
from pathlib import Path
import tempfile
import threading
import time
import unittest

import numpy as np
from PIL import Image
from fastapi.testclient import TestClient
from app import Controller, create_app
from display import DisplayWorker, transform
from media_store import decode


def png(size=(64,64),color=(255,0,0,255)):
    output=BytesIO();Image.new('RGBA',size,color).save(output,format='PNG');return output.getvalue()


class RecordingDisplay:
    def __init__(self):
        self.frames=[];self.threads=[];self.lock=threading.Lock()
    def show(self,frame):
        with self.lock:
            self.frames.append(frame.copy());self.threads.append(threading.get_ident())


def eventually(predicate):
    deadline=time.monotonic()+2
    while time.monotonic()<deadline:
        if predicate():return
        time.sleep(.01)
    raise AssertionError('Timed out waiting for display worker')


class AppTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.sink=RecordingDisplay()
        self.worker=DisplayWorker(lambda:self.sink,mock=True);self.worker.start()
        self.controller=Controller(self.temp.name,self.worker)
        self.app=create_app(self.controller);self.client=TestClient(self.app)
        self.headers={'X-Panel-Token':self.app.state.panel_token}
    def tearDown(self):
        self.client.close();self.worker.close();self.temp.cleanup()
    def post(self,url,**kwargs):return self.client.post(url,headers=self.headers,**kwargs)
    def upload(self,data=None,name='art.png',fit=False):
        return self.post('/api/upload',files={'image':(name,data if data is not None else png(),'image/png')},
                         data={'fit':str(fit).lower()})

    def test_upload_display_settings_clear_and_restart_state(self):
        r=self.upload();self.assertEqual(r.status_code,201);asset=r.json()
        self.assertEqual(self.client.get(asset['preview']).status_code,200)
        self.assertEqual(self.post('/api/show',json={'id':asset['id']}).status_code,200)
        eventually(lambda:any(f.max()==51 for f in self.sink.frames)) # 20% red
        r=self.post('/api/settings',json={'brightness':50,'rotation':90,'bgr':True})
        self.assertEqual(r.status_code,200)
        eventually(lambda:any(f[0,0,2]==128 for f in self.sink.frames))
        restored=Controller(self.temp.name,self.worker)
        self.assertEqual(restored.snapshot()['current'],asset['id'])
        self.assertEqual(restored.snapshot()['settings']['brightness'],50)
        self.assertEqual(self.post('/api/clear').status_code,200)
        eventually(lambda:not self.sink.frames[-1].any())
        self.assertIsNone(Controller(self.temp.name,self.worker).snapshot()['current'])
        self.assertEqual(len(set(self.sink.threads)),1) # GPIO owned by one worker

    def test_dimensions_transparency_formats_and_untrusted_name(self):
        self.assertEqual(self.upload(png((32,16))).status_code,400)
        r=self.upload(png((32,16)),name='../../somewhere.png',fit=True)
        self.assertEqual(r.status_code,201)
        self.assertEqual(r.json()['name'],'somewhere.png')
        frames,_=self.controller.store.load(r.json()['id'])
        self.assertEqual(frames.shape,(1,64,64,3))
        self.assertFalse(frames[0,:16].any())
        transparent=decode(png(color=(255,255,255,0)))[0]
        self.assertFalse(transparent.any())
        self.assertEqual(self.upload(b'<html>not image</html>').status_code,400)
        self.assertEqual(self.client.get('/media/not-a-real-id').status_code,404)

    def test_gif_frame_data_and_timing(self):
        source=Path(__file__).resolve().parent/'examples/demo_64x64.gif'
        r=self.upload(source.read_bytes(),name='demo.gif');self.assertEqual(r.status_code,201)
        self.assertEqual(r.json()['frames'],24)
        frames,durations=self.controller.store.load(r.json()['id'])
        self.assertAlmostEqual(float(durations.sum()),3.36)
        self.assertGreater(len({f.tobytes() for f in frames}),1)
        a=self.controller.store.add(png(color=(0,255,0,255)),'still.png')
        self.post('/api/show',json={'id':r.json()['id']})
        time.sleep(.04)
        self.post('/api/show',json={'id':a['id']})
        eventually(lambda:self.sink.frames[-1][0,0,1]==51)
        time.sleep(.2)
        self.assertEqual(self.sink.frames[-1][0,0,1],51) # no old animation resumes

    def test_rejected_requests_and_size_limit(self):
        self.assertEqual(self.client.post('/api/clear').status_code,403)
        self.assertEqual(self.post('/api/settings',json={'brightness':101,'rotation':0,'bgr':False}).status_code,400)
        self.assertEqual(self.post('/api/settings',json={'brightness':20,'rotation':45,'bgr':False}).status_code,400)
        self.assertEqual(self.post('/api/settings',json={'brightness':20,'rotation':0,'bgr':'false'}).status_code,400)
        self.assertEqual(self.post('/api/show',json={'id':'missing'}).status_code,404)
        self.assertEqual(self.post('/api/show',json=['not','object']).status_code,400)
        r=self.client.post('/api/upload',content=b'x',headers={**self.headers,'Content-Length':str(11*1024*1024)})
        self.assertEqual(r.status_code,413)

    def test_hardware_failure_is_not_reported_as_display_success(self):
        def broken():raise RuntimeError('PIO unavailable')
        worker=DisplayWorker(broken);worker.start()
        try:
            controller=Controller(self.temp.name,worker)
            app=create_app(controller)
            with TestClient(app) as client:
                r=client.post('/api/show',json={'id':controller.store.list()[0]['id']},
                              headers={'X-Panel-Token':app.state.panel_token})
                self.assertEqual(r.status_code,503)
                self.assertIn('PIO unavailable',r.json()['error'])
        finally:worker.close()

    def test_rotation_and_brightness_apply_exactly(self):
        frame=np.zeros((64,64,3),dtype=np.uint8);frame[0,0]=[200,80,20]
        result=transform(frame,{'brightness':50,'rotation':90,'bgr':True})
        np.testing.assert_array_equal(result[0,63],[10,40,100])
        self.assertTrue(result.flags.c_contiguous)

if __name__=='__main__':unittest.main()
