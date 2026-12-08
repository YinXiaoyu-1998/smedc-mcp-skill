// Shared by current-user installation, self-check and host configuration.
import { spawnSync } from "node:child_process";
import { existsSync, readFileSync, realpathSync } from "node:fs";
import { homedir } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

export function launcherConfig(platform, home, env, version) {
  const paths = platform === "win32" ? path.win32 : path.posix;
  let data;
  switch (platform) {
    case "win32":
      data = env.LOCALAPPDATA;
      break;
    case "darwin":
      data = paths.join(home, "Library", "Application Support");
      break;
    case "linux":
      data = path.posix.isAbsolute(env.XDG_DATA_HOME || "")
        ? env.XDG_DATA_HOME
        : paths.join(home, ".local", "share");
      break;
    default:
      throw new Error("Unsupported launcher platform: " + platform);
  }
  if (!data || !paths.isAbsolute(data)) throw new Error("Missing absolute user data directory");
  const prefix = paths.join(data, "SMEDC", "launcher", "versions", version);
  const executable = platform === "win32" ? "smedc-mcp-launcher.cmd" : "smedc-mcp-launcher";
  const command = paths.join(prefix, "node_modules", ".bin", executable);
  const config = {
    command,
    args: ["serve"],
    env: { SMEDC_BASE_URL: "https://api.smedatacenter.xyz" }
  };
  return { prefix, command, config, package: "smedc-mcp-launcher@" + version };
}

if (
  process.argv[1] &&
  existsSync(process.argv[1]) &&
  realpathSync(process.argv[1]) === realpathSync(fileURLToPath(import.meta.url))
) {
  const frontmatter = readFileSync(new URL("../SKILL.md", import.meta.url), "utf8").split(
    /^---\s*$/m
  )[1];
  const pins = [
    ...(frontmatter || "").matchAll(
      /^ {2}launcher-package: smedc-mcp-launcher@(\d+\.\d+\.\d+)\s*$/gm
    )
  ];
  if (pins.length !== 1) throw new Error("Expected one exact launcher-package in skill metadata");
  const operation = process.argv[2] ?? "config";
  const layout = launcherConfig(process.platform, homedir(), process.env, pins[0][1]);
  if (
    process.argv.length > 3 ||
    !["config", "prefix", "package", "command", "install", "self-check"].includes(operation)
  ) {
    throw new Error(
      "Usage: node launcher-config.mjs [config|prefix|package|command|install|self-check]"
    );
  }
  if (operation === "install" || operation === "self-check") {
    if (Number(process.versions.node.split(".")[0]) < 22) throw new Error("Node 22+ is required");
    const install = operation === "install";
    const env = { ...process.env, ...layout.config.env };
    let executable = layout.command;
    let args = ["self-check"];
    if (install) {
      executable = "npm";
      args = ["install", "--prefix", layout.prefix, "--save-exact", layout.package];
    }
    // Both Windows executables are .cmd shims. Supply paths as data, never as shell source.
    if (process.platform === "win32") {
      executable = "powershell.exe";
      Object.assign(env, {
        SMEDC_SETUP_PREFIX: layout.prefix,
        SMEDC_SETUP_PACKAGE: layout.package,
        SMEDC_SETUP_BIN: layout.command
      });
      const invoke = install
        ? "& npm.cmd install --prefix $env:SMEDC_SETUP_PREFIX --save-exact $env:SMEDC_SETUP_PACKAGE"
        : "& $env:SMEDC_SETUP_BIN self-check";
      args = [
        "-NoProfile",
        "-NonInteractive",
        "-Command",
        "$ErrorActionPreference='Stop'; " + invoke + "; exit $LASTEXITCODE"
      ];
    }
    const result = spawnSync(executable, args, {
      env,
      encoding: "utf8",
      stdio: ["inherit", install ? "inherit" : "pipe", "inherit"]
    });
    if (result.error) throw result.error;
    process.exitCode = result.status ?? 1;
    if (!install && result.stdout) process.stdout.write(result.stdout);
    if (!install && result.status === 0) {
      const check = JSON.parse(result.stdout);
      if (
        check.ok !== true ||
        check.launcherVersion !== pins[0][1] ||
        check.serviceOrigin !== layout.config.env.SMEDC_BASE_URL
      ) {
        throw new Error("Self-check did not confirm the approved launcher and service origin");
      }
      if (check.server?.recommendedUpdateAvailable === true) {
        console.error(
          "Launcher upgrade recommended. Tell the employee; update only when authorized."
        );
      }
    }
  } else {
    console.log(operation === "config" ? JSON.stringify(layout.config) : layout[operation]);
  }
}
