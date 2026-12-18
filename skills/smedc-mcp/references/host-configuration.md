# Configure the invoking host

Always inspect the existing configuration first, create a timestamped backup before modifying it,
then retain one effective `smedc` stdio MCP entry per in-scope host. Remove verified legacy
SMEDC aliases and shadowing overrides under the upgrade and cleanup procedure. Preserve every
unrelated server and setting. Do not configure a direct HTTP/OAuth SMEDC server because
the local launcher owns browser login and credential storage.

Use the [platform bootstrap](../SKILL.md#official-install-or-update) with `config`.
Take `command`, the two `args` (absolute JS entry, then `serve`) and the sole
`SMEDC_BASE_URL` value as separate data. No shell interpolation, quoted compound command,
`.bin` or `.cmd` shim. Preserve spaces and Unicode. Never add Node flags, preloads, or
credentials. If a host injects a different executable, conflicting HOME/data root, or
untrusted loader options, stop and report the conflict. Do not change global settings.

After reload, compare the effective entry, the actual Node and JS paths, and the live
tools. For a deterministic check, pipe only the read-back `command`, `args` and `env`
object as UTF-8 JSON to the bootstrap's `verify-entry` operation. Never pass a complete
configuration or secrets. Treat unexpected env keys as a mismatch before piping. Check
the returned generation against install. This does not verify the running process. Follow [native verification](upgrade-cleanup.md#4-prove-the-host-uses-the-new-version)
before recording activation. An install-only request can finish signed out.

### WorkBuddy

Inspect the custom MCP manager and both user and project scopes using the
[WorkBuddy guide](https://www.codebuddy.ai/docs/zh/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/MCP-Guide).
Some modes ignore project entries. Back up the existing effective scope before changing it.
Use the supported MCP editor or the documented `mcpServers.smedc` entry in
`~/.workbuddy/mcp.json` or the project's `.workbuddy/mcp.json`. Do not silently widen a
project installation to user scope. Remove only confirmed obsolete SMEDC overrides.
Confirm the connection is enabled with tools loaded. Let the employee confirm first-time
trust in WorkBuddy if required. Never edit approval files. Wait for discovery before
starting a new conversation and verify an actual native tool result. If the host keeps
a stale connection, use supported reconnect or fully quit and reopen it after transfers
finish. Do not run terminal self-check to compensate for an undiscovered tool.

### Codex

Use a Codex CLI that can read the invoking host's current configuration. Check its version and
`mcp list --json` before mutation. A `codex` found in `PATH` can be older than the desktop app
and reject newer configuration fields; do not delete those fields or downgrade the app to make
it work. For macOS desktop, inspect the owning app's bundled CLI when the PATH CLI is absent or
incompatible. Known layouts include
`/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex`
and the older `/Applications/ChatGPT.app/Contents/Resources/codex`; verify the actual executable,
not just its expected path. On Windows/Linux, use the installed host's compatible supported CLI.
If no compatible CLI is available, report that focused blocker without changing working settings.

Before the first mutation, inspect with `codex mcp list --json` and
`codex mcp get smedc --json`. Back up `~/.codex/config.toml` (Windows:
`%USERPROFILE%\.codex\config.toml`) to a restricted recovery file outside skill discovery roots.
Inspect configuration locally; expose only non-secret SMEDC facts. If the existing
entry already matches the exact command, both arguments and sole BASE_URL environment value, do
not rewrite that entry; still complete reconnection and cleanup when updating.

Set `CODEX_BIN` to the verified Codex CLI path. For a missing entry, assign
`SMEDC_NODE` and `SMEDC_JS` from the verified configuration’s `command` and `args[0]`.
For a mismatched entry, back up first and remove only the verified SMEDC entry before adding it.

```sh
"$CODEX_BIN" mcp add --env SMEDC_BASE_URL=https://api.smedatacenter.xyz smedc -- "$SMEDC_NODE" "$SMEDC_JS" serve
```

In PowerShell, use the same arguments with the call operator and an absolute CLI path.
Protect the backup with current-user permissions. Inspect configuration locally.

After add/repair, run the local preflight in the [installation instructions](../SKILL.md#official-install-or-update), restart/reload Codex, run
`codex mcp list --json` and `codex mcp get smedc --json`, and confirm the discovered tools.
Compare unrelated settings against the backup even after a successful CLI write. Follow
[host reload and resumption](upgrade-cleanup.md#host-reload-and-resumption) if
reconnection needs employee action. For updates, also prove the connected launcher version and
complete old-process/file cleanup; `list`/`get`, a new chat and self-check alone are insufficient.
If add fails after removal, recover the affected SMEDC settings from the backup without
overwriting concurrent unrelated edits, and report the focused failure. For
per-agent removal, back up first, run `codex mcp remove smedc`, then verify
`codex mcp list --json` no longer contains it and `codex mcp get smedc --json` reports it
absent.

### OpenClaw

Use OpenClaw's MCP CLI registry for a **stdio** launcher; do not use OpenClaw's direct remote
OAuth store, `openclaw mcp login`, or `openclaw mcp logout` for SMEDC.

1. Inspect first: `openclaw mcp status --verbose` and, when present,
   `openclaw mcp show smedc --json`.
2. Back up the OpenClaw configuration using its supported current-user mechanism.
3. For a missing entry use `openclaw mcp add smedc --command <node-path> --arg <js-path> --arg serve --env SMEDC_BASE_URL=https://api.smedatacenter.xyz`,
   with the resolved command from the helper. For an existing mismatched entry use
   `openclaw mcp set smedc` with the JSON object from the bootstrap’s `config` operation.

4. Verify with `openclaw mcp doctor smedc --probe`. Reload or restart the owning
   OpenClaw runtime when required by its current setup. For updates, verify the connected version
   and complete the shared upgrade and cleanup procedure.

`openclaw mcp add/set/doctor --probe` are the supported configuration/proof path. The launcher,
not OpenClaw's OAuth store, opens the browser when one is available or returns the verification
link for a headless agent to surface. On Linux without a usable secure store, the session is
memory-only and a launcher or host restart requires a fresh `smedc_login` link.

If a phone-controlled product is only OpenClaw-like and does not expose these exact MCP CLI
commands, treat it as Other Agents below: inspect its supported local stdio mechanism and report a
host-integration blocker only if that mechanism is absent or unclear. Do not report Linux or the
SMEDC launcher itself as unsupported merely because that product's configuration interface differs.

### DeepSeek Harness (dsh)

dsh composes plugins from a cordis profile instead of a client JSON file. Add one
`@deepseek-ai/dsh-mcp-client` insert entry to `~/.dsh/profiles/<profile>/cordis.patch.yml`,
pointing `command` at the absolute dedicated Node path, with
`args: ["<absolute JS entry>", "serve"]` and the sole `SMEDC_BASE_URL` value. dsh exposes the tools as
`mcp__smedc__<tool>`; the launcher still receives the bare name.

See [dsh-compat.md](dsh-compat.md) for the copy-paste entry, name mapping and process
hygiene. During an upgrade, migrate dsh and other discovered current-user SMEDC integrations
together; another host using an obsolete launcher is a migration target, not a reason to retain it.
Verify each SMEDC process and entry before changing it. This subsection covers the current dsh
release only; other hosts do not need that file.

### Other Agents

Use guarded adaptive discovery. Inspect the installed client's help, current configuration, and
MCP capabilities to confirm that it can start a local stdio server. Back up its configuration,
add only the pinned SMEDC launcher entry, validate its handshake, and preserve every
unrelated server. If its supported configuration mechanism is not clear, report the narrow blocker
instead of editing guessed files or configuring direct remote OAuth.
