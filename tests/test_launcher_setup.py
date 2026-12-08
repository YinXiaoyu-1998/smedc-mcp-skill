"""Exercise the distributed helper using an isolated home and synthetic executables."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

HELPER = Path(__file__).resolve().parents[1] / "skills/smedc-mcp/scripts/launcher-config.mjs"


class LauncherSetupTests(unittest.TestCase):
    def test_paths_for_supported_hosts(self):
        code = """
          import { launcherConfig } from './skills/smedc-mcp/scripts/launcher-config.mjs';
          const config = (platform, home, env) => launcherConfig(platform, home, env, '1.2.3');
          console.log(JSON.stringify([
            config('win32', 'C:/unused', {LOCALAPPDATA: 'C:/User Data'}).command,
            config('darwin', '/User Data', {}).prefix,
            config('linux', '/home/test', {XDG_DATA_HOME: '/xdg'}).prefix,
            config('linux', '/home/test', {XDG_DATA_HOME: 'relative'}).prefix,
          ]))
        """
        paths = json.loads(subprocess.check_output(
            ["node", "--input-type=module", "-e", code], cwd=HELPER.parents[3], text=True))
        self.assertEqual(paths, [
            r"C:\User Data\SMEDC\launcher\versions\1.2.3\node_modules\.bin\smedc-mcp-launcher.cmd",
            "/User Data/Library/Application Support/SMEDC/launcher/versions/1.2.3",
            "/xdg/SMEDC/launcher/versions/1.2.3",
            "/home/test/.local/share/SMEDC/launcher/versions/1.2.3",
        ])

    @unittest.skipIf(os.name == "nt", "POSIX executable fixtures")
    def test_install_and_self_check_use_the_configuration_and_propagate_failure(self):
        with tempfile.TemporaryDirectory(prefix="smedc fixture ") as tmp:
            home = Path(tmp)
            env = dict(os.environ, HOME=tmp, XDG_DATA_HOME=tmp,
                       PATH=tmp + os.pathsep + os.environ["PATH"])
            link = home / "helper.mjs"
            link.symlink_to(HELPER)
            def run(action):
                return subprocess.run(["node", str(link), action], env=env, capture_output=True, text=True)
            config = json.loads(run("config").stdout)
            prefix = run("prefix").stdout.strip()
            self.assertTrue(Path(prefix).is_relative_to(home))
            npm = home / "npm"
            npm.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
            npm.chmod(0o700)
            installed = run("install")
            self.assertEqual(installed.returncode, 0, installed.stderr)
            self.assertEqual(installed.stdout.splitlines(), [
                "install", "--prefix", prefix, "--save-exact", run("package").stdout.strip()])
            shim = Path(config["command"])
            shim.parent.mkdir(parents=True)
            shim.write_text('#!/bin/sh\nprintf "%s\\n" "$1" "$SMEDC_BASE_URL"\nexit 7\n')
            shim.chmod(0o700)
            checked = run("self-check")
            self.assertEqual(checked.returncode, 7)
            self.assertEqual(checked.stdout.splitlines(), ["self-check", config["env"]["SMEDC_BASE_URL"]])

            for version, origin, expected in [
                (run("package").stdout.strip().split("@")[1], config["env"]["SMEDC_BASE_URL"], 0),
                ("0.0.0", config["env"]["SMEDC_BASE_URL"], 1),
                (run("package").stdout.strip().split("@")[1], "https://example.invalid", 1),
            ]:
                result = json.dumps(dict(ok=True, launcherVersion=version, serviceOrigin=origin))
                shim.write_text("#!/bin/sh\nprintf '%s\\n' '" + result + "'\n")
                self.assertEqual(run("self-check").returncode, expected)

            recommended = dict(ok=True, launcherVersion=run("package").stdout.strip().split("@")[1],
                               serviceOrigin=config["env"]["SMEDC_BASE_URL"],
                               server={"recommendedUpdateAvailable": True})
            shim.write_text("#!/bin/sh\nprintf '%s\\n' '" + json.dumps(recommended) + "'\n")
            checked = run("self-check")
            self.assertEqual(checked.returncode, 0)
            self.assertEqual(json.loads(checked.stdout), recommended)
            self.assertIn("upgrade recommended", checked.stderr)
