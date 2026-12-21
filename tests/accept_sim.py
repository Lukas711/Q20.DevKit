"""Run template acceptance against a ready, loopback-only BB10 simulator.

Run in a generated project's root after q20sim.py run --probe.
The network case expects restricted failure by default and two successful requests when the VM was started with Q20_SIM_NET=open.
The hub case writes synthetic guest data; restore a clean snapshot afterwards.
"""
import argparse
import json
from pathlib import Path
import runpy
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sim = runpy.run_path(str(ROOT / "simulator/q20sim.py"))
demo = runpy.run_path(str(ROOT / "tests/accept_demo.py"))
require = sim["require"]


class SimulatorClient:
    def __init__(self, cfg, info):
        self.cfg = cfg
        self.info = info
        self.card = False

    def verify(self):
        return sim["verify_probe"](self.cfg, self.info, self.card)

    def get(self, path):
        port, key, _ = self.verify()
        return json.loads(sim["probe_get"](port, key, path))

    def command(self, name):
        result = self.get("/cmd/" + name)
        require(result.get("result") == "queued", str(result))

    def wait(self, match, timeout=30):
        end = time.monotonic() + timeout
        while True:
            state = self.get("/state")
            if match(state):
                return state
            require(time.monotonic() < end, f"Timeout {state}")
            time.sleep(.4)

    def ui(self):
        return json.loads(self.get("/cmd/ui.dump")["result"])["root"]["children"][0]["children"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["minimal", "standard", "network", "hub"])
    case = parser.parse_args().case
    require(sim["ENGINE"] in ("docker", "podman"), "Use Docker or Podman")
    require(sim["container_running"]() and sim["RUN"].joinpath("qmp.sock").exists(),
            "Start the local simulator first")
    kit = sim["load_kit"]()
    cfg = sim["load_project"](kit)
    require(cfg["template"] == case, "Wrong template")
    info = sim["load_sim_build"](kit, cfg)
    require(info["probe"] and info["arch"] == "x86", "An x86 probe build is required")
    rc, out = sim["deploy_tool"](kit["environment"](), "listDeviceInfo", timeout=60)
    require(rc == 0, "Simulator deployment service unavailable")
    model = sim["device_info"](out)
    require(model["os"] == "10.3.1.995", "Expected BB10 simulator 10.3.1.995")
    c = SimulatorClient(cfg, info)
    require(c.get("/state").get("app.state") == "ready", "Application not ready")
    if case == "minimal":
        require(c.ui()[0]["text"] == "你好，" + cfg["name"], "Unexpected label")
    elif case == "standard":
        nodes = c.ui()
        before = int(nodes[1]["text"].removeprefix("次数 "))
        x, y, w, h = nodes[2]["frame"]
        require(nodes[2]["text"] == "加一" and w > 0 and h > 0, "Missing counter button")
        sim["cmd_tap"](argparse.Namespace(x=x + w // 2, y=y + h // 2, frame=False))
        end = time.monotonic() + 10
        while c.ui()[1]["text"] != f"次数 {before + 1}":
            require(time.monotonic() < end, "Counter did not increment")
            time.sleep(.2)
    elif case == "network":
        net = sim["read_state"]().get("net", "restricted")
        if net == "open":
            demo["network"](c)
        else:
            number = int(c.get("/state")["network.started"]) + 1
            c.command("demo.click")
            state = c.wait(lambda s: s.get("network.finished") == str(number), 60)
            require(int(state["network.roots"]) > 0 and state["network.http"] == "0"
                    and state["network.qt"] != "0", "Expected restricted guest network failure")
            require(c.ui()[0]["text"] == "HTTP 0 / Qt " + state["network.qt"], "Network UI mismatch")
            print(json.dumps({"network": state, "label": c.ui()[0]["text"]}, ensure_ascii=False))
    else:
        demo["hub"](c)
    print(json.dumps({"case": case, "evidence": "SIMULATOR-OBSERVED", "passed": True}))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, IndexError, TypeError) as error:
        sys.exit(str(error))
