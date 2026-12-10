from contextlib import redirect_stdout
from copy import deepcopy
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import generate, themes
from scripts.artifacts import ROOT, allowed_paths, check_artifact, source_config
from scripts.validate import validate


class ThemeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = source_config()

    def test_calendar_repeats_even_after_gaps_or_before_epoch(self):
        day = date(2026, 12, 10)
        order = ['classic-dark', 'classic-light', 'aperture-dark', 'aperture-light']
        for days in [-1, 0, 1, 2, 3, 4, 17, 81]:
            for _ in range(2):
                result = themes.release_for(self.config, day + timedelta(days=days))
                self.assertEqual(result['theme'], order[days % 4])

    def test_moscow_midnight_converts_the_instant_once(self):
        for hour, minute, expected in [(20, 59, 'classic-dark'), (21, 0, 'classic-light'), (23, 59, 'classic-light')]:
            utc = datetime(2026, 12, 10, hour, minute, tzinfo=timezone.utc)
            day = themes.local_day(self.config, utc)
            self.assertEqual(themes.release_for(self.config, day)['theme'], expected)

    def test_all_palettes_have_the_same_validated_contract(self):
        for theme in self.config['themes']:
            for key, value in [('banner', ['#ffffff'] * 7), ('base', 'orange'), ('extra', '#ffffff')]:
                c = deepcopy(self.config)
                c['themes'][theme][key] = value
                with self.assertRaises(ValueError):
                    themes.validate_config(c)
            c = deepcopy(self.config)
            del c['themes'][theme]['heat0']
            with self.assertRaises(ValueError):
                themes.validate_config(c)
        c = deepcopy(self.config)
        c['rotation']['order'][-1] = 'classic-dark'
        with self.assertRaises(ValueError):
            themes.validate_config(c)

    def test_classic_svg_bytes_match_the_pre_rotation_renderer(self):
        # Recorded at bde075b using this fixed snapshot, across all 22 assets per theme.
        stats = dict(login='Fiudeus', fetched_at='2026-12-10T00:00:00Z', source='fixture',
                     repos=2, stars=1, followers=3, following=1, days=None, languages=[])
        hashes = {'classic-dark':'ec13ec898ebdf09616c53418e1a4f082d6bbe25f624555c9333f7abb9c349976',
                  'classic-light':'763aae3f6cd92a7f951b3b06e40d785adfc07d7f8a4abcc798f6f51a42ada2c7'}
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            out = Path(tmp)
            generate.generate(self.config, stats, out)
            for theme, expected in hashes.items():
                paths = sorted(out.rglob(f'*-{theme}.svg'), key=lambda p: p.as_posix().replace('-classic-', '-'))
                self.assertEqual(len(paths), 22)
                self.assertEqual(sha256(b''.join(p.read_bytes() for p in paths)).hexdigest(), expected)

    def test_offline_date_and_forced_builds_never_advance_the_release(self):
        saved = (ROOT/themes.STATE).read_bytes()
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()), patch.object(themes, 'local_day', side_effect=AssertionError):
            out = Path(tmp)
            generate.main(['--out',tmp])
            allowed = allowed_paths(self.config)
            check_artifact(out, allowed)
            for name in allowed:
                self.assertEqual((out/name).read_bytes(), (ROOT/name).read_bytes(), name)
            for ix, theme in enumerate(self.config['rotation']['order']):
                day = date(2026,12,10) + timedelta(days=ix)
                generate.main(['--out',tmp, '--date',day.isoformat()])
                validate(out, self.config, artifact=True)
                readme = (out/'README.md').read_text()
                self.assertNotIn('prefers-color-scheme', readme)
                self.assertIn(f'session-still-{theme}.svg', readme)
                self.assertIn('prefers-reduced-motion', readme)
            generate.main(['--out', tmp, '--date', '2026-12-10', '--theme', 'aperture-light'])
            validate(out)
            with self.assertRaises(ValueError):
                validate(out, artifact=True)
            self.assertEqual(json.loads((out/themes.STATE).read_bytes())['theme'], 'aperture-light')
            (out/'unexpected.txt').touch()
            with self.assertRaises(ValueError):
                check_artifact(out, allowed)
        self.assertEqual((ROOT/themes.STATE).read_bytes(), saved)

    def test_refresh_and_offline_replay_share_one_release(self):
        snapshot = generate.github_stats.load_snapshot(ROOT/'data/github.json', 'Fiudeus')
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            build, replay = Path(tmp)/'build', Path(tmp)/'replay'
            with patch.object(generate.github_stats, 'fetch', return_value=snapshot), \
                 patch.object(themes, 'local_day', return_value=date(2027,1,1)) as clock:
                generate.main(['--refresh','--out',str(build)])
                clock.assert_called_once()
            validate(build, artifact=True)
            generate.main(['--snapshot',str(build/'data/github.json'), '--release',str(build/themes.STATE), '--out',str(replay)])
            for name in allowed_paths(self.config):
                self.assertEqual((build/name).read_bytes(), (replay/name).read_bytes(), name)
            saved = (build/themes.STATE).read_bytes()
            with patch.object(generate.github_stats, 'fetch', side_effect=RuntimeError), self.assertRaises(RuntimeError):
                generate.main(['--refresh','--out',str(build)])
            self.assertEqual((build/themes.STATE).read_bytes(), saved)

    def test_aperture_text_and_icon_contrast_on_actual_surfaces(self):
        def luminance(color):
            rgb = [v / 255 for v in bytes.fromhex(color[1:])]
            return sum(weight * (v / 12.92 if v <= .04045 else ((v+.055)/1.055)**2.4)
                       for weight, v in zip((.2126, .7152, .0722), rgb))
        def check(fg, bg, minimum):
            lo, hi = sorted((luminance(p[fg]), luminance(p[bg])))
            self.assertGreaterEqual((hi+.05)/(lo+.05), minimum, f'{theme} {fg}/{bg}')
        for theme in ('aperture-dark','aperture-light'):
            p = self.config['themes'][theme]
            for ink in ('text','muted','dim','red','lavender','pale','pink',):
                check(ink, 'base', 4.5)
            check('muted', 'chrome', 4.5)
            for paper, inks in [('badge_red', ('red','pink')), ('badge_lavender', ('lavender','pale'))]:
                check('text', paper, 4.5)
                for ink in inks:
                    check(ink, paper, 3)
            for contact in self.config['contacts'].values():
                check('base', contact['accent'], 3)
