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

Configuration-only workflow capability 1.1.0 requires launcher 0.29.0 and workflow package 1.0.19 or a compatible newer patch. Check the approved installation pin and deployed capability before use. If the assigned installation is older, update the existing host tasks and recheck their recorded versions and readiness. Existing accounts keep their ordinary data permissions.

In 自动任务 → 每日美团入库, select the stores and datasets to collect, including 套餐销售统计 when needed. Submit each verified single-day original with its workflow upload binding and check for `published`. Employee reads of combo sales require the corresponding same-store `dishes` permission and clearance.

For review operations, use workflow package 1.0.20 or a compatible newer patch. Collect and sync all selected stores and channels. Only stores with automatic replies enabled and included in the reply whitelist qualify for drafting, new-draft email and automatic publication. Email also requires enabled draft notifications. Do not request approval for collection-only reviews.

Register the actual workflow package version. Preserve each frozen run and original action inventory.
Use the original package unless the deployed service explicitly permits compatible recovery.
The candidate 1.1.0 package can reconcile earlier 1.0.x snapshots with their original settings.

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

Verify live capability through the list response. Open the returned “自动任务” entry, reuse existing
settings, and let the user inspect precise store mappings, recipients, publishing stores, named
groups and changes. Saving a paused draft or migration must not activate execution or a new order-scope
requirement.

Configuration changes use `prepare_enterprise_workflow_change` and `save_enterprise_workflow` with
server previews plus expected configuration/integration/control versions. Read the matching schemas.
The companion owns the bounded installation, lease, action, recovery and migration recipes.

### Menu sources (release gated)

The [menu data guide](menu-analysis.md) describes a candidate contract. The current approved
pin cannot run it. After publication and approval, verify launcher 0.32.0 or newer, live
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
  A response containing `zeroConflicts` keeps the run open. Recheck the exact source before explicit
  confirmation. Never copy a conflict hash automatically or re-upload to force replacement.
  A verified final action/job publication remains usable after the original job details expire.
  Retain pending originals. Clean up only the matching confirmed file and hash.
  A blocked source leaves independent branches runnable. No unapproved historical collection,
  account changes, archive restoration or second weekly schedule.

### Weekly report delivery settings

Read the selected business enterprise’s weekly workflow detail.
Use the official settings entry or the existing prepare/confirm/save tools. Show the administrator
the selected channels, sending identities, stores and recipients before confirmation. Read back the
saved settings. With both channels disabled, the verified HTML report stays on the assigned host.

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

First release supports macOS, Codex standalone local cron, IAB and authorized Gmail. Lack of
Meituan login does not block basic SMEDC. Lack of Gmail does not block local report generation.
Preparation checks and first real-run verification are separate; do not send test mail or publish
customer replies merely to test setup. Scheduled runs do not update their own package.

A replacement computer reads existing central enterprise, store, delivery and group settings
and confirmed receipts; only its local login, browser/mail connection, workspace and host task are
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
