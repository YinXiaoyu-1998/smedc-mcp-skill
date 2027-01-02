# Optional enterprise workflows

Use this reference when installing SMEDC, choosing automatic tasks, recovering a paused workflow,
or moving to another computer. This core skill owns official launcher installation/update/login;
[`smedc-workflows`](https://github.com/YinXiaoyu-1998/smedc-companion-skills/tree/main/skills/smedc-workflows)
owns selected workflow dependencies, host scheduling, execution and migration.

Core setup may introduce three independent options: daily Meituan ingestion, Meituan/Dianping
review operations, and 企业全景驾驶舱 on a natural-week schedule. Report each installed/not-installed/blocked
state. Do not silently install business dependencies or create tasks during basic setup, login or
ordinary queries. A selected workflow request authorizes its required dependency installation;
follow its complete-subtree comparison and recovery procedure, preserving newer local changes.

First establish official authentication. For a new organization or an employee joining an existing one, use the [onboarding guide](tenant-onboarding.md#服务入口). The employee completes registration or sign-in on the official page. Never ask for
passwords in chat or create accounts/roles through a workaround. Current admin is required for
workflow configuration, installation and runs; business content still needs its own grants.

The versioned workflow feature requires the companion manifest's compatible launcher/service.
The pinned launcher supports
workflow tools and explicit order scope. Install it through this core skill's exact-pin procedure;
then verify live service capability and current administrator authorization before workflow setup.
If capability is unavailable, report that service gap. Do not substitute `latest`, raw JSON-RPC
or a separate credentialed HTTP client.

Check the [current companion requirements](https://github.com/YinXiaoyu-1998/smedc-companion-skills/blob/main/skills/smedc-workflows/references/installation.md),
the approved installation pin and the deployed capability for the requested action. Do not
select an old package from a historical capability minimum. If the assigned installation is older, update the existing host tasks and recheck their recorded versions and readiness. Existing accounts keep their ordinary data permissions.

In 自动任务 → 每日美团入库, select the stores and datasets to collect, including 套餐销售统计 when needed. Submit each verified single-day original with its workflow upload binding and check for `published`. Employee reads of combo sales require the corresponding same-store `dishes` permission and clearance.

For review operations, collect and sync all selected stores and channels. Only stores with automatic replies enabled and included in the reply whitelist qualify for drafting, configured WeCom draft notifications and automatic publication. Do not request approval for collection-only reviews.

Workflow email is disabled for all three tasks, including retries, migrations and recovery
of older runs. Check `capability.workflowMail` for the service policy. A missing flag on an older
service never authorizes email. Keep `draftNotification.enabled` and `delivery.enabled` false.
Preserve historical addresses when editing unrelated settings. On `WORKFLOW_EMAIL_DISABLED`,
explain “自动任务暂不支持邮件通知，请使用企业微信” and obtain a fresh preview with email off.
Never connect a mailbox, request mail permissions, send messages by email or search sent mail.
Read existing action receipts through the official workflow status tool. Preserve confirmed and
unknown results without redispatch. Never mark unsent mail as delivered.

Use only the configured `wecomNotification` or `wecomDelivery` targets. A missing or failed
handoff never enables another channel. Keep local outputs even when delivery is disabled.
Account activation, password and sign-in messages are separate system functions.

Register the actual workflow package version. Preserve each frozen run and original action inventory.
Use the original package unless the deployed service explicitly permits compatible recovery.
The 1.1.0 package can reconcile earlier 1.0.x snapshots with their original settings.

Choose the configuration query according to the
[core release boundary](../SKILL.md#business-permission-tools-and-release-boundary).
Use a compatible approved launcher with the matching service:

- Call `query_enterprise_workflows { query: { mode: "list" } }` to verify live capability/version and
  retrieve the authenticated enterprise catalog and official settings entry. The list branch accepts
  optional `enterpriseKey`, `cursor` and `limit` (1–100). Pass the response's `nextCursor` as
  `query.cursor` with the same filters to continue.
- Call `query_enterprise_workflows { query: { mode: "detail", enterpriseKey, workflowType } }`
  to read configuration for that business enterprise and workflow type. Both selectors are required.

Use `get_workflow_status` to inspect installation, run and migration state.

For `manage_workflow_installation` → `record_checks`, `firstRunVerification: "verified"`
requires a completed successful run for this installation and the current workflow package,
configuration and shared integration versions. After a configuration or mapping change, read
the current installation in `get_workflow_status`. Use `not_run` for a new scope until it runs,
even when a previous version succeeded. Keep the original timestamps of actual readiness checks.
If the service reports `WORKFLOW_VERSION_CONFLICT` for missing verification evidence, reload the
binding and status before submitting corrected checks. Never retry the unchanged assertion or
start another run to replace an unfinished one.

Verify live capability through the list response. Open the returned “自动任务” entry, reuse existing
settings, and let the user inspect precise store mappings, recipients, publishing stores, named
groups and changes. Saving a paused draft or migration must not activate execution or a new order-scope
requirement.

Configuration changes use `prepare_enterprise_workflow_change` and `save_enterprise_workflow` with
server previews plus expected configuration/integration/control versions. Read the matching schemas.
The companion owns the bounded installation, lease, action, recovery and migration recipes.

### Codex daily recovery (release gated)

Update the existing assigned task and its locked companion together. Workflow 1.5.0 or a
compatible later 1.x package supports both independent Goal tools and execution in the
current chat, including Persistent mode. Keep the actual task model and supported reasoning
setting. A missing standalone Goal API does not require another scheduler or a second chat.
A paused or conflicting Goal or an explicit tool rejection still needs reconciliation.

With the approved launcher (0.40.0 or later), opt in to the existing `lecaiAware: true`
status projection. On service capability 1.4.0 or later, the first `get_workflow_status`
page can include `dailyCatchUp` for the assigned, enabled daily Codex task. Use the
[companion daily loop](https://github.com/YinXiaoyu-1998/smedc-companion-skills/blob/main/skills/smedc-workflows/references/invocation.md#每日定时逐轮追赶)
for scheduled runs and an explicit Run now of that task.

1. Resume the unfinished scheduled run with its original snapshot and receipts. Daily
   snapshots from 1.4.2 or later can resume on a compatible newer 1.x installation
   starting at 1.5.0 with the matching service. Never move a lease to a second computer.
2. Follow the first status page's `dailyCatchUp` and recheck after each verified finish.
   On two cross-day recoveries without additional confirmed actions, the service returns
   `yieldDaily: true`. Save the session and use `deferStalledDaily` to reconcile receipts
   and finish with retained evidence. Never start more source actions on a yielded run.
   Read back `finishedAt` before releasing the lock. Progress on the same Shanghai
   date does not count as another failed recovery.
3. Process `dates` in order. With `prioritizeTarget: true`, handle yesterday first.
   Reuse `targetRunId` even for failed, partial and uncertain results. Report its actual
   outcome. A date in both `dates` and `deferredDates` has independent work alongside
   blocked writes. Use only `snapshot.catchUp.remaining` for historical days.
   Use the existing single-day scheduled start. The service revalidates the scope.
   Never replay an uncertain write. A separate manual backfill requires its confirmed preview.
4. Historical catch-up covers full-day Meituan sources only. Keep weekly checks,
   temporary redemption cutoffs and the seven-day LeCai review in the normal run.
   For the previous full coupon day reuse only `snapshot.reusedCouponStores`.
   Confirm actual published store-days, verified zero observations and complete receipt
   reconciliation. Submission filters and a success label alone cannot prove coverage.
   Use `finishDailyRun` for daily closure. If a response was lost, read back the run
   and any `zeroConflicts` before deciding how to finish. Do not send the conflicting zero again.
5. If the plan is absent, only resume and check yesterday. A midnight change can end a
   batch with dates still outstanding. Report `remainingDates`, deferred writes and attendance
   outside the rolling window. Stop on lost control, lease, permission or unverified finish.

The plan covers the current uninterrupted schedule and authorization period within the
90-day run retention range. A new assignment, restart after pause, schedule change or
change in the daily collection scope begins a new period. Saving unchanged settings or
changing notifications preserves the backlog. Each scheduled date has its own run and
follows the saved notification rules. Reviews, weekly reports and WorkBuddy keep their schedules.

### Paged daily ingestion summaries (release gated)

Use the companion's `recordSummary`, daily `finishDailyRun` (which uses `closeRun`) and `readSummary` on a compatible host.
Check for the published launcher 0.37.0 or later and matching service support before using
`summaryBatch` or `summaryPage`. A single summary request still accepts at most 100 observations
and unresolved items combined and 262144 bytes of UTF-8 JSON. A larger summary is one snapshot
with up to 2048 pages and 32 MiB. Keep the full input if the feature is unavailable.

Each `manage_workflow_run` operation carries the current binding, `summary` page and
`summaryBatch` with `target` (record_summary or finish), zero-based `index`, `pageCount`,
`totalItems` and `summaryHash`. Hash the entire compact, recursively key-sorted JSON in UTF-8
with SHA-256 (lowercase hex). Preserve array order, observations before unresolved items, and
the same phase, status and cleanup throughout. Use one observation per dataset, exact store
and date. Use `record_summary` until the last page, then use the target. Verify the run ID and
batch fields on each intermediate receipt. Only the final validated page commits the snapshot.
Separate unpaged calls replace the prior summary.

On interruption, read the bound run before continuing. Resume an unfinished batch with the
same content and binding. Identical prefix pages are idempotent. Page zero of a different batch
replaces unfinished staging. For `runs[].summaryPage`, continue `get_workflow_status` with
`workflowId`, `runId` and `summaryPage: {summaryHash, offset: nextOffset}` until `nextOffset`
is null. Verify the full count, hash and closure state. Never combine different snapshots or
repeat business uploads to repair a summary.

### Menu sources (release gated)

For [menu data](menu-analysis.md), verify launcher 0.32.0 or newer, live
`enterprise-workflows-v1` capability 1.2.0, configuration schema 1, and companion workflow
package 1.1.0 together. The service's shared `minimumLauncherVersion` of 0.29.0 only describes
the older compatibility floor. Check the assigned device's actual registered versions, package
hashes, refreshed permissions and host readiness. Codex and WorkBuddy use their respective
companion adapters. Leave existing installations and schedules intact when a requirement is missing.

- Use the saved `meituan-daily-ingestion` task. Existing datasets remain unchanged. Select only
  requested sources in `configuration.datasets`. Any new source requires `menuVersion: 1`.
  Selecting either headquarters source also requires an explicit `hqAccountRef`. Check the
  frozen ERP account, enterprise, group and exact store mapping. Preserve the ERP label in the
  original and in `menuSource.storeNames`. A bound workflow action uses the formal store name.
  Do not save new fields from an older editor or drop unknown fields on update.
- `item_sales` uses the previous complete business day. `coupon_redemptions` uses the previous
  complete event day and rechecks one day earlier. The separate `coupon_redemptions_partial`
  upload covers Shanghai midnight up to the exclusive current cutoff. It is derived from the
  redemption selection. A later complete event day supersedes the temporary coverage.
- Within that same task, check `store_dish_catalog` and `store_cost_cards` independently per store. Check `dish_catalog` and
  `cost_cards` once per selected headquarters account. Use the snapshot's Shanghai
  `executionDate` and Monday `weekStart`, including weeks spanning calendar years.
  Run on Monday when possible. On the next actual run that week, only collect missing or
  conclusively failed scopes. A new store does not reopen a completed headquarters check.
- Read `get_workflow_status` for the original `workflowId` and `runId`. Compare
  `weeklyUpdates` by dataset, account, store or headquarters, Monday and any `refreshId`.
  Collect `due`, retry `failed` with the original action ID after confirming failure, reconcile
  `pending` and skip `confirmed`. Missing status blocks the affected weekly scope. Count
  successful checks separately from changed content. Never relabel today's observations as
  last week's. A separately requested one-time weekly refresh uses `prepare_backfill` under
  `manage_workflow_run` with the prior-day window and `refreshWeekly: true`. Require the
  server preview and confirmation before starting it. Preserve `refreshId`. Ordinary approved
  backfills cover only their explicit complete days.
- Reconcile the original frozen run and action inventory before collecting. Recheck live control,
  assignment, lease, scope and eligibility before dispatch. Use the companion's claimed
  `workflowAction` binding for each upload. For headquarters use `upsert_dish_catalog` with
  `enterpriseName`, `workbookPath` and that binding. Check `record_workflow_action` with
  operation `get` first. Only the original unresolved catalog action may continue matching
  batches during its eligible execution day, with identical bytes, the same run and fresh
  authorization. Require the final confirmed action. Never send deletions in a weekly check.
- For partitions (including store cost cards) and group cost cards, reconcile the linked [typed import receipt](job-history.md)
  and then the central action. A zero-row source requires real `observed_zero` evidence and
  `evidenceHash`. Use the companion's `menu-zero` result for the bound `zeroSource`, including
  account, ERP name, date, actual filters and completeness. A partial window only covers its tail.
  A response containing `zeroConflicts` keeps the run open. The daily loop may finish with retained incomplete observations and a needs-attention result. Recheck the exact source before explicit
  confirmation. Never copy a conflict hash automatically or re-upload to force replacement.
  A verified final action/job publication remains usable after the original job details expire.
  Retain pending originals. Clean up only the matching confirmed file and hash.
  A blocked source leaves independent branches runnable. No unapproved historical collection,
  account changes, archive restoration or second weekly schedule.

<a id="optional-lecai-attendance-source"></a>

### Optional LeCai attendance source (launcher 0.40.0 or later)

Check the active installation before enabling Lecai. Use it only after the matching service capability and the invoking host's native tool
discovery expose the required source, action and input schema. Otherwise report the version or
capability gap. Workflow package 1.4.0 or a later compatible package is required. Check the
companion manifest, assigned installation and live capability together before setup or execution.

After verifying the local launcher and its tool schema, supply `lecaiAware: true` inside
`query_enterprise_workflows.query` and at the top level of `get_workflow_status`,
`record_workflow_action` reads, workflow change previews and saves. The companion native
adapter uses the verified `officialBinding.launcherVersion` to opt in. Legacy readers receive
the original 1.2.0 capability and no attendance fields. Keep existing task pins until an
authorized upgrade. Recheck the selected stores' workforce and employee record grants at
preview and save. A first activation cannot select dates before the rolling window.

The existing `meituan-daily-ingestion` configuration accepts optional `lecai` in its daily
configuration. Omitting it on an update preserves the current setting. On first setup, absent means no integration and an empty `stores` list means no collection. It is
not a shared integration: keep existing daily datasets, historical sources, task identity, local
schedule and the original Meituan window unchanged. Do not create another task or select a
source implicitly. The configuration uses:

- For “读取乐才门店”, use the assigned daily installation before enabling attendance. After
  local sign-in, let `smedc-workflows` compare the organization directory to the attendance
  selector. Use `get_workflow_status` to preserve other checks and first-run verification.
  Copy the current installation version to `operation.expectedVersion` on every Lecai
  observation, including failures. On conflict read the latest checks again. Do not retime a stale result.
  Submit `manage_workflow_installation` with `operation.kind=record_checks`, a ready
  `lecai` check and `operation.lecaiDiscovery` containing `{companyName, operatorName?,
discoveredAt, stores: [{code, path, departments}]}`. Use the same observed UTC timestamp for
  the check and readback. Report a failed check without the directory when login or access fails.
  Keep credentials and staff data local. This action does not enable a store.
- Re-read `query_enterprise_workflows` in detail mode. Show the business name, last observation
  and visible store names. Ask the administrator to choose and confirm the corresponding SMEDC
  stores. Use the returned `lecaiDiscovery.companyRef` and `companyName`. Never ask for an internal
  reference or a typed path. Old `accountRef` values are historical metadata only.
- `stores[]` entries are `{storeId, storeName, paths, orgCodes, fromDay, untilDay?}`. Use the
  formal store UUID. Pair each observed path with its organization code at the same index.
  The exact slash-delimited parent store nodes include descendants. Multiple nodes may resolve
  to one store without overlap.
  The last day is inclusive. Refresh the directory on the assigned computer before collection
  and before adding or extending a mapping. The service accepts observations less than 24 hours
  old. Any signed-in Lecai operator who covers the target stores may run it. Do not collect
  extra visible stores. Stop affected attendance work on missing or inconsistent scope and
  continue independent Meituan work.
- Optional employee department suggestions use `departments[]` entries of `{path, departmentId}`.
  Use a discovered Lecai path and an SMEDC department. An empty list is valid. The suggestion
  helps a person complete an employee profile and cannot change its confirmed department.
  Sales attribution uses only the authorized SMEDC dish catalog. Report unmatched sales separately.

Check capability `lecai: true` and a compatible workflow service version (1.3.0 or newer).
A regular scheduled run for yesterday keeps `snapshot.window` unchanged and derives optional
`snapshot.lecaiWindow: {startDate, endDate}` from `window.endDate` minus 6 days through
`window.endDate`, inclusive: seven Shanghai dates on the
frozen execution date. The first and later windows follow the same rule, and a resumed run keeps
its original dates. Only a scheduled run for yesterday derives this window. Scheduled Meituan catch-up days, manual backfills, weekly
refreshes and older runs do not create one. Never widen, slide or backfill LeCai dates yourself.

Workflow package 1.4.2 requires service capability 1.3.2 for LeCai. On the same assigned
installation, pause local triggers, reconcile actions and retain the previous lock and originals
before upgrading. Refresh readiness and the directory. A still-open 1.4.1 scheduled daily run
with a frozen LeCai window can resume on 1.4.2 even after midnight. Keep its run ID, dates,
observation time and receipts. Revalidate the retained original locally before considering
another export. Never resubmit confirmed batches or change an in-flight file.

A verified export format or totals failure may finish as `[attendance:file]` partial with files
retained only after all independent work and action reconciliation. Missing or damaged files,
unknown outcomes and transport failures still require reconciliation. Let the next ordinary
window recheck overlapping dates and report any dates that aged out.

For an explicitly requested same-window attendance retry, use the installed workflow adapter
(1.4.1 or later, LeCai service capability 1.3.1 or later). Its local `retryAttendanceRunId`
identifies the latest closed scheduled run when only closure was deferred (or only a file
deferral on 1.4.2 with capability 1.3.2 or later) and no attendance actions were claimed. Never send that local option to MCP. The adapter checks the assigned
installation, versions and original receipts, opens a separate current scheduled lease,
and carries forward the original business observations. Keep the configured store start dates.
On recovery use the frozen `snapshot.attendanceRetrySourceRunId` to restore the
original scope and validated observations. For older snapshots reconcile the original
deferral and verify the retry has no business actions before proceeding.
Do not re-export Meituan data or resend its daily notification. If the Shanghai date has
changed before the retry starts, use the next ordinary rolling run.

The frozen workflow action identity is
`{kind: "attendance", companyRef, storeNames, window: {startDate, endDate}, sourceHash}`.
`sourceHash` is the SHA-256 of the canonical normalized JSON file bytes without a trailing
newline. Confirm that action against the snapshot and the claimed `workflowAction` returned by
the service; never fabricate or reuse a binding. `manage_workforce` `import_external_attendance`
is workflow-bound only: it is not a manual upload, an arbitrary historical range or a
self-service action. Follow the [external attendance import](workforce.md#external-attendance-import)
rules for the request, normalized input and receipt. Submit one store or a group of linked stores
per batch with complete days. Each action spans one date inside the frozen window. An empty
export is a gap until verified. Loan rows use
the working store and path with `homeStoreId`, and only verified non-overlapping allocations.

[`smedc-download-lecai-attendance`](https://github.com/YinXiaoyu-1998/smedc-companion-skills/tree/main/skills/smedc-download-lecai-attendance)
performs the local LeCai daily statement, hourly loan statement and department attendance
reconciliation exports. Login stays in the local browser, original workbooks stay local, and
only the minimal normalized batch reaches the bound workflow. A download alone is not an upload.
Use `lecaiEnabled: true` when installing the selected daily source. Install this optional companion only on explicit request; reading this section installs nothing.

Read the authorized run's `attendanceCounts` for created, linked, pending and incomplete counts.
An identity pending on seven days counts once. Do not add daily counts or infer missing records
when access is reduced. After loss of a response, reconcile the original action. Only resume
a confirmed rejection or a still-open intent for the exact original file after the service grants
a fresh claim. Never repeat confirmed writes or redispatch an unknown result.

If LeCai preparation or transfer fails, continue the independent Meituan stages and retain the
unfinished source scope. Do not add a schedule, silently extend authorization or recipients, or
claim success without the final receipt. A successful import auto-confirms its workflow action;
use `get_workflow_status` first for an uncertain result. Report per-store-day versions, changed
and row counts without employee-level details. Preserve old snapshots and do not let a late old
batch overwrite a newer version.

### Weekly report delivery settings

Read the selected business enterprise’s weekly workflow detail.
Use the official settings entry or the existing prepare/confirm/save tools. Show the administrator
the selected channels, sending identities, stores and recipients before confirmation. Read back the
saved settings. With both channels disabled, the verified HTML report stays on the assigned host.

For enabled WeCom delivery, read `configuration.wecomDelivery.mode` before selecting candidates. For execution and recovery,
use the frozen run's mode. Omitted mode in a legacy configuration or explicit `host` selects the
host instructions below. For `server`, use the server handoff procedure below. If the mode is
unknown or the client cannot preserve it, stop and report the compatibility gap.

#### Host delivery

For 企业微信 delivery, verify support in the connected launcher, service and installed workflow
package. Consult the core
Skill’s approved release pin before installing a launcher. If the installed combination lacks these
fields, report the version gap. On compatible versions, read the weekly detail’s `wecomDiscovery`
and `configuration.wecomDelivery`. Preserve `configuration.delivery` when editing the WeCom channel.

Use the assigned host to discover the chosen bot’s reachable conversations. Present the bot name,
conversation names, types and discovery time. Bind the confirmed selection to that bot and the
returned conversation identities. When candidates are missing or stale, follow the companion
installation or update procedure to refresh them. Recheck the selection when switching bots.
The host owns the bot secret and the WeCom connection. Candidate registration carries the bot and
reachable conversation metadata. The saved delivery configuration identifies the selected bot and conversations.
Consult the companion workflow for channel-specific readiness, attachment delivery and recovery.

#### Server delivery (launcher 0.34.0)

Use the approved launcher pin. Launcher 0.33.0 cannot perform this handoff.
Before enabling, verify an independently released and approved launcher 0.34.0 or newer,
workflow package 1.2.0 or newer on the assigned installation, and live `serverWecom: true`
from the workflow list. Verify the connected launcher exposes `handoff_weekly`. If any check
fails, leave settings intact and report the missing requirement. Never fall back to host sending.

1. Open 管理设置 → 第三方接入 → 企业微信连接 for the selected business enterprise.
   The connection belongs to the enterprise and does not require a task or any registered stores.
   Only the administrator enters Bot ID and Secret or rotates credentials in the management UI.
   A new subscription can replace an existing connection. Confirm the impact before connecting.
   Use the same UI to disable a connection or revoke a binding.
   Keep secrets and pairing codes out of agent chat, MCP, logs and snapshots.
2. Choose a group or individual and enter a conversation label. Have the user send the binding command
   and a fresh six-digit comparison number by mentioning the bot in the group or messaging it
   privately. Never reuse a password or sign-in code. The initiating administrator checks the
   original conversation, enters that number in the management UI, and verifies the result
   is bound. A pending or expired result does not authorize use. With explicit
   approval, test the fixed sample text and HTML attachment in that conversation. Recheck both
   after rotation. Bindings have no store scope. The administrator selects the recipients
   of the full report in 自动任务 → 企业全景驾驶舱（自然周）. Successful server weekly
   sends refresh the 30-day eligibility window separately for text and attachments on that
   conversation. Do not send unsolicited test messages to renew either capability.
3. Reconcile old and in-flight runs with their original sender. Switch only with administrator
   confirmation for a future report week. Use only `serverWecomDiscovery` from the weekly detail.
   Set `wecomDelivery.mode` to `server`, `botId` to the public connection ID, `targets[].chatId`
   to each public binding ID and `effectiveFrom` to the first report week's Monday (`YYYY-MM-DD`).
   Never infer IDs from names, host discovery or raw provider IDs. Reselect targets after a bot
   change. Preserve `configuration.delivery`, the schedule and paused state. Preview, confirm,
   save and read back the mode, week and targets. Never switch senders within a frozen run.

The assigned host still schedules, generates, verifies and retains the final natural-week
企业全景驾驶舱 HTML.
For server mode, the companion uses the official launcher with the current run binding.

```text
manage_workflow_run { workflowId, operation: { kind: "handoff_weekly", installationId,
  runId, assignmentEpoch, controlVersion, artifactHash, filePath } }
```

Use the assigned host's installation ID, the absolute path to the nonempty final HTML
(up to 20 MiB) and its SHA-256 hex digest. The launcher transfers the file. Never supply
file contents in chat, URLs, credentials, recipients or message text. Do not invoke the WeCom
CLI or register host WeCom intents or receipts, including during recovery.

Check the returned `runId` and `wecomHandoff`. On response loss, read `get_workflow_status`
with the original `workflowId` and `runId` and inspect the matching `runs[].wecomHandoff`
before any retry. Only a matching `artifactHash` with state `accepted`, `confirmed`, `partial`,
`unknown` or `blocked` proves server ownership. For `pending`, absent evidence or conflicting
bytes, retain the original and reconcile the same run. Never blindly resubmit or replace it.

After takeover, finish normal host duties and submit the usual finish operation. The service
determines the overall result, which may still be partial. Check `parts` for both `message`
and `attachment` per frozen target. Report missing or pending parts, failed or blocked reasons
and available action IDs. Leave retries to the service. For unknown results, require audited
administrator reconciliation in the original conversation. Never replay confirmed parts.
Provider confirmation indicates acceptance only and does not establish that anyone read it.
After explicit operator confirmation and status review, the same handoff with
`retryFailed: true` and the identical file can requeue exhausted, explicitly failed parts
or restore an expired private copy for unsent parts. Never request it automatically or use
it to resolve uncertain sends. The original installation and current authorization must still match.

### Run recovery and migration

Cold recovery must discover previous actions before deciding what remains. On a compatible
service, `get_workflow_status` with the original `workflowId` and `runId` also returns
`runActionRefs` (actionId/runId/state/updatedAt for all action states) and
`nextRunActionCursor`. Use `limit` up to 100; pass that cursor back as `actionCursor` with
the same workflow/run to read the next page. Retrieve the discovered IDs in bounded
`record_workflow_action` `get` calls and persist the returned minimal receipts. A missing
`runActionRefs` field means this recovery capability has not been deployed, not an empty run.
The existing workflow-wide `pendingActions`/`nextActionCursor` stream remains separate;
do not mix its cursor or scope with the per-run inventory. Confirmed and unknown actions
remain non-replayable after local state loss. Durable action history may outlive the run
detail, but it does not authorize resuming an expired or finished run.

This inventory is an additive server response on the existing strict input contract;
the approved launcher forwards it without a new tool or transport. Verify the
matching service response before relying on it. It carries no original files, review bodies,
report content or credentials, and does not grant ordinary business reads.

Host task IDs are local to each computer. An explicit same-computer migration updates the existing
task ID and verifies its readback; another computer uses IDs returned by its own host, never an old
ID as an update target. Migration stages rely on the assigned installation, advanced assignment
epoch and fresh host readback, not a different task ID. First-run verification remains required.

Shared mapping previews identify affected task types and stores; a dependent configuration change
requires a fresh preview. After pause/reactivation or explicit takeover, resume the original run ID
with the current verified assignment/control binding returned by the service. Its original window
and snapshot remain fixed. Restrictive settings apply before the next new action and accumulate
for unfinished runs; later expansion applies to a new run. Follow the companion's recovery recipe.

First release supports macOS, Codex standalone local cron and IAB. Lack of
Meituan login does not block basic SMEDC.
Preparation checks and first real-run verification are separate; do not send test notifications or publish
customer replies merely to test setup. Scheduled runs do not update their own package.

A replacement computer reads existing central enterprise, store, delivery and group settings
and confirmed receipts; only its local login, browser connection, workspace and host task are
new. It does not re-onboard the enterprise. Old-machine takeover and private three-task migration
require the companion's source-bound preview, complete paged receipt import/readback, explicit
assignment handoff and host readback. Do not replace or pause existing tasks during development
or package installation. Unknown external results remain blocked for reconciliation, never replayed
because a task ID or computer changed.

The weekly 企业全景驾驶舱 can use authorized in-store order history when the service and companion
support the same trend windows. Before downloading, verify the frozen stores and the account's current read permissions for `in_store_orders`. Use the existing
per-action eligibility check for planned history. The current workflow can start with the regular
business and dishes permissions if order history is unavailable. Follow the companion for
coverage and range planning.

New workflow in-store uploads explicitly declare `settled_only` only with the compatible released
contract. Old published clients remain on their documented compatibility path until explicit cutover;
never omit the new field to bypass a workflow requirement, infer historical order scope, modify an
original workbook or treat a missing store/day as zero.

### Business WeCom notifications (phase 1 follow-up)

Keep the approved installation pin. Launcher 0.37.0 is published and verified. Enable notifications only after confirming the assigned computer uses launcher 0.35.0 and workflow package 1.3.0 or compatible newer releases with the matching service. Verify the assigned installation, `serverWecom: true`, the workflow detail's `serverWecomDiscovery` and the `handoff_review` operation. Capability version 1.2.0 alone cannot prove support. Use the management page to select bound conversations. A conversation label carries no business restrictions.

- In 自动任务 → 评价处理, for new drafts, select stores within the automatic reply whitelist for each group of recipients. Skip empty groups. Before publication, sync the verified original reviews and confirm the current run's `review_sync` action using `smedc_readback`. The companion submits `manage_workflow_run` with `operation.kind=handoff_review`, the run binding, `syncActionId`, `recordId`, `feedbackId` and `draft`. Up to 19 more items may be provided in `additionalDrafts`. Never pass destinations, a custom message or robot credentials. The draft is not a published merchant reply. The service deduplicates each review per conversation.
- In 自动任务 → 每日美团入库, select the recipients of the entire scheduled result. Report true per-dataset observations and unresolved items. Only a final `finish` triggers the summary, including failed or blocked runs. Saving progress, resuming and manual backfills do not trigger it. Never attach originals or send a separate host notification.
- In 台账下载中心, an enterprise administrator may configure store-to-conversation rules independently of personal PDF access. The enterprise retains these rules when administrators change. Only eligible PDFs published by daily reconciliation are sent. Manual regeneration and operator backfills are excluded. Personal PDF access still requires current grants.
- Inspect delivery receipts at the corresponding management entry. A handoff is not proof of receipt. Reconcile uncertain results in the original conversation before any recovery.
