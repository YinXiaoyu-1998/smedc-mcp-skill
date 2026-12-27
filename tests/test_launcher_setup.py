"""Offline layout contracts and opt-in tests of a real install in a disposable root."""
import json
import os
from pathlib import Path, PureWindowsPath
import shutil
import subprocess
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills/smedc-mcp"
SCRIPTS = SKILL / "scripts"
HELPER = SCRIPTS / "launcher-config.mjs"


class LauncherSetupTests(unittest.TestCase):
    def test_all_platforms_use_explicit_node_and_js(self):
        code = """
          import { launcherConfig } from './launcher-config.mjs';
          const layout = (p, arch, env={}) => launcherConfig(p, '/User Data/测试', env, '1.2.3', arch);
          console.log(JSON.stringify(['arm64','x64'].flatMap(arch=>[
            layout('win32', arch, {LOCALAPPDATA:'C:/User Data/测试'}),
            layout('darwin', arch, {XDG_DATA_HOME:'/other'}),
            layout('linux',arch,{XDG_DATA_HOME:'/xdg'}),
            layout('linux',arch,{XDG_DATA_HOME:'relative'})
          ])))
        """
        configs = json.loads(subprocess.check_output(
            ["node", "--input-type=module", "-e", code], cwd=SCRIPTS, text=True, encoding="utf-8"))
        for i, layout in enumerate(configs):
            arch = "arm64" if i < 4 else "x64"
            platform = ["win32", "darwin", "linux", "linux"][i % 4]
            root = ["C:/User Data/测试", "/User Data/测试/Library/Application Support",
                    "/xdg", "/User Data/测试/.local/share"][i % 4] + "/SMEDC"
            js = root + "/launcher/versions/1.2.3/node_modules/smedc-mcp-launcher/dist/index.js"
            runtime = root + f"/runtime/versions/{layout['nodeVersion']}/{platform}-{arch}"
            if platform == "win32":
                exe = str(PureWindowsPath(runtime, "node.exe"))
                js = str(PureWindowsPath(js))
            else:
                exe = runtime + "/bin/node"
            self.assertEqual(layout["config"], {"command": exe, "args": [js, "serve"],
                             "env": {"SMEDC_BASE_URL": "https://api.smedatacenter.xyz"}})

    def test_rejects_unsupported_architecture_and_escaping_generation(self):
        code = """
          import { launcherConfig } from './launcher-config.mjs';
          import { throws } from 'node:assert/strict';
          for (const [arch, gen] of [['arm','1.2.3'], ['x64','../other'], ['arm64','1.2.3-../bad']])
            throws(()=>launcherConfig('linux','/tmp',{},'1.2.3',arch,gen))
          throws(()=>launcherConfig('win32','C:/home',{LOCALAPPDATA:'relative'},'1.2.3'))
        """
        subprocess.run(["node", "--input-type=module", "-e", code], cwd=SCRIPTS, check=True)

    def test_host_readback_rejects_stale_entry_and_injected_options(self):
        code = """
          import {launcherConfig, matchesEntry} from './launcher-config.mjs';
          import assert from 'node:assert/strict';
          const {config} = launcherConfig("darwin","/Users/Local User",{},"1.2.3","arm64");
          assert.ok(matchesEntry(config,config));
          for(const changed of [
            {command:"/usr/local/bin/node"}, {args:["serve"]}, {args:["/other.js","serve"]},
            {env:{...config.env,NODE_OPTIONS:"unexpected"}}, {args:[...config.args,"extra"]},
            {env:{SMEDC_BASE_URL:"https://other.invalid"}}, {command:"npx"}
          ]) assert.equal(matchesEntry({...config,...changed},config),false);
        """
        subprocess.run(["node","--input-type=module","-e",code],cwd=SCRIPTS,check=True)

    def test_host_node_cannot_run_installer_or_old_command(self):
        with tempfile.TemporaryDirectory() as home:
            env = dict(os.environ, HOME=home, LOCALAPPDATA=home, XDG_DATA_HOME=home)
            for action in ("install", "self-check", "command", "logout"):
                result = subprocess.run(["node", str(HELPER), action], capture_output=True, env=env)
                self.assertNotEqual(result.returncode, 0)
            self.assertFalse((Path(home) / "SMEDC").exists())


@unittest.skipUnless(os.getenv("SMEDC_TEST_BOOTSTRAP") == "1", "requires release downloads")
class NativeInstallTests(unittest.TestCase):
    def test_install_reuse_and_recovery(self):
        with tempfile.TemporaryDirectory(prefix="企业智脑 Node ") as tmp:
            home = Path(tmp)
            env = dict(os.environ, HOME=tmp, XDG_DATA_HOME=tmp, LOCALAPPDATA=tmp, USERPROFILE=tmp,
                       NODE_OPTIONS="--require=./must-not-load.cjs", NODE_PATH="untrusted")
            if os.name == "nt":
                command = [shutil.which("powershell.exe"), "-NoProfile", "-NonInteractive", "-File",
                           str(SCRIPTS / "bootstrap.ps1")]
            else:
                command = ["/bin/sh", str(SCRIPTS / "bootstrap.sh")]
                env["PATH"] = "/usr/bin:/bin"
            def run(*args, fails=False, payload=None):
                result = subprocess.run(command + list(args), env=env, cwd=home, capture_output=True,
                                        text=True, encoding="utf-8", input=payload, timeout=960)
                if fails:
                    self.assertNotEqual(result.returncode, 0, args)
                    return
                self.assertEqual(result.returncode, 0, (args, result.stderr[-420:]))
                return result.stdout.strip()

            run("preflight", fails=True)
            first = json.loads(run("install"))
            self.assertTrue(first["ok"])
            self.assertIs(first["activationRecorded"], False)
            self.assertGreater(first["tools"], 0)
            self.assertEqual(first, json.loads(run("preflight")))
            self.assertEqual(first, json.loads(run("install")))
            config = json.loads(run("config"))
            node, js = Path(config["command"]), Path(config["args"][0])
            for f in (node, js):
                self.assertTrue(f.is_file() and f.resolve().is_relative_to(home.resolve()))
            self.assertEqual(config["args"][1:], ["serve"])
            self.assertEqual(run("--version"), first["launcherVersion"])
            self.assertEqual(json.loads(run("verify-entry", payload=json.dumps(config)))["generation"],
                             first["generation"])
            run("verify-entry", payload="not json", fails=True)
            run("command", fails=True)
            run("active-config", fails=True)
            run("activate", "stale", fails=True)
            activated = json.loads(run("activate", first["generation"]))
            self.assertEqual(activated, {**first, "activationRecorded": True})
            self.assertEqual(activated, json.loads(run("preflight")))
            self.assertEqual(json.loads(run("active-config")), config)
            state = json.loads(run("inventory"))
            self.assertEqual(state["slots"]["active"]["generation"], first["generation"])
            self.assertNotIn("prepared", state["slots"])
            self.assertTrue(state["launchers"][0]["managed"])

            # Failed validation must neither run untrusted code nor change the old slot.
            js.write_text("throw Error('untrusted')", encoding="utf-8")
            run("preflight", fails=True)
            run("config", fails=True)
            second = json.loads(run("install"))
            self.assertNotEqual(first["generation"], second["generation"])
            self.assertIs(second["activationRecorded"], False)
            self.assertEqual(js.read_text(), "throw Error('untrusted')")
            slots = json.loads(run("inventory"))["slots"]
            self.assertEqual(slots["active"]["generation"], first["generation"])
            self.assertEqual(slots["prepared"]["generation"], second["generation"])
            run("activate", first["generation"], fails=True)
            run("activate", second["generation"])
            self.assertNotEqual(config, json.loads(run("active-config")))
            self.assertEqual(node, Path(json.loads(run("config"))["command"]))
            active = node.parents[3 if os.name == "nt" else 4] / "active.json"
            metadata = json.loads(active.read_text())
            metadata["launcherVersion"] = "999.0.0"
            active.write_text(json.dumps(metadata))
            run("install", fails=True)
            self.assertEqual(json.loads(active.read_text()), metadata)
