#!/usr/bin/env bash
# Compile ordinary examples only. Keep them private until bundle.py verifies them.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .work
work=$(mktemp -d .work/examples.XXXXXXXX)
make_example() {
    local name=$1 id=$2 kind=$3 number=$4 port=$5 dest="$work/$1"
    ./q20 new "$name" --id "$id" --template "$kind" --port "$port" --target "$dest" >/dev/null
    if [[ "$name" == PocketTally ]]; then
        cp examples/PocketTally/main.qml "$dest/app/"
        cp examples/PocketTally/src/Model.hpp "$dest/app/src/"
    fi
    sed -i "s|<buildId>1</buildId>|<buildId>$number</buildId>|" "$dest/app/bar-descriptor.xml"
    (cd "$dest" && ./q20 build >/dev/null && ./q20 test)
}
make_example PocketTally org.example.pockettally standard 7 9175
make_example Q20KitCheck org.q20devkit.check standard 9 9176
make_example Q20NetCheck org.q20devkit.netcheck network 8 9177
make_example Q20HubCheck org.q20devkit.hubcheck hub 10 9178
printf '%s\n' "$work" > "$work/location"
mv "$work/location" .work/current-examples
