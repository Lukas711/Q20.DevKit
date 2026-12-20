#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
command -v g++ >/dev/null
python3 -m unittest discover -s tests -p 'test_*.py'
mkdir -p .work
work=$(mktemp -d .work/offline.XXXXXXXX)
d=examples/PocketTally
g++ -std=c++98 -I"$d/offline" -I"$d/src" "$d/offline/check.cpp" -o "$work/check"
"$work/check"
python3 tools/bundle.py --output "$work/dist"
python3 tools/check_release.py --output "$work/dist"
(cd "$work/dist" && sha256sum --check SHA256SUMS)
for pkg in "$work"/dist/*.tar.gz; do tar -xzf "$pkg" -C "$work"; done
for root in "$work/Q20.DevKit" "$work/q20-development/assets/Q20.DevKit"; do
    (cd "$root" && python3 tests/test_kit.py)
done
