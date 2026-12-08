# Configure the invoking host

Always inspect the existing configuration first, create a timestamped backup before modifying it,
then retain one effective `smedc` stdio MCP entry per in-scope host. Remove verified legacy
SMEDC aliases and shadowing overrides under the upgrade and cleanup procedure. Preserve every
unrelated server and setting. Do not configure a direct HTTP/OAuth SMEDC server because
the local launcher owns browser login and credential storage.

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
entry already matches the exact command, `serve` argument, and sole BASE_URL environment value, do
not rewrite that entry; still complete reconnection and cleanup when updating.

Set `CODEX_BIN` to the verified Codex CLI path. Use the absolute command returned by
`node scripts/launcher-config.mjs command` from the installed Skill directory.
For a missing entry, run the CLI with the following arguments. For a mismatched entry,
back up first and remove only the verified SMEDC entry before adding it.

```sh
"$CODEX_BIN" mcp add --env SMEDC_BASE_URL=https://api.smedatacenter.xyz smedc -- "$(node scripts/launcher-config.mjs command)" serve
```

In PowerShell, use the same arguments with the call operator and an absolute CLI path.
Protect the backup with current-user permissions. Inspect configuration locally.

After add/repair, run the self-check in the [installation instructions](../SKILL.md#official-install-or-update), restart/reload Codex, run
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
3. For a missing entry use `openclaw mcp add smedc --command <command> --arg serve --env SMEDC_BASE_URL=https://api.smedatacenter.xyz`,
   with the resolved command from the helper. For an existing mismatched entry use
   `openclaw mcp set smedc` with the JSON object from `node scripts/launcher-config.mjs config`.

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
pointing `command` at the absolute launcher path returned by the helper, with
`args: ["serve"]` and the sole `SMEDC_BASE_URL` value. dsh exposes the tools as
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
