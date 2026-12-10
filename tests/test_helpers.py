"""Check important installer invariants without root or GPIO access."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / f'{name}.py')
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


service = module('install_service')
patcher = module('patch_spotify_privileges')


class HelperTests(unittest.TestCase):
    def test_service_handoff_and_absolute_working_directory(self):
        for mode, name, other in [('pixelpanel', 'pixelpanel-ui', 'spotify-matrix'),
                                  ('spotify', 'spotify-matrix', 'pixelpanel-ui')]:
            with self.subTest(mode=mode):
                actual, unit = service.make_unit(mode, '/opt/pixelpanel', 'paneluser')
                self.assertEqual(actual, name)
                self.assertIn('WorkingDirectory=/opt/pixelpanel\n', unit)
                self.assertIn(f'Conflicts={other}.service\n', unit)
                self.assertIn(f'{other}.service\n', unit.split('After=', 1)[1].split('\n\n')[0])
                self.assertNotIn('WorkingDirectory="', unit)
                self.assertIn('/opt/pixelpanel/.venv/bin/python', unit)
                self.assertIn('User=root' if mode == 'spotify' else 'SupplementaryGroups=gpio', unit)
        _, unit = service.make_unit('spotify', '/opt/spotify', 'paneluser')
        self.assertIn('--token-cache /opt/spotify/.cache/spotify_token.json', unit)

    def test_unsafe_unit_paths_and_user_are_rejected(self):
        for path in ['/opt/a b', '/opt/a%u', '/opt/a\nUser=root', '/opt/$(id)', '/opt/a"']:
            with self.subTest(path=path), self.assertRaises(ValueError):
                service.make_unit('pixelpanel', path, 'paneluser')
        with self.assertRaises(ValueError):
            service.make_unit('pixelpanel', '/opt/pixelpanel', 'user\nUser=root')

    def test_patch_preserves_indentation_and_is_idempotent(self):
        source = 'class Display:\n    def init(self):\n        options = RGBMatrixOptions()\n        options.rows = 64\n'
        result = patcher.patched(source)
        self.assertIn('        options.drop_privileges = False\n        options.rows', result)
        self.assertEqual(patcher.patched(result), result)

    def test_patch_refuses_unfamiliar_or_conflicting_source(self):
        for source in ['options = OtherOptions()\n',
                       'options = RGBMatrixOptions()\noptions = RGBMatrixOptions()\n',
                       'options = RGBMatrixOptions()\noptions.drop_privileges = True\n']:
            with self.subTest(source=source), self.assertRaises(ValueError):
                patcher.patched(source)


if __name__ == '__main__':
    unittest.main()
