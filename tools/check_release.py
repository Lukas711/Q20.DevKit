"""Offline checks for the Q20.DevKit source inventory and release artifacts."""
import argparse
import hashlib
from pathlib import Path, PurePosixPath
import re
import struct
import tarfile
import zlib
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / 'VERSION').read_text().strip()
SKILL = 'q20-development'
KIT = 'Q20.DevKit'
NOTICE = f'{KIT}-NOTICE.txt'
SOURCE_ARCHIVE = f'{KIT}-v{VERSION}.tar.gz'
SKILL_ARCHIVE = f'{KIT}-skill-v{VERSION}.tar.gz'
EXAMPLES = {'Q20KitCheck': 'org.q20devkit.check', 'Q20NetCheck': 'org.q20devkit.netcheck',
            'Q20HubCheck': 'org.q20devkit.hubcheck', 'PocketTally': 'org.example.pockettally'}
APP_ICON = 'templates/common/icon.png'
README_ICON = 'assets/branding/Q20.DevKit.png'
PREVIEW = 'assets/branding/social-preview.png'
IMAGES = {
    APP_ICON: (90, 90, 6),
    README_ICON: (512, 512, 6),
    PREVIEW: (1280, 640, 2),
    f'skills/{SKILL}/assets/icon-small.png': (32, 32, 6),
    f'skills/{SKILL}/assets/icon-large.png': (256, 256, 6),
}
RULES = {
    'host path': rb'/(?:home|Users)/[\w.-]+/|[A-Za-z]:\\Users\\',
    'local address': rb'(?<![\d.])(?:192\.168|172\.(?:1[6-9]|2[0-9]|3[01])|10\.(?!3\.1\.(?:12|995)\b)\d+)\.\d{1,3}\.\d{1,3}(?![\d.])',
    'private key': rb'-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----',
    'credential': rb'''(?i)(?:BB10_PASSWORD|BB10_DEVICE|API_KEY|ACCESS_TOKEN)\s*=\s*["']?[a-z0-9][^\s"',)]*''',
    'embedded probe secret': rb'''#define\s+Q20_KEY\s+"[0-9a-f]{48}"''',
    'token': rb'(?:gh[pousr]_|github_pat_)[a-zA-Z0-9_]{20,}',
    'private history': rb'\.scratch[/]|git[@][^\s]+:',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def scan(name, data):
    for rule, pattern in RULES.items():
        if re.search(pattern, data):
            raise ValueError(f'{name}: review {rule}')


def check_image(name, data):
    width, height, color = IMAGES[name]
    require(data[:8] == b'\x89PNG\r\n\x1a\n' and len(data) >= 45, f'{name}: invalid PNG')
    header = struct.pack('>IIBBBBB', width, height, 8, color, 0, 0, 0)
    require(data[12:16] == b'IHDR' and data[16:29] == header, f'{name}: size or color mismatch')
    # Release PNGs are stripped of descriptive metadata.
    pos, parts = 8, []
    while pos + 12 <= len(data):
        size, tag = struct.unpack_from('>I4s', data, pos)
        end = pos + 8 + size
        require(end + 4 <= len(data) and tag in (b'IHDR', b'IDAT', b'IEND'), f'{name}: PNG chunk')
        require(zlib.crc32(data[pos+4:end]) == int.from_bytes(data[end:end+4], 'big'), f'{name}: CRC')
        if tag == b'IDAT':
            parts.append(data[pos+8:end])
        pos = end + 4
        if tag == b'IEND':
            break
    require(pos == len(data) and data[-8:-4] == b'IEND' and parts, f'{name}: incomplete PNG')
    expected = height * (1 + width * (4 if color == 6 else 3))
    stream = zlib.decompressobj()
    pixels = stream.decompress(b''.join(parts), expected + 1)
    require(stream.eof and not stream.unused_data and len(pixels) == expected, f'{name}: pixel data')


def sources():
    require(re.fullmatch(r'\d+\.\d+\.\d+', VERSION), 'invalid VERSION')
    license_text = (ROOT/'LICENSE').read_text()
    require(license_text.startswith('MIT License\n\nCopyright (c) 2026 Lukas711\n')
            and 'The above copyright notice' in license_text, 'review MIT notice')
    inventory = ROOT / 'tools/source-files.txt'
    require(not inventory.is_symlink(), 'invalid inventory')
    entries = inventory.read_text().splitlines()
    require(entries == sorted(set(entries)), 'review and sort source-files.txt')
    actual = set()
    for path in ROOT.rglob('*'):
        rel = path.relative_to(ROOT)
        if rel.parts[0] in {'.work', 'dist', '.git'} or '__pycache__' in rel.parts:
            continue
        require(not path.is_symlink(), f'symlink: {rel}')
        if path.is_file():
            actual.add(rel.as_posix())
    require(set(entries) == actual, f'check source inventory: {set(entries) ^ actual}')
    for name in entries:
        path = ROOT / name
        require(bool(path.stat().st_mode & 0o111) == (name == 'q20' or name.endswith('.sh')),
                f'unexpected executable permission: {name}')
        require(path.stat().st_size < 1024 * 1024, f'oversize: {name}')
        require(not re.search(r'(?i)(?:\.(?:key|env|pem|log|bar|p12|pfx|jks|so|pyc|zip|gz)|/key.hpp)$', name), name)
        data = path.read_bytes()
        if name in IMAGES:
            check_image(name, data)
        else:
            require(b'\x00' not in data, f'unexpected binary: {name}')
            data.decode('utf-8')
        scan(name, data)
    for name in ['README.md', 'README.zh-CN.md', 'RELEASE_NOTES.md', 'CHANGELOG.md']:
        require(VERSION in (ROOT / name).read_text(), f'version mismatch: {name}')
    require(set(IMAGES) <= actual, 'missing release artwork')
    validate_branding()
    return entries


def validate_branding():
    english, chinese = (p.replace('\n', ' ') for p in (ROOT/NOTICE).read_text().strip().split('\n\n'))
    require('independent community project' in english and 'BlackBerry Limited' in english
            and '独立' in chinese and '无关联' in chinese, 'review disclaimer')
    for name, statement in [('README.md', english), ('README.zh-CN.md', chinese),
                            ('RELEASE_NOTES.md', english), ('THIRD_PARTY_NOTICES.md', english),
                            (f'skills/{SKILL}/SKILL.md', english)]:
        require(statement in (ROOT/name).read_text(), f'disclaimer mismatch: {name}')
    for name in ('README.md', 'README.zh-CN.md', 'RELEASE_NOTES.md'):
        body = (ROOT/name).read_text()
        require(body.startswith('# ' + KIT) and SKILL_ARCHIVE in body, f'name mismatch: {name}')
    for name in ('README.md', 'README.zh-CN.md'):
        require(f'src="{README_ICON}"' in (ROOT/name).read_text(), f'{name}: icon link')
    metadata = (ROOT/f'skills/{SKILL}/agents/openai.yaml').read_text()
    for size in ('small', 'large'):
        require(f'icon_{size}: "./assets/icon-{size}.png"' in metadata, f'Skill {size} icon')
    require(f'display_name: "{KIT}"' in metadata and f'${SKILL}' in metadata, 'Skill name mismatch')


def layouts(entries):
    full = {f'{KIT}/{name}': name for name in entries}
    # Preserve the complete kit in assets so its docs, tests and tools still work.
    standalone = {f'{SKILL}/assets/{key}': value for key, value in full.items()}
    standalone[f'{SKILL}/LICENSE'] = 'LICENSE'
    standalone[f'{SKILL}/{NOTICE}'] = NOTICE
    for name in entries:
        if name.startswith(f'skills/{SKILL}/'):
            standalone[name[len('skills/'):]] = name
    return {SOURCE_ARCHIVE: full, SKILL_ARCHIVE: standalone}


def check_bar(path):
    app = path.stem
    expected = {'native/' + NOTICE, 'native/Q20.DevKit-LICENSE.txt', 'META-INF/MANIFEST.MF', 'native/bar-descriptor.xml', 'native/' + app + '.so',
                'native/assets/main.qml', 'native/icon.png', 'native/assets/.assets.index'}
    if app == 'Q20HubCheck':
        expected.add('public/assets/hub.png')
    with zipfile.ZipFile(path) as z:
        require(set(z.namelist()) == expected and len(z.namelist()) == len(expected), f'{app}: BAR files')
        require(z.read('native/Q20.DevKit-LICENSE.txt') == (ROOT/'LICENSE').read_bytes(),
                f'{app}: incorrect license')
        require(z.read('native/' + NOTICE) == (ROOT/NOTICE).read_bytes(),
                f'{app}: incorrect disclaimer')
        icon = (ROOT/APP_ICON).read_bytes()
        require(z.read('native/icon.png') == icon, f'{app}: stale launcher icon')
        if app == 'Q20HubCheck':
            require(z.read('public/assets/hub.png') == icon, 'stale Hub icon')
        meta = z.read('META-INF/MANIFEST.MF').decode().splitlines()
        for value in [f'Package-Name: {EXAMPLES[app]}', 'Package-Architecture: armle-v7',
                      'Entry-Point-Type: Qnx/Cascades', 'Entry-Point-Icon: native/icon.png',
                      'Application-Development-Mode: false']:
            require(meta.count(value) == 1, f'{app}: {value}')
        for member in expected:
            data = z.read(member)
            scan(member, data.replace(b'BlackBerry 10/10.' b'0.9.0', b'platform') if member == 'META-INF/MANIFEST.MF' else data)
            for marker in [b'X-Q20-Key:', b'wrong probe key', b'demo.click', b'hub.reject', b'/cmd/']:
                require(marker not in data, f'{app}: diagnostic marker')


def checksums(out, names):
    return ''.join(f'{hashlib.sha256((out/n).read_bytes()).hexdigest()}  {n}\n' for n in sorted(names))


def check(out):
    entries = sources()
    archives = layouts(entries)
    names = set(archives) | {'RELEASE_NOTES.md'}
    if any(out.glob('*.bar')):
        names.update(name + '.bar' for name in EXAMPLES)
    require({p.name for p in out.iterdir()} == names | {'SHA256SUMS'}, 'unexpected or missing artifacts')
    require(all(p.is_file() and not p.is_symlink() for p in out.iterdir()), 'unexpected output type')
    require((out/'SHA256SUMS').read_text() == checksums(out, names), 'checksum mismatch')
    require((out/'RELEASE_NOTES.md').read_bytes() == (ROOT/'RELEASE_NOTES.md').read_bytes(), 'notes mismatch')
    for filename, mapping in archives.items():
        with tarfile.open(out / filename, 'r:gz') as archive:
            require(sorted(archive.getnames()) == sorted(mapping), f'{filename}: archive inventory')
            for item in archive:
                src = ROOT / mapping[item.name]
                require(item.isfile() and not PurePosixPath(item.name).is_absolute(), item.name)
                require((item.mode & 0o7777) == (0o755 if src.stat().st_mode & 0o111 else 0o644), item.name)
                require(not item.uname and not item.gname and item.uid == item.gid == 0, item.name)
                require(archive.extractfile(item).read() == src.read_bytes(), f'{item.name}: content mismatch')
    for path in out.glob('*.bar'):
        check_bar(path)
    print(f'Checked {len(names)} artifacts against {len(entries)} reviewed source files')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=ROOT/'dist')
    check(parser.parse_args().output)
