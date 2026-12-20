"""Run in a generated standard project, with explicit authorization."""
import argparse
import json
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument("--device-ok", action="store_true", required=True)
parser.parse_args()
def query(cmd):
    return json.loads(subprocess.check_output(["./q20", cmd, "--device-ok"]))

state = query("state")
if state.get("app.state") != "ready":
    raise SystemExit(str(state))
scene = query("ui")
if not scene.get("root") or "加一" not in json.dumps(scene, ensure_ascii=False):
    raise SystemExit("Expected the standard template button")
print("ready + standard button")
