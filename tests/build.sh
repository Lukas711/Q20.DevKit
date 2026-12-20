#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .work
trial="$(mktemp -d .work/check.XXXXXXXX)"
for kind in minimal standard network hub; do
    dest="$trial/$kind"
    ./q20 new "Demo$kind" --template "$kind" --target "$dest" >/dev/null
    (
        cd "$dest"
        ./q20 build --probe >/dev/null
        ./q20 test
        ./q20 package >/dev/null
        ./q20 test
        python3 - <<'CHECK'
import json
from pathlib import Path
from zipfile import ZipFile

cfg = json.loads(Path("q20.json").read_text())
for probe in (True, False):
    suffix = ".probe.bar" if probe else ".bar"
    with ZipFile(Path("build")/(cfg["name"] + suffix)) as z:
        code = z.read("native/" + cfg["name"] + ".so")
        manifest = z.read("META-INF/MANIFEST.MF")
        icon = Path("app/icon.png").read_bytes()
        assert z.read("native/icon.png") == icon
        assert b"Entry-Point-Icon: native/icon.png" in manifest
        if cfg["template"] == "hub":
            assert z.read("public/assets/hub.png") == icon
        for filename in ("Q20.DevKit-LICENSE.txt", "Q20.DevKit-NOTICE.txt"):
            assert z.read("native/" + filename) == (Path("app")/filename).read_bytes()
        assert (b"demo.click" in code) == (probe and cfg["template"] in ("network", "hub"))
        assert (b"hub.reject" in code) == (probe and cfg["template"] == "hub")
        assert (b"network.started" in code) == (probe and cfg["template"] == "network")
        assert (b"access_internet" in manifest) == (probe or cfg["template"] == "network")
        if cfg["template"] == "hub":
            assert "public/assets/hub.png" in z.namelist()
            assert b"uris=pim:application/vnd." + cfg["id"].encode() + b".notice" in manifest
CHECK
    )
done
echo "Artifacts: $trial"
