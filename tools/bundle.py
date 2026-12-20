"""Create versioned Q20.DevKit source and standalone skill candidates offline."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile

from check_release import ROOT, EXAMPLES, check, checksums, layouts, require, sources


def add_examples(out):
    base = (ROOT / (ROOT/'.work/current-examples').read_text().strip()).resolve()
    require(base.parent == ROOT/'.work' and base.name.startswith('examples.'), 'run tools/examples.sh')
    for name, app_id in EXAMPLES.items():
        project = base / name
        result = json.loads(subprocess.check_output([ROOT/'q20', 'test'], cwd=project))
        require(result['probe'] is False and result['id'] == app_id and
                result['bar'] == f'build/{name}.bar', f'{name}: expected a verified ordinary build')
        dest = out / (name+'.bar')
        shutil.copyfile(project/result['bar'], dest)
        require(hashlib.sha256(dest.read_bytes()).hexdigest() == result['sha256'],
                f'{name}: copied BAR differs from test result')


def bundle(output, examples=False):
    archives = layouts(sources())
    require(not output.is_symlink(), 'unexpected output symlink')
    output.mkdir(parents=True, exist_ok=True)
    output = output.resolve()
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        out = Path(tmp)
        for filename, mapping in archives.items():
            with gzip.GzipFile(str(out/filename), 'wb', mtime=0) as stream, \
                    tarfile.open(mode='w', fileobj=stream) as archive:
                for target, rel in sorted(mapping.items()):
                    src = ROOT / rel
                    item = tarfile.TarInfo(target)
                    item.size = src.stat().st_size
                    item.mode = 0o755 if src.stat().st_mode & 0o111 else 0o644
                    with src.open('rb') as body:
                        archive.addfile(item, body)
        shutil.copyfile(ROOT/'RELEASE_NOTES.md', out/'RELEASE_NOTES.md')
        if examples:
            add_examples(out)
        (out/'SHA256SUMS').write_text(checksums(out, [p.name for p in out.iterdir()]))
        check(out)
        require(all(p.is_file() and not p.is_symlink() and (out/p.name).is_file()
                    for p in output.iterdir() if p != out), 'use an empty output directory or the same artifact set')
        for p in out.iterdir():
            p.replace(output/p.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--examples', action='store_true')
    parser.add_argument('--output', type=Path, default=ROOT/'dist')
    args = parser.parse_args()
    bundle(args.output, args.examples)
