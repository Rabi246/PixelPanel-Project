# PixelPanel application

See [the complete UI guide](../../docs/pixelpanel.md) and [Pi setup](../../docs/setup.md).

Run from this folder with `.venv/bin/python app.py`. For service installation, run `python3 scripts/install_service.py pixelpanel` from the repository root; see [services](../../docs/services.md).

For a desktop-only preview, install `requirements-preview.txt` and run with `--mock`. Runtime data is kept in `data/` and excluded from Git.

Before starting the web server, use `wiring_test.py` for the [screen/wiring diagnostic](../../docs/display-test.md). It shares this folder's virtual environment and PioMatter backend. Stop other panel programs first.
