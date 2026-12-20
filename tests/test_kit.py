"""Offline checks. No network, SDK or device needed."""
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch, Mock

ROOT = Path(__file__).resolve().parents[1]
kit = runpy.run_path(str(ROOT / "q20"))
demo = runpy.run_path(str(ROOT / "tests/accept_demo.py"))


class KitTests(unittest.TestCase):
    def setUp(self):
        (ROOT / ".work").mkdir(exist_ok=True)
        temp = tempfile.TemporaryDirectory(dir=ROOT / ".work")
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(temp.name)

    def cli(self, *args, ok=True):
        p = subprocess.run([str(ROOT / "q20"), *args], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0 if ok else 1, p.stdout + p.stderr)
        return json.loads(p.stdout if ok else p.stderr)

    def test_templates(self):
        for kind in kit["KINDS"]:
            cfg = self.cli("new", "Test", "--template", kind, "--target", kind)
            a = Path(kind) / "app"
            root = kit["descriptor"](cfg, a/"bar-descriptor.xml")
            self.assertIn('asset:///main.qml', (a/"src/main.cpp").read_text())
            ns = kit["NS"]
            self.assertNotIn("access_shared", [e.text for e in root.findall(ns+"permission")])
            self.assertEqual(cfg["id"], root.findtext(ns+"id"))
            self.assertTrue(os.access(Path(kind)/"q20", os.X_OK))
            self.assertEqual((a/"icon.png").read_bytes(), (ROOT/"templates/common/icon.png").read_bytes())
            self.assertEqual(root.findtext(ns+"icon/"+ns+"image"), "icon.png")
            notice = "Q20.DevKit-NOTICE.txt"
            self.assertEqual((a/notice).read_bytes(), (ROOT/notice).read_bytes())
            self.assertIn(notice, [e.text for e in root.findall(ns+"asset")])
            self.assertEqual((a/"Q20.DevKit-LICENSE.txt").read_bytes(), (ROOT/"LICENSE").read_bytes())
            self.assertIn("Q20.DevKit-LICENSE.txt", [e.text for e in root.findall(ns+"asset")])
            if kind == "hub":
                self.assertIn("pim:application/vnd.org.example.test.notice", (a/"bar-descriptor.xml").read_text())

    def test_rejects_wrong_qml_destination(self):
        cfg = self.cli("new", "Sample")
        xml = Path("Sample/app/bar-descriptor.xml")
        xml.write_text(xml.read_text().replace(">assets/main.qml<", ">main.qml<"))
        with self.assertRaisesRegex(ValueError, "assets/main.qml"):
            kit["descriptor"](cfg, xml)

    def test_protect_existing_project(self):
        Path("keep").write_text("unchanged")
        self.cli("new", "Test", "--target", ".", ok=False)
        self.assertEqual(Path("keep").read_text(), "unchanged")
        self.assertFalse(Path("app").exists())

    def test_validation(self):
        for args in [("../Bad",), ("Bad", "--id", "bad/id"), ("Bad", "--port", "65535")]:
            self.cli("new", *args, ok=False)

    def test_device_gate(self):
        for op in ("logs", "env", "state", "ui", "deploy", "run", "status", "launch", "routes"):
            self.assertIn("--device-ok", self.cli(op, ok=False)["error"])

    def test_deployment_tokens(self):
        parse = kit["parse_result"]
        for op, value in [("installApp","success"), ("terminateApp","Invalid"), ("terminateApp","Terminated"),
                          ("launchApp","running,123"), ("launchApp","123"), ("isAppRunning","false")]:
            self.assertEqual(parse(op, 0, "info\nresult::"+value+"\r\n"), value)
        for rc, value in [(0,"failure"), (1,"success"), (0,""), (0,"Invalid"), (0,"success\nresult::failure")]:
            with self.assertRaises(ValueError):
                parse("installApp", rc, "result::"+value)

    def test_qml_failure_after_launch(self):
        Path("build").mkdir()
        Path("build/probe.key").write_text("fixture")
        cfg = {"port": 9099, "id": "org.example.test"}
        info = dict(bar="build/Test.bar", probe=True, stamp="b1")
        http = Mock()
        http.getresponse.return_value.status = 200
        http.getresponse.return_value.read.side_effect = [
            b'{"appId":"org.example.test","buildStamp":"b1"}', b'{"app.state":"qml-error"}']
        responses = [Mock(returncode=0, stdout=b"result::"+t) for t in (b"Invalid",b"success",b"123",b"true")]
        loopback = "127.0.0.1"
        with patch.dict(os.environ, {"BB10_DEVICE": loopback, "BB10_PASSWORD": "fixture"}), \
             patch("subprocess.run", side_effect=responses) as sdk, patch("time.sleep"), \
             patch("http.client.HTTPConnection", return_value=http), patch("os.access", return_value=True):
            with self.assertRaisesRegex(ValueError, "qml-error"):
                kit["device"](cfg, info, "deploy", kit["environment"]())
            self.assertEqual([c.args[0][1] for c in sdk.call_args_list],
                             ["-terminateApp", "-installApp", "-launchApp", "-isAppRunning"])

    def test_source_change(self):
        self.cli("new", "Demo")
        os.chdir("Demo")
        before = kit["fingerprint"]()
        Path("app/main.qml").write_text("changed")
        self.assertNotEqual(before, kit["fingerprint"]())

    def test_demo_device_gate(self):
        for case in ("network", "hub", "review"):
            result = subprocess.run([sys.executable, str(ROOT/"tests/accept_demo.py"), case],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("--device-ok", result.stderr)

    def test_network_rejects_http_error(self):
        c = Mock()
        c.get.return_value = {"network.started": "0"}
        c.wait.return_value = {"network.roots":"125", "network.qt":"0", "network.http":"503"}
        c.ui.return_value = [{"text":"HTTP 503 / Qt 0"}]
        with patch("builtins.print"), self.assertRaisesRegex(ValueError, "HTTPS HEAD"):
            demo["network"](c)

    def test_hub_duplicate_detected(self):
        c = Mock()
        c.get.return_value = {"hub.published":"0"}
        c.ui.return_value = [{"text":"请在 Hub 打开测试条目"}]
        c.wait.side_effect = [{"uds.item":"0"}, {"uds.item":"0","uds.update":"501"}]
        with patch("builtins.print"), self.assertRaisesRegex(ValueError, "did not update"):
            demo["hub"](c)

    @unittest.skipUnless(shutil.which("g++"), "host g++ required")
    def test_hub_install_id(self):
        subprocess.run(["g++", "-std=c++98", "-I", ROOT/"templates/hub/src",
                        ROOT/"tests/hub_caller.cpp", "-o", "caller"], check=True)
        subprocess.run(["./caller"], check=True)

    def test_hub_requires_real_source(self):
        Path("q20.json").write_text(json.dumps({"template":"hub"}))
        c = Mock()
        state = {"last.caller":"other", "last.action":"bb.action.VIEW", "last.pim":"1",
                 "last.matched":"1", "last.done":"1"}
        c.get.return_value = state
        with patch.object(sys, "argv", ["accept_demo.py","review","--device-ok"]), \
             patch.dict(demo["main"].__globals__, {"Client":lambda: c}), patch("builtins.print"):
            with self.assertRaisesRegex(ValueError, "caller"):
                demo["main"]()
            state["last.caller"] = "hub"
            demo["main"]()
            state["last.done"] = "0"
            with self.assertRaisesRegex(ValueError, "done"):
                demo["main"]()

    def test_docs(self):
        for md in ROOT.rglob("*.md"):
            if ".work" in md.relative_to(ROOT).parts:
                continue
            for target in re.findall(r"\]\(([^)]+)\)", md.read_text()):
                if "://" not in target:
                    self.assertTrue((md.parent/target.split("#")[0]).exists(), f"{md} -> {target}")


if __name__ == "__main__":
    unittest.main()
