// The bootstrap selects Node before this program starts. Never resolve node/npm via PATH.
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import {
  copyFileSync,
  existsSync,
  lstatSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  readdirSync,
  realpathSync,
  renameSync,
  rmSync,
  writeFileSync
} from "node:fs";
import { createRequire } from "node:module";
import { homedir } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const base = fileURLToPath(new URL(".", import.meta.url));
const origin = "https://api.smedatacenter.xyz";
const name = "smedc-mcp-launcher";
const entry = "dist/index.js";
const readJSON = (file) => JSON.parse(readFileSync(file, "utf8"));
const digest = (file) => createHash("sha256").update(readFileSync(file)).digest("hex");
function check(ok, message) {
  if (!ok) throw new Error(message);
}

export function launcherConfig(
  platform,
  home,
  env,
  version,
  arch = process.arch,
  generation = version
) {
  const win = platform === "win32";
  const paths = win ? path.win32 : path.posix;
  let data;
  switch (platform) {
    case "win32":
      data = env.LOCALAPPDATA;
      break;
    case "darwin":
      data = paths.join(home, "Library", "Application Support");
      break;
    case "linux":
      data = paths.isAbsolute(env.XDG_DATA_HOME || "")
        ? env.XDG_DATA_HOME
        : paths.join(home, ".local", "share");
      break;
    default:
      throw new Error("Unsupported launcher platform");
  }
  check(data && paths.isAbsolute(data), "Missing absolute user data directory");
  check(
    /^\d+\.\d+\.\d+$/.test(version) &&
      (generation === version ||
        (generation.startsWith(version + "-") &&
          /^[a-zA-Z0-9]{6}$/.test(generation.slice(version.length + 1)))),
    "Invalid installation generation"
  );
  const rows = readFileSync(path.join(base, "node-runtime.tsv"), "utf8")
    .trim()
    .split(/\r?\n/)
    .map((line) => line.split("\t"))
    .filter((row) => row[1] === platform && row[2] === arch);
  check(
    rows.length === 1 &&
      /^[a-f0-9]{64}$/.test(rows[0][7]) &&
      /^\d+\.\d+\.\d+$/.test(rows[0][0]) &&
      /^[a-f0-9]{64}$/.test(rows[0][6]),
    "Unsupported runtime or invalid manifest"
  );
  const [nodeVersion, , , , , , nodeHash, npmHash] = rows[0];
  const root = paths.join(data, "SMEDC");
  const runtime = paths.join(root, "runtime", "versions", nodeVersion, platform + "-" + arch);
  const command = paths.join(runtime, win ? "node.exe" : "bin/node");
  const npm = paths.join(runtime, win ? "" : "lib", "node_modules/npm/bin/npm-cli.js");
  const prefix = paths.join(root, "launcher", "versions", generation);
  const js = paths.join(prefix, "node_modules", name, entry);
  const config = { command, args: [js, "serve"], env: { SMEDC_BASE_URL: origin } };
  return {
    root,
    runtime,
    nodeVersion,
    nodeHash,
    npmHash,
    npm,
    prefix,
    js,
    config,
    package: name + "@" + version,
    version
  };
}

function requirePlain(root, target) {
  const rel = path.relative(root, target);
  check(
    !path.isAbsolute(rel) && rel.split(path.sep)[0] !== "..",
    "Installation path escaped SMEDC"
  );
  let dir = root;
  for (const part of ["", ...rel.split(path.sep)]) {
    dir = path.join(dir, part);
    const stat = lstatSync(dir, { throwIfNoEntry: false });
    if (!stat) break;
    check(!stat.isSymbolicLink(), "Refusing a linked SMEDC installation path");
  }
}

function checkedLayout(version, generation) {
  const layout = launcherConfig(
    process.platform,
    homedir(),
    process.env,
    version,
    process.arch,
    generation
  );
  requirePlain(layout.root, layout.config.command);
  requirePlain(layout.root, layout.npm);
  requirePlain(layout.root, layout.js);
  check(
    process.versions.node === layout.nodeVersion &&
      realpathSync(process.execPath) === realpathSync(layout.config.command) &&
      digest(layout.config.command) === layout.nodeHash,
    "Use the approved SMEDC bootstrap and dedicated Node"
  );
  // Node evaluates import.meta.url after resolving directory aliases such as /tmp on macOS.
  if (existsSync(layout.js)) {
    layout.js = realpathSync(layout.js);
    layout.config.args[0] = layout.js;
  }
  return layout;
}

// Hash all installed files, including the native keyring, before reusing a managed copy.
function treeHash(dir) {
  const h = createHash("sha256");
  for (const e of readdirSync(dir, { withFileTypes: true }).sort((a, b) =>
    a.name < b.name ? -1 : a.name > b.name ? 1 : 0
  )) {
    check(e.isDirectory() || e.isFile(), "Unexpected link or special file in the launcher");
    const file = path.join(dir, e.name);
    h.update(
      JSON.stringify([e.name, e.isDirectory(), e.isDirectory() ? treeHash(file) : digest(file)])
    );
  }
  return h.digest("hex");
}
function validatePackage(layout, lockHash) {
  const { prefix, js, version, root } = layout;
  requirePlain(root, path.join(prefix, ".smedc-install.json"));
  const receipt = readJSON(path.join(prefix, ".smedc-install.json"));
  check(
    receipt.lock === lockHash && receipt.tree === treeHash(path.join(prefix, "node_modules")),
    "Launcher integrity check failed"
  );
  const pkg = readJSON(path.join(prefix, "node_modules", name, "package.json"));
  check(
    pkg.name === name &&
      pkg.version === version &&
      pkg.bin?.[name] === entry &&
      lstatSync(js).isFile(),
    "Launcher package or entry does not match the approved release"
  );
}

function childEnv(layout) {
  const env = { ...process.env, ...layout.config.env };
  for (const key of Object.keys(env)) {
    if (
      /^(NODE_OPTIONS|NODE_PATH|NODE_V8_COVERAGE|NODE_COMPILE_CACHE|NAPI_RS_NATIVE_LIBRARY_PATH|npm_config_.*)$/i.test(
        key
      )
    )
      delete env[key];
  }
  env.NODE_TLS_REJECT_UNAUTHORIZED = "1";
  return env;
}

function run(layout, args, options = {}) {
  const result = spawnSync(layout.config.command, args, {
    encoding: "utf8",
    env: childEnv(layout),
    timeout: 120000,
    windowsHide: true,
    ...options
  });
  if (result.status !== 0) {
    process.exitCode = result.status || 1;
    const reason = result.stderr?.match(
      /\b(?:EAI_AGAIN|EACCES|ENOSPC|ETIMEDOUT|ENOTFOUND|EINTEGRITY|ECONNRESET|ECONNREFUSED|CERT_HAS_EXPIRED|UNABLE_TO_VERIFY_LEAF_SIGNATURE)\b/
    )?.[0];
    throw new Error(
      "Dedicated Node command failed (" + (reason ?? result.status ?? "not completed") + ")"
    );
  }
  return result.stdout.trim();
}

// Use the installed SDK to negotiate a local connection. No login, tool call or token refresh.
async function preflight(layout, lockHash) {
  validatePackage(layout, lockHash);
  check(run(layout, [layout.js, "--version"]) === layout.version, "Unexpected launcher version");
  const local = createRequire(layout.js);
  for (const dep of [
    "@napi-rs/keyring",
    "@modelcontextprotocol/sdk/client/index.js",
    "@modelcontextprotocol/sdk/client/stdio.js"
  ]) {
    const file = local.resolve(dep);
    check(
      file.startsWith(realpathSync(path.join(layout.prefix, "node_modules")) + path.sep),
      "Missing local dependency"
    );
  }
  check(typeof local("@napi-rs/keyring").AsyncEntry === "function", "Missing native keyring");
  const { Client } = local("@modelcontextprotocol/sdk/client/index.js");
  const { StdioClientTransport } = local("@modelcontextprotocol/sdk/client/stdio.js");
  const client = new Client({ name: "smedc-install-check", version: "1.0.0" });
  const transport = new StdioClientTransport({
    ...layout.config,
    env: childEnv(layout),
    cwd: layout.prefix,
    stderr: "ignore"
  });
  try {
    await client.connect(transport, { timeout: 15000 });
    const server = client.getServerVersion();
    check(
      server?.name === name && server.version === layout.version,
      "Launcher handshake mismatch"
    );
    const { tools } = await client.listTools(undefined, { timeout: 15000 });
    check(
      ["smedc_auth_status", "smedc_login", "smedc_logout"].every((k) =>
        tools.some((t) => t.name === k)
      ),
      "Incomplete MCP tools"
    );
    return {
      ok: true,
      generation: path.basename(layout.prefix),
      activationRecorded: readSlot(layout, "active.json", lockHash)?.prefix === layout.prefix,
      nodeVersion: layout.nodeVersion,
      launcherVersion: layout.version,
      serviceOrigin: origin,
      tools: tools.length
    };
  } finally {
    await client.close();
  }
}

function record(layout, lockHash) {
  return {
    schema: 1,
    nodeVersion: layout.nodeVersion,
    nodeHash: layout.nodeHash,
    launcherVersion: layout.version,
    generation: path.basename(layout.prefix),
    lock: lockHash
  };
}

function save(layout, filename, lockHash) {
  const target = path.join(layout.root, "runtime", filename);
  requirePlain(layout.root, target);
  const data = JSON.stringify(record(layout, lockHash)) + "\n";
  if (existsSync(target) && readFileSync(target, "utf8") === data) return;
  const tmp = target + "." + process.pid + ".tmp";
  writeFileSync(tmp, data, { flag: "wx", mode: 0o600 });
  renameSync(tmp, target);
}

function newer(version, pinned) {
  check(
    typeof version === "string" && /^\d+\.\d+\.\d+$/.test(version),
    "Invalid installation version"
  );
  const expected = pinned.split(".").map(Number);
  const first = version
    .split(".")
    .map((x, i) => Number(x) - expected[i])
    .find((delta) => delta !== 0);
  return first > 0;
}

// Only compare the three redacted fields read back through the owning host.
export function matchesEntry(actual, expected) {
  return (
    actual?.command === expected.command &&
    Array.isArray(actual.args) &&
    actual.args.length === 2 &&
    actual.args.every((arg, i) => arg === expected.args[i]) &&
    actual.env?.SMEDC_BASE_URL === origin &&
    Object.keys(actual.env).length === 1
  );
}

function readSlot(layout, filename, lockHash) {
  const file = path.join(layout.root, "runtime", filename);
  requirePlain(layout.root, file);
  if (!existsSync(file)) return null;
  const slot = readJSON(file);
  check(
    !newer(slot.launcherVersion, layout.version) && !newer(slot.nodeVersion, layout.nodeVersion),
    "A newer installation exists. Refresh the official Skill before changing hosts."
  );
  if (
    slot.launcherVersion !== layout.version ||
    slot.nodeHash !== layout.nodeHash ||
    slot.lock !== lockHash
  )
    return null;
  check(slot.schema === 1 && typeof slot.generation === "string", "Invalid SMEDC runtime record");
  return checkedLayout(layout.version, slot.generation);
}

async function install(layout, lockHash) {
  // A fresh sibling avoids modifying any legacy, damaged or still-running installation.
  const parent = path.dirname(layout.prefix);
  mkdirSync(parent, { recursive: true, mode: 0o700 });
  const prefix = mkdtempSync(path.join(parent, layout.version + "-"));
  try {
    check(
      treeHash(path.resolve(path.dirname(layout.npm), "..")) === layout.npmHash,
      "Bundled npm integrity check failed"
    );
    for (const file of ["package.json", "package-lock.json"])
      copyFileSync(path.join(base, "launcher-install", file), path.join(prefix, file));
    run(
      layout,
      [
        layout.npm,
        "ci",
        "--ignore-scripts",
        "--include=optional",
        "--no-bin-links",
        "--no-audit",
        "--no-fund",
        "--strict-ssl=true",
        "--fetch-retries=1",
        "--fetch-timeout=30000",
        "--loglevel=error"
      ],
      { cwd: prefix, timeout: 300000 }
    );
    writeFileSync(
      path.join(prefix, ".smedc-install.json"),
      JSON.stringify({ lock: lockHash, tree: treeHash(path.join(prefix, "node_modules")) }),
      { flag: "wx", mode: 0o600 }
    );
    const next = checkedLayout(layout.version, path.basename(prefix));
    const result = await preflight(next, lockHash);
    save(next, "prepared.json", lockHash);
    return result;
  } catch (error) {
    rmSync(prefix, { recursive: true, force: true });
    throw error;
  }
}

// A directory listing alone cannot establish zero references in other hosts.
// The agent must reconcile this read-only inventory with live processes and task definitions.
function inventory(layout) {
  const { root } = layout;
  function children(dir) {
    requirePlain(root, dir);
    if (!existsSync(dir)) return [];
    return readdirSync(dir, { withFileTypes: true }).map((e) => ({
      path: path.join(dir, e.name),
      directory: e.isDirectory()
    }));
  }
  const launchers = children(path.dirname(layout.prefix)).map((item) => {
    if (!item.directory) return { ...item, managed: false };
    try {
      const receipt = path.join(item.path, ".smedc-install.json");
      const manifest = path.join(item.path, "node_modules", name, "package.json");
      requirePlain(root, receipt);
      requirePlain(root, manifest);
      const pkg = readJSON(manifest);
      const managed =
        pkg.name === name &&
        readJSON(receipt).tree === treeHash(path.join(item.path, "node_modules"));
      return { ...item, managed, version: pkg.name === name ? pkg.version : null };
    } catch {
      return { ...item, managed: false };
    }
  });
  const runtimes = children(path.join(root, "runtime", "versions")).flatMap((item) =>
    item.directory ? children(item.path) : [item]
  );
  const slots = {};
  for (const key of ["active", "prepared"]) {
    const file = path.join(root, "runtime", key + ".json");
    requirePlain(root, file);
    if (existsSync(file)) {
      const { nodeVersion, launcherVersion, generation } = readJSON(file);
      slots[key] = { nodeVersion, launcherVersion, generation };
    }
  }
  return { slots, launchers, runtimes };
}

async function main(op) {
  const pins = [
    ...readFileSync(path.join(base, "../SKILL.md"), "utf8")
      .split(/^---\s*$/m)[1]
      .matchAll(/^ {2}launcher-package: smedc-mcp-launcher@(\d+\.\d+\.\d+)\s*$/gm)
  ];
  check(pins.length === 1, "Expected one exact Launcher pin");
  const version = pins[0][1];
  const lock = path.join(base, "launcher-install/package-lock.json");
  const lockHash = digest(lock);
  const packages = readJSON(lock).packages;
  check(
    packages[""].dependencies[name] === version &&
      packages["node_modules/" + name].version === version &&
      Object.entries(packages).every(
        ([key, pkg]) =>
          !key ||
          (pkg.resolved?.startsWith("https://registry.npmjs.org/") &&
            pkg.integrity?.startsWith("sha512-"))
      ),
    "Approved launcher and installation lock mismatch"
  );
  const target = checkedLayout(version);
  const resolve = () => {
    const active = readSlot(target, "active.json", lockHash);
    return readSlot(target, "prepared.json", lockHash) ?? active;
  };
  if (op === "package") return target.package;
  if (op === "inventory") return inventory(target);
  if (op === "install" || op === "activate") {
    const mutex = path.join(target.root, "runtime", "install.lock");
    try {
      mkdirSync(mutex, { mode: 0o700 });
    } catch (error) {
      if (error.code !== "EEXIST") throw error;
      throw new Error("Launcher installation locked. Check the existing upgrade before resuming.");
    }
    try {
      const current = resolve();
      if (current) {
        let healthy = true;
        try {
          validatePackage(current, lockHash);
        } catch {
          healthy = false;
        }
        if (healthy) {
          const result = await preflight(current, lockHash);
          if (op === "activate") {
            check(
              process.argv[3] === result.generation,
              "Recheck the exact generation before activating"
            );
            save(current, "active.json", lockHash);
            result.activationRecorded = true;
            rmSync(path.join(current.root, "runtime", "prepared.json"), { force: true });
          }
          return result;
        }
      }
      check(op === "install", "No healthy installation to activate");
      return await install(target, lockHash);
    } finally {
      rmSync(mutex, { recursive: true, force: true });
    }
  }
  const layout = ["active-config", "logout", "self-check"].includes(op)
    ? readSlot(target, "active.json", lockHash)
    : resolve();
  check(layout, "Run the official install first");
  if (op === "preflight") return preflight(layout, lockHash);
  validatePackage(layout, lockHash);
  if (op === "config" || op === "active-config") return layout.config;
  if (op === "verify-entry") {
    let actual;
    try {
      actual = JSON.parse(readFileSync(0, "utf8").replace(/^\uFEFF/, ""));
    } catch {
      throw new Error("Expected a single stdio configuration on stdin");
    }
    check(
      matchesEntry(actual, layout.config),
      "Host configuration differs from the prepared entry"
    );
    return { ok: true, generation: path.basename(layout.prefix) };
  }
  if (op === "prefix") return layout.prefix;
  if (op === "--version") return run(layout, [layout.js, op]);
  if (op === "self-check" || op === "logout") {
    const result = JSON.parse(run(layout, [layout.js, op]));
    if (op === "logout")
      check(result.localCredentialRemoved === true, "Local credential removal was not confirmed");
    else {
      check(
        result.ok === true && result.launcherVersion === version && result.serviceOrigin === origin,
        "Launcher self-check failed"
      );
      if (result.server?.recommendedUpdateAvailable)
        console.error("Launcher upgrade recommended. Update only when authorized.");
    }
    return result;
  }
  throw new Error(
    "Use install, preflight, config, verify-entry, active-config, activate GENERATION, inventory, prefix, package, --version, self-check or logout"
  );
}

if (
  process.argv[1] &&
  existsSync(process.argv[1]) &&
  realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)
) {
  try {
    check(
      process.argv[2] === "activate" ? process.argv.length === 4 : process.argv.length <= 3,
      "Unexpected arguments"
    );
    const output = await main(process.argv[2] ?? "config");
    console.log(typeof output === "string" ? output : JSON.stringify(output));
  } catch (error) {
    console.error(error.code ? "SMEDC setup failed: " + error.code : error.message);
    process.exitCode ||= 1;
  }
}
