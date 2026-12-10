"""Validated image decoding and durable, normalized 64x64 assets."""
from io import BytesIO
import json
import os
from pathlib import Path
import threading
import time
import uuid
import warnings

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

MAX_BYTES = 10 * 1024 * 1024
MAX_FRAMES = 300


def atomic_json(path, value):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value, indent=2), encoding='utf-8')
    os.replace(temp, path)


def decode(data, fit=False):
    if not data or len(data) > MAX_BYTES:
        raise ValueError('Choose an image smaller than 10 MB.')
    frames, durations = [], []
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            with Image.open(BytesIO(data)) as image:
                if image.format not in {'PNG', 'GIF', 'WEBP', 'JPEG'}:
                    raise ValueError('Use a PNG, GIF, WebP, or JPEG image.')
                width, height = image.size
                if width * height > 2048 * 2048 or max(width, height) > 2048:
                    raise ValueError('The source image must be at most 2048 pixels per side.')
                count = getattr(image, 'n_frames', 1)
                if count > MAX_FRAMES or width * height * count > 32_000_000:
                    raise ValueError('Animation too large. Use up to 300 frames and a smaller source.')
                if (width, height) != (64, 64) and not fit:
                    raise ValueError(f'This image is {width} × {height}. Choose 64 × 64 art or enable Fit to panel.')
                for index in range(count):
                    image.seek(index)
                    rgba = ImageOps.exif_transpose(image.convert('RGBA'))
                    rgb = Image.new('RGB', rgba.size, 'black')
                    rgb.paste(rgba, mask=rgba.getchannel('A'))
                    if rgb.size != (64, 64):
                        rgb = ImageOps.pad(rgb, (64, 64), method=Image.Resampling.NEAREST,
                                           color='black')
                    frames.append(np.asarray(rgb, dtype=np.uint8).copy())
                    durations.append(max(20, min(10000, image.info.get('duration', 100) or 100)))
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError,
            Image.DecompressionBombWarning, EOFError) as error:
        raise ValueError('This image could not be read. Try exporting it again as PNG or GIF.') from error
    return np.stack(frames), durations, (width, height)


class MediaStore:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.lock = threading.RLock()
        self.catalog_path = self.directory / 'catalog.json'
        self.catalog = json.loads(self.catalog_path.read_text()) if self.catalog_path.exists() else []

    def list(self):
        with self.lock:
            return [dict(item) for item in reversed(self.catalog)]

    def get(self, asset_id):
        with self.lock:
            for item in self.catalog:
                if item['id'] == asset_id:
                    return dict(item)
        raise KeyError('Image not found.')

    def add(self, data, name, fit=False):
        frames, durations, source = decode(data, fit)
        with self.lock:
            if len(self.catalog) >= 100:
                raise ValueError('The gallery is full (100 images). See README for resetting it.')
            asset_id = uuid.uuid4().hex
            images = [Image.fromarray(frame) for frame in frames]
            suffix = 'gif' if len(frames) > 1 else 'png'
            preview = self.directory / f'{asset_id}.{suffix}'
            # Saved arrays preserve exact colors; the GIF thumbnail may quantize WebP colors.
            np.savez_compressed(self.directory / f'{asset_id}.npz', frames=frames,
                                durations=np.asarray(durations, dtype=np.uint16))
            if suffix == 'gif':
                images[0].save(preview, save_all=True, append_images=images[1:],
                               duration=durations, loop=0, disposal=2)
            else:
                images[0].save(preview)
            clean_name = str(name).replace('\\', '/').split('/')[-1][:100] or 'Untitled'
            item = dict(id=asset_id, name=clean_name, frames=len(frames),
                        duration_ms=sum(durations), source=list(source),
                        preview=f'/media/{asset_id}', suffix=suffix, created=time.time())
            self.catalog.append(item)
            try:
                atomic_json(self.catalog_path, self.catalog)
            except Exception:
                self.catalog.pop()
                raise
            return dict(item)

    def load(self, asset_id):
        item = self.get(asset_id)
        with np.load(self.directory / f'{item["id"]}.npz', allow_pickle=False) as data:
            return data['frames'].copy(), data['durations'].astype(float) / 1000

    def preview_path(self, asset_id):
        item = self.get(asset_id)
        return self.directory / f'{item["id"]}.{item["suffix"]}'
