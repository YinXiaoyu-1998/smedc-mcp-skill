"""Offline tests. Synthetic archives exercise the installer without real user state."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/smedc-mcp/scripts"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ManifestTests(unittest.TestCase):
    def test_unique_pins_and_archive_layout(self):
        pins = set()
        for line in (SCRIPTS / "node-runtime.tsv").read_text().splitlines():
            version, platform, arch, file, digest, root, executable, npm = line.split("\t")
            self.assertEqual(root, f"node-v{version}-{('win' if platform == 'win32' else platform)}-{arch}")
            self.assertEqual(file, root + (".zip" if platform == "win32" else ".tar.gz"))
            for value in (digest, executable, npm):
                self.assertRegex(value, "^[0-9a-f]{64}$")
            self.assertNotIn((version, platform, arch), pins)
            pins.add((version, platform, arch))
        self.assertEqual(pins, {("26.15.0", system, arch) for system in ("darwin", "linux", "win32")
                                for arch in ("arm64", "x64")})

    @unittest.skipUnless(shutil.which("pwsh") or shutil.which("powershell.exe"), "No PowerShell")
    def test_windows_bootstrap_parses(self):
        subprocess.run([shutil.which("pwsh") or "powershell.exe", "-NoProfile", "-Command",
                        "$errors = $null; [void][Management.Automation.Language.Parser]::ParseFile("
                        "(Resolve-Path bootstrap.ps1), [ref]$null, [ref]$errors); if ($errors) { throw $errors }"],
                       cwd=SCRIPTS, check=True)


@unittest.skipUnless(sys.platform in ("linux", "darwin"), "POSIX bootstrap")
class BootstrapTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="企业智脑 setup ")
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name).resolve()
        self.env = dict(HOME=str(self.home), XDG_DATA_HOME=str(self.home), NODE_PATH="bad",
                        NODE_OPTIONS="bad", PATH=str(self.home))
        self.script = self.home / "bootstrap.sh"
        # Override system utilities in a private copy only. Production ignores PATH.
        self.script.write_text((SCRIPTS / "bootstrap.sh").read_text().replace(
            "PATH=/usr/bin:", 'PATH="$HOME":/usr/bin:'))
        self.write_exe("uname", 'if [ "$1" = -m ]; then echo x86_64; else /usr/bin/uname -s; fi')
        self.write_exe("sysctl", 'echo 0')
        self.write_exe("codesign", 'test ! -f "$HOME/reject"')
        self.write_exe("curl", """
            echo download >> "$HOME/log"
            while [ "$1" != -o ]; do shift; done
            cp "$HOME/bundle" "$2"
            printf '%s' "${STATUS:-200}"
        """)
        self.name = f"node-v26.15.0-{sys.platform}-x64"
        data = self.home / "Library/Application Support" if sys.platform == "darwin" else self.home
        self.root = data / "SMEDC"
        self.target = self.root / "runtime/versions/26.15.0" / f"{sys.platform}-x64"
        self.node = self.write_exe("payload/bin/node", f"""
            if [ "$1" = -p ]; then echo "26.15.0-{sys.platform}-${{ARCH:-x64}}"; exit; fi
            test -z "$NODE_PATH$NODE_OPTIONS" || exit 55
            printf '%s\\n' "$@"
            exit 17
        """)
        self.archive = self.home / "bundle"
        self.manifest = self.home / "node-runtime.tsv"
        self.pack()

    def write_exe(self, name, body):
        file = self.home / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("#!/bin/sh\n" + body + "\n")
        file.chmod(0o700)
        return file

    def pack(self):
        with tarfile.open(self.archive, "w:gz") as package:
            package.add(self.home / "payload", arcname=self.name)
        self.manifest.write_text("\t".join(["26.15.0", sys.platform, "x64", self.name + ".tar.gz",
                                            sha(self.archive), self.name, sha(self.node), "0" * 64]) + "\n")

    def invoke(self, *args, **overrides):
        return subprocess.run(["/bin/sh", str(self.script), *args], env={**self.env, **overrides},
                              text=True, capture_output=True, timeout=15)

    def test_install_and_offline_reuse(self):
        self.assertNotEqual(self.invoke("config").returncode, 0)
        self.assertFalse(self.root.exists())
        for operation in ("install", "install", "config"):
            result = self.invoke(operation, "a b", "$HOME")
            self.assertEqual(result.returncode, 17, result.stderr)
            self.assertEqual(result.stdout.splitlines(),
                             [str(self.home / "launcher-config.mjs"), operation, "a b", "$HOME"])
        exe = self.target / "bin/node"
        exe.write_text("damaged")
        self.assertIn("SHA-256", self.invoke("install").stderr)
        self.assertEqual(exe.read_text(), "damaged")
        self.assertEqual((self.home / "log").read_text(), "download\n")

    def test_failed_download_or_validation_never_promotes(self):
        for env, error in ((dict(STATUS="302"), "response"), (dict(ARCH="arm64"), "architecture")):
            self.assertIn(error, self.invoke("install", **env).stderr)
            self.assertFalse(self.target.exists())
        self.archive.write_bytes(b"corrupt")
        self.assertIn("SHA-256", self.invoke("install").stderr)
        (self.node.parent / "alias").symlink_to("/tmp")
        self.pack()
        self.assertIn("Unsafe", self.invoke("install").stderr)
        self.assertEqual(list(self.target.parent.iterdir()), [])

    def test_ambiguous_manifest_links_and_concurrent_installs(self):
        self.manifest.write_text(self.manifest.read_text() * 2)
        self.assertIn("ambiguous", self.invoke("install").stderr)
        self.pack()
        self.root.parent.mkdir(parents=True, exist_ok=True)
        self.root.symlink_to(self.home)
        self.assertIn("Linked", self.invoke("install").stderr)
        self.root.unlink()
        self.target.parent.mkdir(parents=True)
        lock = self.target.parent / (".bootstrap-" + self.target.name)
        lock.mkdir()
        self.assertIn("locked", self.invoke("install").stderr)
        self.assertTrue(lock.is_dir())
        self.assertFalse((self.home / "log").exists())

    @unittest.skipUnless(sys.platform == "darwin", "macOS code signing")
    def test_invalid_signature(self):
        (self.home / "reject").touch()
        self.assertIn("signed", self.invoke("install").stderr)
        self.assertFalse(self.target.exists())
