"""Regression checks for the local publication gate."""
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import check_release as review
import bundle


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        (ROOT/'.work').mkdir(exist_ok=True)
        directory = tempfile.TemporaryDirectory(dir=ROOT/'.work')
        self.addCleanup(directory.cleanup)
        self.out = Path(directory.name)

    def test_reject_private_data(self):
        for secret in (b'BB10_PASSWORD' + b'=test-only', b'192.' + b'168.0.1',
                       b'/home' + b'/user/app', b'-----BEGIN ' + b'PRIVATE KEY-----',
                       b'github_pat_' + b'x'*32, b'#define Q20_KEY "' + b'1'*48 + b'"'):
            with self.subTest(pattern=secret[:4]), self.assertRaises(ValueError):
                review.scan('fixture', secret)

    def test_unexpected_content(self):
        bundle.bundle(self.out)
        (self.out/'extra.txt').write_text('extra')
        with self.assertRaisesRegex(ValueError, 'unexpected'):
            review.check(self.out)

    def test_tamper_even_after_rehash(self):
        bundle.bundle(self.out)
        path = self.out/'RELEASE_NOTES.md'
        path.write_text('stale')
        names = [p.name for p in self.out.iterdir() if p.name != 'SHA256SUMS']
        (self.out/'SHA256SUMS').write_text(review.checksums(self.out, names))
        with self.assertRaisesRegex(ValueError, 'notes mismatch'):
            review.check(self.out)

    def test_licenses_in_archives(self):
        layouts = review.layouts(review.sources())
        full, skill = layouts[review.SOURCE_ARCHIVE], layouts[review.SKILL_ARCHIVE]
        self.assertEqual(full['Q20.DevKit/LICENSE'], 'LICENSE')
        self.assertEqual(skill['q20-development/LICENSE'], 'LICENSE')
        self.assertEqual(skill['q20-development/assets/Q20.DevKit/LICENSE'], 'LICENSE')

    def test_project_branding(self):
        review.validate_branding()
        archives = review.layouts(review.sources())
        name = 'Q20.DevKit-NOTICE.txt'
        self.assertEqual(archives[review.SOURCE_ARCHIVE]['Q20.DevKit/' + name], name)
        self.assertEqual(archives[review.SKILL_ARCHIVE]['q20-development/' + name], name)
        self.assertEqual(archives[review.SKILL_ARCHIVE]['q20-development/assets/Q20.DevKit/' + name], name)

    def test_icon_size_and_integrity(self):
        image = (ROOT/review.APP_ICON).read_bytes()
        with self.assertRaisesRegex(ValueError, 'size'):
            review.check_image(review.README_ICON, image)
        with self.assertRaisesRegex(ValueError, 'CRC'):
            review.check_image(review.APP_ICON, image[:-1] + bytes([image[-1] ^ 1]))

    def test_skill_icons_in_both_archives(self):
        layouts = review.layouts(review.sources())
        for size in ('small', 'large'):
            name = f'q20-development/assets/icon-{size}.png'
            self.assertEqual(layouts[review.SKILL_ARCHIVE][name], 'skills/' + name)
            self.assertEqual(layouts[review.SOURCE_ARCHIVE]['Q20.DevKit/skills/' + name], 'skills/' + name)

    def test_renamed_probe(self):
        path = self.out/'Q20KitCheck.bar'
        with zipfile.ZipFile(path, 'w') as archive:
            archive.writestr('META-INF/MANIFEST.MF', '\n'.join([
                'Package-Name: org.q20devkit.check', 'Package-Architecture: armle-v7',
                'Entry-Point-Type: Qnx/Cascades', 'Entry-Point-Icon: native/icon.png',
                'Application-Development-Mode: false']))
            archive.writestr('native/icon.png', (ROOT/review.APP_ICON).read_bytes())
            for name in ['bar-descriptor.xml', 'assets/main.qml', 'assets/.assets.index']:
                archive.writestr('native/'+name, 'fixture')
            archive.writestr('native/Q20.DevKit-LICENSE.txt', (ROOT/'LICENSE').read_bytes())
            archive.writestr('native/' + review.NOTICE, (ROOT/review.NOTICE).read_bytes())
            archive.writestr('native/Q20KitCheck.so', 'X-Q20-Key:')
        with self.assertRaisesRegex(ValueError, 'diagnostic marker'):
            review.check_bar(path)

    def test_stale_bar_not_implicitly_included(self):
        (self.out/'Q20KitCheck.bar').write_bytes(b'old')
        with self.assertRaisesRegex(ValueError, 'empty output'):
            bundle.bundle(self.out)
        self.assertFalse((self.out/'SHA256SUMS').exists())


if __name__ == '__main__':
    unittest.main()
