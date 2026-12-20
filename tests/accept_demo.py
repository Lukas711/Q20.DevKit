"""Run in a generated network or hub probe project. Uses only its own demo data."""
import argparse
import http.client
import ipaddress
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def require(ok, message):
    if not ok:
        raise ValueError(message)


class Client:
    def __init__(self):
        self.cfg = json.loads(Path("q20.json").read_text())
        self.info = json.loads(subprocess.check_output(["./q20", "test"]))
        require(self.info["probe"], "build --probe required")
        self.host = str(ipaddress.IPv4Address(os.environ["BB10_DEVICE"]))
        self.key = Path("build/probe.key").read_text().strip()
        self.card = False
        self.verify()

    def get(self, path):
        conn = http.client.HTTPConnection(self.host, self.cfg["port"] + int(self.card), timeout=6)
        try:
            conn.request("GET", path, headers={"X-Q20-Key": self.key})
            response = conn.getresponse()
            require(response.status == 200, f"{path} HTTP {response.status}")
            return json.loads(response.read())
        finally:
            conn.close()

    def verify(self):
        env = self.get("/env")
        require((env.get("appId"), env.get("buildStamp")) == (self.cfg["id"], self.info["stamp"]),
                "Wrong build or project")

    def command(self, name):
        self.verify()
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


def network(c):
    for i in range(2):
        number = int(c.get("/state")["network.started"]) + 1
        c.command("demo.click")
        state = c.wait(lambda s: s.get("network.finished") == str(number))
        text = c.ui()[0]["text"]
        print(json.dumps({"state":state,"label":text},ensure_ascii=False), flush=True)
        require(int(state["network.roots"]) > 0 and state["network.qt"] == "0" and
                200 <= int(state["network.http"]) < 300 and
                text == "HTTP " + state["network.http"] + " / Qt 0", "HTTPS HEAD or UI failed")


def hub(c):
    for i in range(2):
        n = int(c.get("/state")["hub.published"]) + 1
        c.command("demo.click")
        state = c.wait(lambda s: s.get("hub.published") == str(n), 8)
        require("请在 Hub" in c.ui()[0]["text"], "Publication status missing")
        print(json.dumps(state), flush=True)
        if i:
            require(state.get("uds.update") == "0", "Second publication did not update")
    for mode in ("open", "reject", "open"):
        c.command("hub." + mode)
        c.card = True
        try:
            for attempt in range(16):
                try:
                    c.verify()
                    break
                except OSError:
                    if attempt == 15:
                        raise
                    time.sleep(.4)
            expected = "0" if mode == "reject" else "1"
            state = c.wait(lambda s: s.get("hub.pooled") == "0" and s.get("hub.matched") == expected, 6)
            require(state["hub.card"] == "1" and state["hub.pim"] == "1" and
                    state["hub.caller"] == "other" and state["hub.action"] == "bb.action.VIEW",
                    "Card route mismatch")
            text = c.ui()[0]["text"]
            print(json.dumps({"case":mode, "state":state, "label":text}, ensure_ascii=False), flush=True)
            require(text == ("未匹配测试条目" if mode == "reject" else "已打开本地测试条目"), "Card UI mismatch")
            c.command("hub.close")
        finally:
            c.card = False
        parent = c.wait(lambda s: s.get("hub.closed") == "1", 8)
        require(parent.get("hub.broker") == "0", str(parent))
        print(json.dumps({"broker":parent["hub.broker"], "closed":parent["hub.closed"]}), flush=True)
        time.sleep(.8)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=["network", "hub", "review"])
    parser.add_argument("--device-ok", required=True, action="store_true")
    args = parser.parse_args()
    project = json.loads(Path("q20.json").read_text())
    require(project["template"] == ("hub" if args.case == "review" else args.case), "Wrong template")
    c = Client()
    if args.case == "review":
        c.command("hub.review")
        state = c.get("/state")
        print(json.dumps(state))
        for key, value in {"caller":"hub", "matched":"1", "done":"1", "action":"bb.action.VIEW", "pim":"1"}.items():
            require(state.get("last." + key) == value, "Real Hub evidence incomplete: " + key)
    elif args.case == "network":
        network(c)
    else:
        hub(c)


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError, http.client.HTTPException) as error:
        sys.exit(str(error))
