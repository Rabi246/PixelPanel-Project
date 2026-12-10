#!/usr/bin/env python3
"""Local browser uploader for one 64x64 HUB75 panel on Pi 5."""
import argparse
import fcntl
import json
from pathlib import Path
import secrets
import signal
import threading

from fastapi import FastAPI, Request, UploadFile, File, Form
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse, HTMLResponse, FileResponse
from starlette.staticfiles import StaticFiles

from display import DisplayWorker, PiDisplay, PreviewDisplay
from media_store import MediaStore, atomic_json, MAX_BYTES

ROOT = Path(__file__).resolve().parent


class Controller:
    def __init__(self, directory, worker):
        self.lock = threading.RLock()
        self.store = MediaStore(Path(directory) / 'media')
        self.path = Path(directory) / 'state.json'
        self.worker = worker
        self.state = dict(current=None, settings=dict(brightness=20, rotation=0, bgr=False))
        if self.path.exists():
            self.state = json.loads(self.path.read_text())
        if not self.store.list():
            example = ROOT / 'examples' / 'demo_64x64.gif'
            if example.exists():
                self.store.add(example.read_bytes(), 'Demo.gif')
        self.apply()

    def apply(self):
        asset_id = self.state['current']
        if asset_id:
            frames, durations = self.store.load(asset_id)
        else:
            frames, durations = None, None
        self.worker.update(frames, durations, self.state['settings'])

    def snapshot(self):
        with self.lock:
            return dict(current=self.state['current'], settings=dict(self.state['settings']),
                        display=self.worker.status())

    def commit(self, state):
        atomic_json(self.path, state)
        self.state = state
        self.apply()

    def show(self, asset_id):
        with self.lock:
            self.store.get(asset_id)
            hardware = self.worker.status()
            if hardware['error'] or not hardware['ready']:
                raise RuntimeError(hardware['error'] or 'The panel driver is still starting.')
            self.commit(dict(current=asset_id, settings=dict(self.state['settings'])))

    def clear(self):
        with self.lock:
            self.commit(dict(current=None, settings=dict(self.state['settings'])))

    def settings(self, settings):
        if not isinstance(settings, dict) or set(settings) != {'brightness', 'rotation', 'bgr'}:
            raise ValueError('Provide brightness, rotation, and color order.')
        if type(settings['brightness']) is not int or not 0 <= settings['brightness'] <= 100:
            raise ValueError('Brightness must be between 0 and 100.')
        if type(settings['rotation']) is not int or settings['rotation'] not in (0, 90, 180, 270):
            raise ValueError('Choose a valid rotation.')
        if type(settings['bgr']) is not bool:
            raise ValueError('Choose a valid color order.')
        with self.lock:
            self.commit(dict(current=self.state['current'], settings=dict(settings)))


def create_app(controller):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    token = secrets.token_urlsafe(32)
    app.state.panel_token = token
    limit = MAX_BYTES + 64 * 1024

    @app.middleware('http')
    async def request_controls(request: Request, call_next):
        if request.method == 'POST' and not secrets.compare_digest(
                request.headers.get('X-Panel-Token', ''), token):
            return JSONResponse({'error': 'Reload this page and try again.'}, status_code=403)
        try:
            length = int(request.headers.get('content-length', '0'))
        except ValueError:
            return JSONResponse({'error': 'Invalid request length.'}, status_code=400)
        if length > limit:
            return JSONResponse({'error': 'Choose an image smaller than 10 MB.'}, status_code=413)
        receive = request._receive
        received = 0
        async def limited_receive():
            nonlocal received
            message = await receive()
            received += len(message.get('body', b''))
            if received > limit:
                raise HTTPException(413, 'Choose an image smaller than 10 MB.')
            return message
        request._receive = limited_receive
        response = await call_next(request)
        response.headers['Cache-Control'] = 'no-store'
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        return response

    @app.exception_handler(HTTPException)
    async def http_error(request, error):
        return JSONResponse({'error': str(error.detail)}, status_code=error.status_code)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, error):
        return JSONResponse({'error': 'Check the selected file and settings.'}, status_code=400)

    @app.exception_handler(ValueError)
    async def bad_input(request, error):
        return JSONResponse({'error': str(error)}, status_code=400)

    @app.exception_handler(KeyError)
    async def missing_asset(request, error):
        return JSONResponse({'error': 'Image not found.'}, status_code=404)

    @app.exception_handler(RuntimeError)
    async def unavailable(request, error):
        return JSONResponse({'error': 'Panel unavailable: ' + str(error)}, status_code=503)

    @app.exception_handler(Exception)
    async def unexpected_error(request, error):
        import logging
        logging.exception('Request failed')
        return JSONResponse({'error': 'Something went wrong. Check the terminal on your Pi.'},
                            status_code=500)

    app.mount('/static', StaticFiles(directory=ROOT / 'static'), name='static')

    @app.get('/')
    def index():
        html = (ROOT / 'templates' / 'index.html').read_text()
        return HTMLResponse(html.replace('__PANEL_TOKEN__', token))

    @app.get('/api/status')
    def status():
        return controller.snapshot()

    @app.get('/api/assets')
    def assets():
        return controller.store.list()

    @app.get('/media/{asset_id}')
    def media(asset_id: str):
        return FileResponse(controller.store.preview_path(asset_id))

    @app.post('/api/upload', status_code=201)
    def upload(image: UploadFile = File(...), fit: str = Form('false')):
        if not image.filename:
            raise ValueError('Choose an image first.')
        return controller.store.add(image.file.read(MAX_BYTES + 1), image.filename,
                                    fit=fit == 'true')

    @app.post('/api/show')
    async def show(request: Request):
        body = await request.json()
        if not isinstance(body, dict) or not isinstance(body.get('id'), str):
            raise ValueError('Choose an image first.')
        controller.show(body['id'])
        return controller.snapshot()

    @app.post('/api/clear')
    def clear():
        controller.clear()
        return controller.snapshot()

    @app.post('/api/settings')
    async def settings(request: Request):
        controller.settings(await request.json())
        return controller.snapshot()

    return app


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host', default='0.0.0.0')
    parser.add_argument('--port', type=int, default=8080)
    parser.add_argument('--mock', action='store_true', help='browser preview without matrix hardware')
    parser.add_argument('--data-dir', type=Path, default=ROOT / 'data')
    args = parser.parse_args()
    args.data_dir.mkdir(parents=True, exist_ok=True)
    # Keep one process in charge of the panel and its state files.
    with (args.data_dir / 'display.lock').open('w') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            parser.error('PixelPanelUI is already running for this data directory.')
        worker = DisplayWorker(PreviewDisplay if args.mock else PiDisplay, args.mock)
        worker.start()
        try:
            controller = Controller(args.data_dir, worker)
            app = create_app(controller)
            import uvicorn
            signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
            print(f'Open http://<pi-host>:{args.port} using your Pi hostname or IP.', flush=True)
            if worker.status()['error']:
                print('Panel error:', worker.status()['error'], flush=True)
            uvicorn.run(app, host=args.host, port=args.port, log_level="info")
        except KeyboardInterrupt:
            pass
        finally:
            worker.close()


if __name__ == '__main__':
    main()
