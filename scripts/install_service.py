#!/usr/bin/env python3
"""Install one project service; explicitly enable/start it after a foreground test."""
import argparse
from datetime import datetime, timezone
import getpass
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def safe_path(value):
    path = str(Path(value).expanduser().resolve())
    # Reject unit specifiers, shell syntax, spaces, and newline injection.
    if not re.fullmatch(r'/[A-Za-z0-9_./+\-]+', path):
        raise ValueError('Use an absolute project path with letters, digits, /, _, ., +, and - only.')
    return path


def make_unit(mode, directory, user):
    directory = safe_path(directory)
    if not re.fullmatch(r'[a-z_][a-z0-9_-]*\$?', user):
        raise ValueError('Unsupported service username.')
    if mode == 'pixelpanel':
        name, other = 'pixelpanel-ui', 'spotify-matrix'
        description = 'PixelPanel browser uploader'
        after = f'network.target {other}.service'
        wants = ''
        identity = f'User={user}\nSupplementaryGroups=gpio'
        command = f'{directory}/.venv/bin/python {directory}/app.py'
    elif mode == 'spotify':
        name, other = 'spotify-matrix', 'pixelpanel-ui'
        description = 'Spotify album artwork display'
        after = f'network-online.target {other}.service'
        wants = 'Wants=network-online.target\n'
        identity = 'User=root'
        command = (f'{directory}/.venv/bin/python {directory}/spotify_matrix.py '
                   '--no-browser --rows 64 --cols 64 --chain-length 1 --parallel 1 '
                   '--gpio-slowdown 4 --no-hardware-pulse --hardware-mapping adafruit-hat '
                   f'--brightness 20 --token-cache {directory}/.cache/spotify_token.json')
    else:
        raise ValueError('Unknown mode')
    return name, (f'[Unit]\nDescription={description}\n{wants}After={after}\n'
                  f'Conflicts={other}.service\n\n[Service]\nType=simple\n{identity}\n'
                  f'WorkingDirectory={directory}\nEnvironment=PYTHONUNBUFFERED=1\n'
                  f'ExecStart={command}\nRestart=on-failure\nRestartSec=5\nTimeoutStopSec=10\n'
                  '\n[Install]\nWantedBy=multi-user.target\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['pixelpanel', 'spotify'])
    parser.add_argument('--spotify-dir', type=Path, default=Path.home() / 'spotify-matrix')
    parser.add_argument('--print-only', action='store_true', help='Print generated unit without installing')
    args = parser.parse_args()
    directory = ROOT / 'apps/pixelpanel' if args.mode == 'pixelpanel' else args.spotify_dir
    user = getpass.getuser()
    try:
        name, unit = make_unit(args.mode, directory, user)
    except ValueError as error:
        parser.error(str(error))
    if args.print_only:
        print(unit, end='')
        return
    if os.geteuid() == 0:
        parser.error('Run as your normal Pi user, without sudo; installer uses sudo where needed.')
    script = 'app.py' if args.mode == 'pixelpanel' else 'spotify_matrix.py'
    for path in [directory / '.venv/bin/python', directory / script]:
        if not path.exists():
            parser.error(f'Missing {path}; install and test the application first.')
    if args.mode == 'spotify' and not (directory / '.cache/spotify_token.json').exists():
        parser.error('Authorize Spotify first; token cache is missing.')
    destination = f'/etc/systemd/system/{name}.service'
    # Only the named project unit is touched. Preserve the old unit before replacing it.
    exists = subprocess.run(['sudo', 'test', '-e', destination]).returncode == 0
    if exists:
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
        subprocess.run(['sudo', 'cp', '--', destination, destination + '.backup-' + stamp], check=True)
    with tempfile.TemporaryDirectory() as temporary:
        staged = Path(temporary) / f'{name}.service'
        staged.write_text(unit)
        subprocess.run(['sudo', 'install', '-m', '0644', '--', str(staged), destination], check=True)
    subprocess.run(['sudo', 'systemctl', 'daemon-reload'], check=True)
    print(f'Installed {name}.service. Existing service files were backed up if present.')
    print('Stop any manually running matrix process before starting this service.')
    print(f'Then: sudo systemctl enable --now {name}.service')
    print('Enable only one display service at boot; see docs/services.md.')


if __name__ == '__main__':
    main()
