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
Launcher `0.28.0` is published, independently verified and approved for installation, including
workflow tools and explicit order scope. Install it through this core skill's exact-pin procedure;
then verify live service capability and current administrator authorization before workflow setup.
If capability is unavailable, report that service gap. Do not substitute `latest`, raw JSON-RPC
or a separate credentialed HTTP client.

Scheduled `combo_sales` uploads require a matching deployed service and the launcher compatibility declared by the selected workflow package. The upload binding was introduced in workflow package 1.0.12. For a task using a standing `dishes` grant to upload combo sales, upgrade the existing host task in place to workflow package 1.0.14 or newer and verify its package pin and central registration. Hosts pinned to 1.0.12 or 1.0.13 look for an explicit `combo_sales` grant.

In 自动任务 → 每日美团入库, select 套餐销售统计 in the collection scope. For a new standing upload grant, select 菜品销售 (`dishes`) for the intended stores. An existing combo-only grant still covers just combo sales at its granted stores. Employee reads require the corresponding same-store `dishes` permission and clearance. Submit each verified single-day original with a workflow upload binding and check for `published`.

The service capability version and companion package revision are separate. The v1 service
supports stable `1.0.x` workflow packages; other minor/major lines and prereleases require a
compatibility update. Register the actual package version. Each run remains pinned to its exact
package revision, including resume; never report `1.0.0` to bypass an incompatibility response.

Choose the configuration query according to the
[core release boundary](../SKILL.md#business-permission-tools-and-release-boundary).
Use the approved launcher `0.28.0` with the matching service:

- Call `query_enterprise_workflows { query: { mode: "list" } }` to verify live capability/version and
  retrieve the authenticated enterprise catalog and official settings entry. The list branch accepts
  optional `enterpriseKey`, `cursor` and `limit` (1–100). Pass the response's `nextCursor` as
  `query.cursor` with the same filters to continue.
- Call `query_enterprise_workflows { query: { mode: "detail", enterpriseKey, workflowType } }`
  to read configuration for that business enterprise and workflow type. Both selectors are required.

Use `get_workflow_status` to inspect installation, run and migration state.

Verify live capability through the list response. Open the returned “自动任务” entry, reuse existing
settings, and let the user inspect precise store mappings, recipients, standing authorizations, named
groups and changes. Saving a paused draft or migration must not activate execution or a new order-scope
requirement.

Configuration changes use `prepare_enterprise_workflow_change` and `save_enterprise_workflow` with
server previews plus expected configuration/integration/control versions. Read the matching schemas.
The companion owns the bounded installation, lease, action, recovery and migration recipes.

### Weekly report delivery settings

Read the selected business enterprise’s weekly workflow detail and standing authorizations.
Use the official settings entry or the existing prepare/confirm/save tools. Show the administrator
the selected channels, sending identities, stores and recipients before confirmation. Read back the
saved settings. With both channels disabled, the verified HTML report stays on the assigned host.

For 企业微信 delivery, verify support in the connected launcher, service and installed workflow
package. Weekly WeCom delivery requires launcher 0.28.0 or later and workflow package 1.0.18 or later. Consult the core
Skill’s approved release pin before installing a launcher. If the installed combination lacks these
fields, report the version gap. On compatible versions, read the weekly detail’s `wecomDiscovery`
and `configuration.wecomDelivery`. Preserve `configuration.delivery` when editing the WeCom channel.

Use the assigned host to discover the chosen bot’s reachable conversations. Present the bot name,
conversation names, types and discovery time. Bind the confirmed selection to that bot and the
returned conversation identities. When candidates are missing or stale, follow the companion
installation or update procedure to refresh them. Recheck the selection when switching bots.
The host owns the bot secret and the WeCom connection. Candidate registration carries the bot and
reachable conversation metadata. The standing authorization must cover the selected bot, recipients and stores.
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
the approved launcher `0.28.0` forwards it without a new tool or transport. Verify the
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

A replacement computer reads existing central enterprise/store/mail/group/authorization settings
and confirmed receipts; only its local login, browser/mail connection, workspace and host task are
new. It does not re-onboard the enterprise. Old-machine takeover and private three-task migration
require the companion's source-bound preview, complete paged receipt import/readback, explicit
assignment handoff and host readback. Do not replace or pause existing tasks during development
or package installation. Unknown external results remain blocked for reconciliation, never replayed
because a task ID or computer changed.

The weekly 企业全景驾驶舱 can use authorized in-store order history when the service and companion
support the same trend windows. Before downloading, verify an active `download` grant for
`in_store_orders` at the frozen stores and the account's current read permissions. Use the existing
per-action eligibility check for planned history. The current workflow can start with the regular
business and dishes permissions if order history is unavailable. Follow the companion for
coverage and range planning.

New workflow in-store uploads explicitly declare `settled_only` only with the compatible released
contract. Old published clients remain on their documented compatibility path until explicit cutover;
never omit the new field to bypass a workflow requirement, infer historical order scope, modify an
original workbook or treat a missing store/day as zero.
