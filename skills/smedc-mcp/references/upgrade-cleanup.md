# Upgrade, Restart, And Remove Superseded Clients

Read this procedure before any launcher update or old-version cleanup. An upgrade is complete
only when the approved version is running through the host's native MCP connection and the
superseded installations, processes, and entries in scope are gone. Installing a package or
passing a standalone self-check is not completion.

## Scope And Target

- A request to upgrade SMEDC or its launcher includes refreshing this skill, migrating all safely
  discoverable current-user SMEDC integrations to the approved pin, reconnecting their hosts and
  removing superseded SMEDC processes, installations and entries. A skill-only request follows
  [update-skill.md](update-skill.md) and does not change launcher installations or MCP sessions.
- A general SMEDC upgrade covers all official companion skills already installed on this computer.
  Discover these from the actual host skill roots and verify them against the official companion
  repository.
- The same request covers existing official scheduled workflows, including paused tasks.
  Coordinate changes to shared skill paths with those tasks before replacing the files. Use the [companion workflow upgrade procedure](https://github.com/YinXiaoyu-1998/smedc-companion-skills/blob/main/skills/smedc-workflows/references/installation.md#升级本机定时任务).
  Before switching the launcher, inventory the actual tasks and pause future triggers for
  affected enabled tasks while in-flight work is reconciled. After native MCP reconnection,
  update the installed workflow packages, dependencies and existing task IDs, then verify
  scheduler readback and central installation records. Honor explicit scope limits, such as
  a launcher-only or skill-only request.
- Another host using an old version is part of the upgrade, regardless of which host or earlier
  agent created its process or configuration. Naming Codex or dsh does not by itself exclude the
  other discovered integrations; honor an explicit user exclusion. Migrate existing entries,
  remove duplicates and update or disable verified obsolete SMEDC-only autostarts. Leave new
  host installations and new workflow selections to explicit installation requests.
  Preserve other OS users' processes.
- First fetch and verify the official default-branch skill revision. Its exact launcher pin is
  the target. “Latest” never means npm `latest` or a version inferred from server metadata. If
  the official source is unavailable, or its pin conflicts with a known newer official install
  or server requirement, report the mismatch and do not downgrade or delete the working install.
- Keep valid secure-store sessions. Updating does not require logout, credential deletion, or
  account deletion. Memory-only sessions require browser login again after restart.

Use the [platform bootstrap](../SKILL.md#official-install-or-update) for every operation.
Keep one restricted upgrade record per current user outside Skill discovery. Claim it
exclusively before changing any files. Resume the recorded upgrade after an interruption;
do not run two upgrades concurrently. Include the source revision, intended and previous
generation, effective scopes, original task states, backup paths and verified stages.
Never put credentials, whole configurations, user data or environment dumps in the record.

## 1. Inventory Before Changing Anything

Record only non-secret facts, using the host's supported configuration interface:

- Every in-scope SMEDC MCP entry, including aliases, user/project overrides, direct remote entries,
  and `npx` or global-package commands. Identify SMEDC by its verified package/path/service origin,
  not just by an entry's name. Never dump whole configurations, process environments, or tokens.
- The skill locations the hosts actually load, including legacy locations and backup folders
  inside discovery roots. Resolve symlinks before classifying distinct copies. Follow the skill
  update procedure for replacement and deduplication. For a general upgrade, inventory official
  installed companions separately from scheduled task dependencies. Follow the
  [installed-companion refresh procedure](https://github.com/YinXiaoyu-1998/smedc-companion-skills/blob/main/README.md#refresh-installed-companions-during-a-general-upgrade)
  to verify provenance, the effective host paths, and the source revision before any replacement.
- Installed launcher versions in the platform directory, plus legacy installs, wrappers, or
  package-manager locations referenced by those entries. Use package metadata to verify identity
  and version. Check a current-user global prefix or isolated `npx` installation if discovered;
  do not search or wipe unrelated package caches.
- Run `inventory` if the approved runtime is present. It reports prepared/active generations
  and version directories in the current root, not live references. If the runtime is absent,
  inspect the existing platform directories without starting old executables. Check real user
  HOME and each host's resolved data and refresh-lock roots. Use the same user context
  throughout. A different HOME can hide the login keychain. On versions that honor XDG on
  macOS, check that the hosts resolve the same lock. Stop on a split root or a newer
  verified installation; never copy credentials or downgrade to force convergence.
- Launcher process owner, PID, parent PID, start time, and resolved Node and JS paths/versions, plus
  any supervisor that can respawn it. Inspect narrowly with OS process tools: `ps` on macOS/Linux
  or `Get-CimInstance Win32_Process` on Windows. Filter locally and redact secret arguments before
  exposing results. Several hosts may legitimately run separate processes of the same new version.

Back up only affected configuration and skill files, with restricted permissions, outside skill
discovery roots. Track the exact temporary paths for cleanup; never print backup contents.
If ownership, a managed installation, or a local customization cannot be resolved, report that
specific blocker before deleting or overwriting it. Never claim a machine-wide inventory from
checking only the invoking host.

## 2. Prepare And Check The New Launcher

Run `install` then `config`. Save the prepared generation, the verified Node and JS paths and
the previous active record. A healthy package is reusable even when a host still points
to a legacy shim. A failed download, bad signature, failed integrity check or failed
local preflight leaves working entries untouched. Check whether an installer still owns
any interrupted staging directory or lock before retiring that exact artifact. Do not
delete unrelated directories or run an unverified package to diagnose it.

## 3. Switch Configuration And Stop Old Processes

Pause affected future triggers and reconcile pending receipts before switching shared files.
Disconnect old clients and their verified dedicated supervisors before testing authentication
with the new runtime. Do not let old and new interpreters refresh the same record concurrently.
Finish or safely cancel affected SMEDC operations before reconnecting; do not interrupt uploads
and then replay them blindly. Use each in-scope host's supported MCP configuration mechanism to
retain one effective `smedc` stdio entry with the absolute Node command, absolute JS entry followed by `serve`, and the sole
`SMEDC_BASE_URL` value. Remove verified duplicate/legacy SMEDC entries, including shadowing
overrides and remote/npx alternatives. Preserve all unrelated entries and settings.
Compare parsed configuration before and after the change, excluding only the intended SMEDC
entry. A host CLI can rewrite unrelated settings even when `mcp add` succeeds. If it does,
restore only the settings it changed from the restricted backup, preserve concurrent edits,
and verify the comparison again before reconnecting. Never print configuration secrets.

Stop/disconnect the affected MCP connection through its owning host, then reload/reconnect it.
If only a host restart is supported, restart that host. Changing a config file, running
`mcp remove/add`, or opening a new chat is not proof that an existing launcher process stopped.
The launcher itself has no `stop` or `restart` CLI command; use the owning host or the verified PID procedure below.
Disable or update an obsolete SMEDC-only supervisor/autostart before terminating its child;
never disable an entire shared agent runtime just to remove a launcher autostart.

Reinspect the inventory across hosts and retire every verified old SMEDC launcher, including
processes started before this task. Host ownership alone is not a reason to leave one running.
For each remaining old launcher, verify the current user, exact package
path, PID, parent, and start time again immediately before termination to avoid PID reuse. Prefer
the owning runtime's stop operation; otherwise send SIGTERM to that individual PID on macOS/Linux
and wait a bounded interval (for example, 10 seconds). If it still remains, revalidate identity
before SIGKILL. On Windows, prefer host shutdown, then use `Stop-Process -Id` only for the
revalidated launcher PID and verify exit. Never use `killall node`, broad `pkill` patterns,
`taskkill /IM node.exe`, or indiscriminate process-tree termination. If it respawns, resolve its
owning configuration/supervisor instead of repeatedly killing it.

If restarting would terminate the agent doing this work and no supported reconnect is available,
give the employee the exact host restart action and the remaining verification steps. Mark the
upgrade **pending restart and verification**. Resume at the inventory checks after restart;
do not claim success or discard recovery files prematurely.

### Host Reload And Resumption

Use a reconnect operation exposed by the owning host only when it is available to this session.
An API mentioned in documentation is not evidence that the running host exposes it. If the
supported operation is unavailable or denied, stop that route; do not probe private IPC sockets,
start a separate agent server as proof, bypass a UI denial, or repeatedly terminate shared runtimes.
Installing the launcher and editing its entry cannot refresh a tool catalog already loaded by a host.

For Codex desktop without an accessible reconnect operation, tell the employee to finish active
SMEDC transfers, fully quit Codex (`Cmd+Q` on macOS; Exit/Quit on other platforms), reopen it, and
return to this chat with “继续验证 SMEDC 升级”. Closing a window may leave its runtime running.
A new chat may refresh skill instructions, but does not by itself prove MCP reconnection.
Offer a new chat only if the host needs one to reload skills or the original chat cannot resume;
it must run the same native-connection verification before claiming completion.

Before yielding, leave a short, non-secret continuation record: host and approved version,
official skill revision and installed path, completed checks, remaining verification/cleanup,
and exact recovery-file paths outside discovery roots. Record companion revisions, paths, and
pending refresh or reload steps as well. Do not include configuration contents,
credentials or business records. For scheduled workflows, retain the scoped task IDs, original
states and pending update steps in that record. After restart, inspect the current state first.
Continue the original user request after verification, then remove old files and recovery
material under step 5.

## 4. Prove The Host Uses The New Version

Re-read effective MCP configuration and inspect the newly connected host's native tool list.
Verify its negotiated server version if the host exposes it; otherwise correlate the new
launcher PID/start time and resolved package path with that host's re-established connection.
Both must identify the approved version. A config path or separately executed `--version` /
`self-check` alone cannot prove the version of the host's existing connection. Do not invent a
version tool or hand-craft JSON-RPC to obtain this evidence.

Verify the Node executable and JS entry behind each new process, even if the launcher
version stayed the same. Start with one foreground host and call `smedc_auth_status` via
its native connection. On an authenticated upgrade confirm `smedc_get_current_user`
against the service before proceeding one host at a time. Never read the store directly.
If a storage error, denied prompt, unexpected account or second Keychain request occurs,
stop, keep affected tasks paused, and report the exact stage. Do not treat a denied or
locked store as a missing session. For a genuine missing session use normal browser login
only within scope. If native tools are unavailable, the connection
cannot be correlated, or a host still uses an old launcher, report **verification incomplete**.
Do not describe a standalone self-check as host verification.

When the original request concerns account access and `get_my_permissions` is available, call it
through that new connection for a fresh card. Report its mode, clearance and explicit scope;
`legacy` means the saved business grants are not yet the active read model. An upgrade neither
activates a tenant nor authorizes permission edits. Do not substitute cached identity or earlier
browser observations for this check.

### Finish Installed Companion Refresh And Task Updates

During a general upgrade, use the verified companion checkout and the procedure in step 1.
Update existing tasks and their pinned dependencies through the scheduled workflow procedure.
For other installed official companions, run the installed-copy refresh against the actual host
skill roots after affected in-flight runs are reconciled. Keep all replacements from the same
companion revision, and reuse already-verified copies updated by the task procedure.
Verify every in-scope companion's loaded path and revision. Keep recovery copies and record
pending reloads or blocked copies until verification succeeds.

## 5. Remove Superseded Files

Once all in-scope connections and scheduled task updates are verified, run
`activate <generation>` with the exact value returned by install. Re-read `inventory`
and the effective configurations. Activation never proves that the hosts switched.
A pending restart, inaccessible reference, changed generation, or stale loaded task
keeps the upgrade incomplete. Retain needed files. After a partial cutover resume forward
from actual state. If recovery is needed, stop new connections before restoring only
verified previous settings and the matching active record. Never replay rotated credentials.

A `managed` package in inventory has a matching local tree receipt, not proof of zero
references. Verify ownership and all host, task and supervisor references before deletion.
Only retire superseded, unreferenced SMEDC-private Node directories matching the official
runtime manifest from their verified revision. Preserve Homebrew, nvm, host-bundled and
other shared Node/npm installations. Retire obsolete official installation notes and
task template references; preserve personal notes, mixed backups and custom instructions.
Report conflicting references. Never delete a current JS package merely because its old
shim was referenced.

Delete exact verified old version directories, duplicate skill installations, obsolete SMEDC-only
wrappers, and isolated legacy launcher caches. For a verified current-user global installation,
use its package manager to uninstall only the launcher package after all references are migrated.
If a cache directory also contains unrelated packages, preserve it and report the limitation;
never run a blanket npm-cache purge. Check resolved paths and symlink targets before deletion;
unlink an obsolete alias without following it into the current installation. Never delete an
entire data-home, shared npm prefix, skill root, shared Node.js/npm, credentials, or business files.

Remove temporary downloads and backups created for this successful update. Remove older backup
copies only when verified to contain superseded SMEDC material with no unique user changes;
preserve mixed/unrelated backups and report unresolved remnants. Do not retain old launchers as
permanent fallback versions. On failure, keep recovery files outside discovery roots and report
the incomplete state; restoring an old configuration is recovery, not a successful upgrade. Restore only the affected
SMEDC settings if other configuration has changed since the backup; never overwrite newer
unrelated settings with a whole-file restore.

## Completion Report

Repeat the scoped inventory after cleanup. Confirm no supervisor or task recreates a
legacy entry. Include the resolved Node version and path as well as the JS entry.
Remove the upgrade record only after everything in scope is verified. Report the official skill commit and loaded path,
approved launcher version, host connection evidence, removed old versions/entries/processes,
and remaining blockers. Claim **complete** only when the in-scope hosts load the verified skill
and launcher, no old launcher processes or effective entries remain, and superseded files and
update-created temporary backups are removed. For an upgrade covering scheduled workflows,
report each task's verified package and launcher versions, host state and central registration.
For a general upgrade, report each already-installed official companion's verified revision
and loaded path. An in-scope companion awaiting
replacement or reload keeps the upgrade incomplete.
An in-scope task awaiting an update or readback leaves the upgrade incomplete. State the
inspected scope. Any inaccessible host, remaining old installation, required restart,
or unverified skill reload means **incomplete**,
with the exact next action; do not silently widen permissions or report “no remnants” without proof.
