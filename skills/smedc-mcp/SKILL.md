---
name: smedc-mcp
description: >-
  将门店利润表在本地清洗后按门店 UUID 写入企业智脑（SMEDC），查询月度财务数据，或上传其他资料，或查询其中的资料和营业额：当员工要求把文件/文档/表格上传到
  企业数据中枢、企业资料中枢、企业知识库或企业数据库，或想基于已上传的企业资料提问业务问题时使用。
  核对逐单品项、核销、门店菜单观测和候选成本时先检查菜单数据的版本与权限。
  需要菜单分析数据准备、盈利结构诊断、一帅九将、SKU 精简或季度上新时，按需求找到对应的本地配套技能。
  员工要维护总部套餐、查询实际售出的套餐子菜或核对其部门归属时也使用本技能。
  用户要查看或维护企业智脑（SMEDC）门店资料（位置楼层、面积、租金或平面图附件）时也使用本技能。
  用户要管理门店排班、核对考勤、审批补卡或本人打卡，查看人效、比较门店或部门时段人力，
  配置每日任务的可选乐才考勤来源，处理员工档案待补全或身份冲突时也使用本技能。
  用户要求更新 smedc-mcp 或 smedc-mcp-skill 这个 skill 时也使用本技能。
  用户询问 SMEDC 配套分析、报表或扩展 Skill，或想在组织内分享、查找、下载、替换或撤下 Skill 时使用。
  用户查询组织保质期对照表、管理员上传物品保质期 CSV 时也使用本技能。
  用户询问企业智脑门店巡检问卷、巡检照片或巡检配套 Skill 时也使用本技能。
  安装、检查连接、登录、退出或升级企业智脑（SMEDC）、选择企业自动任务或换电脑恢复工作流时也使用本技能。
  企业入驻资料准备、新账号业务授权与管理员 MCP 权限配置时也使用本技能；不负责创建组织、账号或处理密码。
  Also use when users ask about optional SMEDC analysis, reporting, inspection, or extension skills.
  Also use for attendance, labor efficiency, schedule and workforce queries, the optional LeCai
  attendance source in daily workflows (smedc-download-lecai-attendance), incomplete employee
  records, and employee identity issues.
  Also covers updating this skill from its official GitHub source and installing, configuring,
  and authenticating the official SMEDC remote MCP
  launcher (api.smedatacenter.xyz); accesses SMEDC through the launcher only and never exposes employee
  credentials or service infrastructure.
metadata:
  launcher-package: smedc-mcp-launcher@0.40.0
  source-repository: https://github.com/YinXiaoyu-1998/smedc-mcp-skill
  source-path: skills/smedc-mcp
---

# SMEDC MCP

Use SMEDC only through its official remote MCP launcher. This skill is the
current-user installation and recovery runbook for an employee-owned agent; it is not a
service-operations runbook.

Use the exact launcher pinned in this Skill’s metadata. A general upgrade refreshes the official Skill before resolving that pin.

[Install](#official-install-or-update) · [Sign in](#device-code-login-flow) · [Configure host](#configure-the-invoking-agent) · [Remove or uninstall](#removal-and-complete-uninstall)

## Business Permission Tools And Release Boundary

The current business-permission contract requires the matching service rollout and enabled
organization authorization. Organizations start enabled. Suspended reads require operator attention. Follow
[business permissions and controlled management](references/business-authorization.md) when
those tools are available. Permission checks always happen on the service; cached identity is
not a permission card and does not authorize content.

The pinned launcher supports the consolidated downloads, import receipts and
inspection-photo workflows. Verify that the connected service exposes the matching input branches.
After an authorized upgrade, reload the MCP host and verify the required tools and input branches
through its native connection. If the branch is missing or the launcher and
service disagree, report the capability or version gap to the operator.

## Employee And Business Directories (Published Launcher, Service Gated)

The employee and business directory tools are included in the pinned launcher
and require the matching service rollout.
Use [employee and business directories](references/employee-directory.md) only after the connected
launcher discovers the tools and the operator has confirmed the matching service is available.
Account permission calls also use the account field declared by the connected release.

The employee-directory branches for incomplete records and identity issues
(`includeIncomplete`, `incompleteOnly`, `list_identity_issues`, `resolve_identity`) require the
additional launcher 0.40.0 service and tool-discovery gates in
[incomplete records and identity issues](references/employee-directory.md#incomplete-records-and-identity-issues).

## Monthly profit statements (release gated)

For 门店利润表, use [monthly profit statements](references/profit-statements.md) and the
local `smedc-profit-statements` companion. Only send normalized JSON with directory UUIDs.
Never upload the original. Launcher 0.36.0 also requires the matching service and explicit tenant authorization.

## Cost Cards (Published Launcher, Service Gated)

For cost-card original uploads, directory lookup, same-name disambiguation, local CSV
analysis, archive/restore and cleanup, read [cost cards](references/cost-cards.md).
Verify the matching service rollout and explicit tenant category configuration before use;
package installation or tool discovery alone does not establish readiness.
Current cost-card directory and CSV downloads remain current-state queries with no date selector.
The sales-analysis selection below is the 0.41.0+ candidate branch (matching service and native
host tool discovery gated, not enabled by the 0.40.0 pin). For sales analysis, v3 menu evidence
selects each row's cost card independently by the nearest
available day: exhaust usable same-store cards across periods before group current/history and
provably applicable enterprise-general cards, using bidirectional day distance with the earlier
date on equal distance and the latest successful observation before frozen `asOf`. Store cards
and group cards keep independent category grants; admin management does not grant read access.

## Store Reviews (Published Launcher, Service Gated)

For structured platform review synchronization and authorized history queries, read
[store reviews](references/store-reviews.md). Confirm the matching service release and explicit tenant
configuration before use. The reference owns enterprise selection, atomic batches,
null/omission, pure ratings and verified published reply semantics; it does not authorize platform
reply publication or change companion approval rules. The pinned launcher includes the
platform reply-status extension (`replyStatus` / `replyStatuses`) and optional platform identity
(`feedbackId`); use them only after confirming the
matching service rollout and tenant configuration. Local draft/approval labels are not service states.

## Store profiles

For store address, floor, area, rent or floor-plan attachments, read
[store profiles](references/store-profiles.md). The pinned launcher supports these tools.
Verify the matching service and live grants before use. Ordinary employees need no
inspection or admin permission. Check each store's `canWrite` before editing.
Dynamic all-store read access never grants write access by itself.

## Workforce, Attendance Sources And Labor Efficiency (0.40.0)

For store scheduling, attendance corrections, an employee asking to punch now, labor-efficiency
queries or the optional LeCai attendance source, use
[workforce, attendance and labor efficiency](references/workforce.md). Confirm the connected host
advertises the requested action and the service returns the current scope. Attendance identity
pairing is documented under [employee directories](references/employee-directory.md). Dated
business-day rules are maintained under [store profiles](references/store-profiles.md).

The optional `lecai` source for the existing daily workflow and workflow package 1.4.0 or a later
compatible package are described under
[enterprise workflows](references/enterprise-workflows.md#optional-lecai-attendance-source).
This Skill installs launcher 0.40.0. Use the new
`labor_efficiency`, `import_external_attendance`, `list_identity_issues` and `resolve_identity`
branches only after an approved launcher, a matching service and native host tool discovery
expose the exact action and input schema. Otherwise report the version or capability gap; do not
change the pin or bypass discovery.

Existing `query_workforce` requests remain valid, including `labor_efficiency` without a
`version` field. The 0.41.0+ candidate `labor_efficiency` request with `version: 2` returns
`resultRef` and `rows[].metricRef`; `action: "labor_contributions"` uses the same scope
parameters without `version` plus `resultRef`, `metricRef` and `cursor` for permission-checked
pagination. Use these only when an approved launcher 0.41.0 or newer, a matching service and
native host tool discovery expose the exact version, action and input schema; otherwise report
the version or capability gap and keep the 0.40.0 install pin. Summary read access does not grant
employee-detail read access: without the existing employee-detail permission, stop at the
readable summary and never fabricate or embed personal rows. Reauthorize before each page;
revocation, forged or cross-scope references, or source version changes stop old cursors from
continuing. See [workforce, attendance and labor efficiency](references/workforce.md).

For department investigations, request `includeAttributionEvidence: true` only on
`labor_contributions` with `byDepartment: true` when the 0.42.0+ launcher, matching service
and native discovery support that branch. Keep the flag fixed through pagination. Check
`attributionEvidence` against the same store and source row. Keep trial judgments local,
separate from confirmed assignments, order eligibility and recipe identity. Never save a
relationship as a side effect of analysis.

Reports and chat state judgments and actions without restating numbers already shown in tables
or adding template disclaimers. Every business number is a drilldown entry that expands layer
by layer from formula or aggregation to authorized source rows and returns to the same scope;
stop at the readable summary when detail permission is absent and never embed unauthorized
personal or hidden rows in HTML, scripts, caches or hidden workbook sheets. Put necessary fact
gaps (「事实缺口」), methodology and exclusions once in a single default-collapsed（默认折叠） drawer at
the end of the report, or omit it when unnecessary; never repeat them in every card, metric or
footer.

Labor efficiency uses the intersection of current store-workforce authorization and the required
sales-category read grants. An administrator role does not imply data access. External attendance
import is bound to a claimed workflow action and leaves native schedules, punches, login or WeCom
identity, and approvals unchanged. An employee's native self-service punch remains isolated. All
examples are synthetic.

## Enterprise Onboarding And New Account Permissions

For enterprise onboarding or account permissions, follow
[the administrator UI entry workflow](references/tenant-onboarding.md). The enterprise-bound UI reuses a valid browser sign-in from official device login;
it checks current tenant membership and admin role on every page/API, defaults to Chinese and supports English. The UI is implemented in the current service; verify the target enterprise entry before handoff.
Developers share the verified entry with enterprise admins. Users configure through
the UI rather than filling JSON. Existing enterprises reuse their rules for new accounts. JSON is
an optional internal record only. Explicitly requested MCP management uses the current controlled tools;
employees joining an existing organization use operator provisioning. For new organizations, direct the person to [official registration](https://app.smedatacenter.xyz/register) when available. Only the person may enter their email, verification code and password. Never operate the registration UI, request codes or register through MCP.

## Update This Skill

The canonical skill name is `smedc-mcp`; `smedc-mcp-skill` is its repository
name and a recognized user-facing alias. “帮我更新 smedc-mcp-skill 这个 skill” means
refresh this skill's files from its official source. The request authorizes that local update;
do not ask which kind of update the employee means when they explicitly name the skill.

“帮我升级一下企业智脑”, “帮我升级一下 SMEDC”, and “给我升级一下 SMEDC” request the general upgrade below.
“只更新 smedc-mcp 这个 Skill，不升级 launcher” selects the skill-only procedure.

Official source: [YinXiaoyu-1998/smedc-mcp-skill](https://github.com/YinXiaoyu-1998/smedc-mcp-skill),
directory `skills/smedc-mcp/`, latest commit on the repository's default branch
(currently `main`). A marketplace listing, SMEDC login, MCP connection, and an approved
new launcher pin in the old installed skill are not prerequisites for refreshing the skill.
Use ordinary Git/HTTPS and local file tools for this maintenance task.

Follow [the skill update procedure](references/update-skill.md) for source retrieval, backup,
complete-directory replacement, verification, and host reload. A skill-only update does not
authorize a launcher upgrade. For an authorized launcher update, first refresh this skill if its
copy has not yet been verified against the official default branch, then follow Official Install
Or Update using the
newly verified exact pin. Never derive a new approved pin from server metadata alone. A general
SMEDC update includes the core skill, launcher, all official companion skills
already installed on this computer, and existing official scheduled workflows. Follow
[upgrade, restart, and cleanup](references/upgrade-cleanup.md) and verify the loaded skills
and any existing task definitions before reporting success.

## Optional Enterprise Workflows

For first-time setup, optional automatic tasks, weekly report delivery through WeCom,
paused workflow recovery or another computer, read
[enterprise workflow setup and release checks](references/enterprise-workflows.md). Introduce the
three independently selectable workflows and report their status; basic SMEDC installation does
not silently install them or create tasks. The companion owns their versioned runtime and complete
private migration. Match the approved launcher and current companion manifest to the live service
capability. Keep the registered installation and local schedules during an in-place upgrade.
Each action uses the saved business configuration and current account permissions. Workflow
email is disabled, including for recovery. Installation does not activate workflows or migrate
existing tasks.

For the optional, default-off LeCai attendance source within the existing daily task, read
[the optional source and its requirements](references/enterprise-workflows.md#optional-lecai-attendance-source);
it adds no fourth workflow or schedule.

## Inspection Questionnaires

For inspection context, filling sheets, photos or template maintenance, follow
[smedc-inspection](#optional-companion-skills). Check the tools required by the requested action
and their current input branches in the connected host. Verify the exact store/date fill or
management permission. Account navigation capabilities alone cannot authorize a sheet or photo.
Employees can use the web UI if the launcher cannot read their original photo. Select the
target from the current directory. Ask when the target is ambiguous, and leave unsupported
answers blank when the available evidence cannot establish them.

## Optional Companion Skills

Companion skills are independently maintained workflows that use SMEDC MCP data. They
are not bundled with this core skill and are not required for ordinary SMEDC work. This
skill continues to own launcher installation, authentication, uploads, and authorization-safe data
access; a companion owns its business-specific analysis and deliverables.

- [`smedc-business-analysis`](https://github.com/YinXiaoyu-1998/smedc-companion-skills/tree/main/skills/smedc-business-analysis)
  creates 企业全景驾驶舱 from authorized SMEDC data. Weekly and monthly are reporting cadences.
  The companion also handles operating diagnoses. When it is installed, use it with this core skill
  for those deliverables.
- For menu work, use the [menu companion guide](references/menu-analysis.md#本地菜单分析).
  `smedc-restaurant-pos-cleaning` prepares data and can deliver Excel. Route each requested report
  to its own Skill, `smedc-menu-profit-diagnosis-sop` (profitability), `smedc-yishuai-jiujiang-design`
  (一帅九将), `smedc-menu-sku-slimming` (SKU review) or `smedc-menu-quarterly-refresh` (quarterly planning).
  A user-selected local POS file can be processed without using the MCP partition service.
  Before reusing any SMEDC evidence, recheck live permissions and source versions.
  Let the agent assess product roles and propose actions using available evidence. Honor
  operator choices. Ask only for unresolved decisions that materially affect the request.
  Give the recommendation, numbers and next action directly. Do not restate numbers already
  shown in a table or add template disclaimers in reports, chat, email or exports. Every
  business number is a drilldown entry that expands layer by layer to authorized source rows
  and returns to the same scope; when detail permission is absent, stop at the readable summary
  and never embed unauthorized personal or hidden rows in HTML, scripts, caches or hidden
  workbook sheets. Put necessary fact gaps (「事实缺口」), methodology and exclusions once in a
  single default-collapsed drawer at the end of the report, or omit it when unnecessary.
- [`smedc-download-lecai-attendance`](https://github.com/YinXiaoyu-1998/smedc-companion-skills/tree/main/skills/smedc-download-lecai-attendance)
  downloads and validates LeCai daily attendance, hourly loan details and department attendance
  reconciliation on the assigned computer for the optional daily-workflow `lecai` source. Use it
  with workflow package 1.4.0 or a later compatible release. Login stays in the local browser and
  original workbooks stay local; only the minimal normalized input goes through the workflow-bound
  import. It is optional and installed only on an explicit request.
- [`smedc-delivery-ledger`](https://github.com/YinXiaoyu-1998/smedc-companion-skills)
  coordinates service-generated daily ledger PDFs, ZIP download preparation, and receipt-linked
  quarantine-certificate photo operations after the archive capability is released and enabled.
  When the employee asks for those ledger deliverables and the companion is installed, use it
  together with this skill instead of recreating ledger-specific
  presentation logic here.
- [`smedc-inspection`](https://github.com/YinXiaoyu-1998/smedc-companion-skills)
  reads and fills authorized store inspection questionnaires, attaches evidence-backed photo
  references, and prepares template drafts for explicit review and activation. It is optional and
  requires matching launcher tools, service support, and current store or template permission.
  When the employee asks for an inspection workflow and the companion is installed, use
  it together with this skill; the web page remains usable without it.
- If the matching companion is not installed, explain that it is optional, identify its official
  source, and offer to install it. Install it only when the employee explicitly authorizes its
  installation or has already requested that named companion or all recommended companions.
  Never install it silently during a core-skill install, update, login, upload, or query request.
- Updating this skill does not update a companion, and updating a companion does not change this
  skill or the launcher pin. Follow each repository's own update guidance.

Do not copy companion-specific report logic, dataset transformations, inspection questionnaire
flows, or business conclusions into this base skill. Keep the core boundary below and route only the matching employee request.

## Hard Boundaries

- The employee enters an account password only in the SMEDC browser page. Never ask
  for, accept, read, store, paste, or transmit an email/password, access token, durable
  credential, authorization code, raw `Authorization` header, or credential-store record.
- For SMEDC service access, use only launcher configuration and tools. Do not call
  SMEDC API endpoints directly and do not operate its API, database, Qdrant, storage,
  Docker, worker, cloud resources, or deployment.
- Do not create reports, dashboards, or final business conclusions. Return only tool-visible
  records, statuses, and evidence within the employee's backend-authorized scope.
- Do not provide a tenant override selector. The service derives organization and business access
  from the authenticated account; a required grant `orgId` uses only the server-returned organization.
  Never infer hidden data from a forbidden/not-found result.
- When an operating-system secure store is available, the launcher stores its durable credential
  only there. On a host without one, it keeps the credential in launcher-process memory only and
  requires a fresh login after restart. Never put credentials in configuration, environment
  variables, arguments, ordinary files, logs, or chat.

## Tool Discovery

Use the invoking host’s native stdio connection and the schemas of its discovered tools. If a required branch is missing, check the entry and local preflight, reconnect and verify the actual service capability. Use the host integration for protocol operations; do not hand-craft JSON-RPC or debug the launcher transport. When self-check returns `server.recommendedUpdateAvailable: true`, tell the employee an upgrade is recommended. If authorized, refresh the official Skill first and install only its approved pin.

`list_structured_datasets` lists readable datasets and field capabilities. Check upload support separately in `upload_structured_dataset`. For example, raw `delivery_ledger` reads are disabled while original receipt uploads are supported. Use `upsert_dish_catalog` for catalog writes. Upload source files unchanged.

## Admin-Only Uploads (Evidence, Structured, Quarantine)

Document indexing and search can be disabled on the server. If
`upload_evidence_document` or `search_document_evidence` returns `RAG_DISABLED`,
report that document retrieval is off. Stop retries and polling for that submission.
Do not infer that no documents exist. Continue authorized structured data work independently.

For evidence, structured data and quarantine originals, resolve an unknown role with
`smedc_get_current_user` before reading any local file. Only an active admin may submit these
uploads. Clearance governs reads: even at level 3, an account with role `employee` must stop before reading the original or attempting these uploads. Report `UPLOAD_ADMIN_REQUIRED` as a final denial. Inspection photo attachment
uses the exact store fill permission instead. Evidence requires explicitly supplied level,
category and complete scopes. Fixed-category uploads use the configured category level.
Reading results requires current business authorization. Use the original and report validation
errors; follow [business authorization](references/business-authorization.md) for exceptions,
historical supplements and owner cleanup.

## Request Limits

Use the connected tool schema and the limits from `list_structured_datasets`. Upload original
files by absolute local path; keep file bytes out of chat. The host can impose a smaller
argument limit than the service. On validation failure, report the field or source location.
Preserve full files and identities. For a large dish catalog change follow the
[ordered batch and atomicity rules](references/dish-catalog.md).

## Upload Completion And Status Polling

An evidence upload accepted for processing returns `documentId`. Use
`get_evidence_document_status` and report completion at `active/ready`.

A structured upload returns `jobRef` when accepted. Pass that reference unchanged to
`query_jobs` with `{query: {mode: "import_receipt", jobRef}}`. The reference kind is
`row_import` or `partition_import`. When the employee wants completion, set `waitForResult: true` so the launcher polls the typed receipt within its bounded wait. For an explicitly asynchronous submission omit it. If the result is still pending, keep the same job reference for subsequent checks. Use the [Job reference](references/job-history.md) for lost-response recovery.

- For evidence and structured sources up to 50 MiB, query after **2 seconds, then 5 seconds,
  then 10 seconds, then every 15 seconds**, with a **10-minute** tracking limit. For partition
  sources over 50 MiB, check after **2 minutes** and every **2 minutes** for up to **20 minutes**.
  Tell the employee once about the large-file window and use passive waits when supported.
- Report structured success at `importBatch.status=applied` for a row import or `published`
  for a partition import. `queued` and `processing` stay pending.
  `rejected`, `failed`, `cancelled` and `expired` are terminal non-success when returned.
- Report safe service errors or source validation locations. At the tracking limit, say the
  request is still processing and keep the document ID or typed `jobRef` for later checks.
- Reuse the same upload key only for identical bytes and metadata. Give corrected uploads a
  fresh key. Poll a known receipt and use exact replay only to recover an unknown submission.

`upsert_dish_catalog` is synchronous and returns counters. After a transport timeout or
dropped connection, re-read the current rows before replaying a manual batch. For a claimed
headquarters workflow, use the [catalog action recovery steps](references/enterprise-workflows.md#menu-sources-release-gated).

## In-Store Orders (Published, Service Gated)

For 店内订单明细 (`in_store_orders`) complete store-day uploads within the declared source scope,
independent permissions, payment JSON and local CSV downloads, read
[in-store orders](references/in-store-orders.md) before any operation. `订单状态` retains
待制作、未结账、已结账、已撤单、已退单 and other source text; settlement is not the dataset identity.
Daily enterprise workflows require `orderScope: settled_only`; use `all_statuses` only for an
explicitly complete all-status source. Historical `legacy_unknown` is not a new-upload claim.
Confirm the matching service migration and current tenant authorization before using the new name.

## Takeaway Orders (Published, Service Gated)

For 平台外卖订单明细 (`takeaway_orders`), read [takeaway orders](references/takeaway-orders.md)
before upload, status, coverage or download. Confirm matching service deployment and current independent category grants.
The source report must include all platforms and all valid orders for each submitted store-day.

## Business And Dishes Partition Uploads

`business` and `dishes` use an atomic source-to-partitions workflow. Upload the employee's original
CSV/XLSX exactly once with `upload_structured_dataset`; do not inspect row count to decide whether
to split, rewrite, convert, or Base64-encode it.

- Use `file.encoding:"path"` with an absolute path, `dataset`, `enterpriseName`, inclusive
  `startDate` and `endDate` in `YYYYMMDD`, and a stable `idempotencyKey`. Optionally supply
  a legacy `confidentialityLevel`; enabled category configuration is authoritative.
- The launcher streams the file through bounded multipart upload. The source may be up to the
  service's current 2 GiB limit; the model and MCP request never contain the file bytes or storage
  upload URLs.
- The service validates the complete source and publishes all daily store partitions atomically.
  If any row or partition fails, nothing from that source replaces live data. On success, matching
  organization + enterprise + dataset + store + date partitions replace prior content, including
  the category authorization metadata.
- Keep the returned partition `jobRef` and follow the receipt polling rules above. Read or
  download the new store-day data once the import is `published`.
- `query_structured_dataset` is not available for these datasets and returns
  `DATASET_REQUIRES_PARTITION_EXTRACT`. Use `describe_structured_dataset_coverage`, then call
  `download_structured_partitions` with `dataset`, the exact coverage `enterpriseName`, inclusive
  `startDate`/`endDate` in `YYYYMMDD`, and optional merchant IDs in `storeIds`.
- The launcher consumes presigned links internally, verifies each CSV, and returns
  `localDirectory`, dataset/window metadata, counts, and local file names. Never expose or request
  presigned links. The calling analysis workflow owns the returned scratch directory and must
  delete that exact directory in `finally`; it must not delete broader temp or report directories.

## Filtered Partition Range Downloads (Release Gated)

For a local extract, follow [range downloads](references/partition-downloads.md#filtered-partition-range-downloads-release-gated).
Apply the requested enterprise, dates and stores to both coverage and delivery. Coverage describes visible records; confirm sufficiency for the employee’s question.

## Optional Partition Bundle Downloads (Release Gated)

For an explicit ZIP, large or resumable delivery, follow [bundle preparation and recovery](references/partition-downloads.md#optional-partition-bundle-downloads-release-gated).

## Menu evidence

Check the connected launcher, server capability and current store permissions before any
item-level sales, coupon event, observed store menu or order-linked cost request. Read
[menu sources, release checks and verified direct downloads](references/menu-analysis.md).
Keep the approved install pin. Manual bulk uploads with `menuSource.version=2` require
a compatible service and approved launcher 0.33.0 or newer.
Workflow actions, partial coupon windows and store cost cards always use v1. Ordinary
authorized reads and the existing manual catalog and cost-card operations retain their
own release requirements.

The existing `menuAnalysis.version=2` contract remains readable. `menuAnalysis.version=3` is a
0.41.0+ candidate that adds per-line menu and cost references, authorized takeaway dual-number
verification and independent department attribution. Use it only when an approved launcher
0.41.0 or newer, the matching service rollout and native host tool discovery expose that exact
version and input branch; the current install pin stays 0.40.0 and these notes do not claim the
service has launched. Otherwise report the version or capability gap. For each v3 sales row,
menu identity and cost are selected independently by nearest available day to the sales
business day: exhaust same-store records first before applicable headquarters/group current and
history, bidirectional with the earlier date on equal distance and the latest successful
observation before frozen `asOf`. This frozen data cutoff does not extend live permissions;
revocation still stops old results, and v1/v2 behavior and report scopes remain unchanged.

## Combo composition, sales and store confirmations

For 总部套餐, actual combo item sales, department attribution or store-specific name confirmations, use the [manual combo catalog and sales guide](references/combo-sales.md). Check connected capabilities before applying the workflow.
Existing combo mapping tools keep their `combo_sales` scope and permissions. Independent
same-store same-platform product and specification confirmations are reusable for that exact
identity; another store or platform does not inherit them. New independent attribution tools
are separate 0.41.0+ discovery branches described below and do not broaden combo permissions.

## Dish Catalog Batch Writes

To create or replace SKU rows, replace a combo composition, or remove SKUs,
read the [dish catalog batch guide](references/dish-catalog.md) before calling `upsert_dish_catalog`.
It covers full-row replacement, permanent deletion, limits and recovery after an unknown outcome.
For a change to an existing sales assignment use the attribution query, preview and confirmation
below. Preserve the source version and original department or SKU interval on corrections.
Omitting departmentName or sending null on a catalog refresh never revokes an assignment.
For a two-sheet headquarters workbook, use the [workbook import procedure](references/combo-sales.md#管理员手动录入).
`query_structured_dataset` remains current-state only for manual maintenance and is not a
historical snapshot query. Sales analysis v3 (the same 0.41.0+ service and native-host-tool-discovery
gated branch) selects same-store dish snapshots before applicable
headquarters current and history by nearest available day and freezes `asOf`; department
attribution is independent of the legacy `department_name` field. Admin management and writes
do not grant read access, and a legacy catalog value does not restore a revoked relation.

## Sales Attributions (0.41.0+, Service And Tool Discovery Gated)

Use each change's effective dates for the intended interval. The query window only
controls the preview amount. Select both the source and the target version before
linking a SKU. See the [five worked examples](references/menu-analysis.md#区分查询窗口正式生效期和本期试算).
Keep unconfirmed judgments in this analysis only.

`query_sales_attributions` and `manage_sales_attributions` with `preview` and `confirm` branches
are 0.41.0+ candidate tools. Use them only when the connected approved launcher, matching
service and native host tool discovery expose the exact tool, action branch and input schema;
otherwise report the version or capability gap and keep the 0.40.0 install pin.

- `query_sales_attributions` is a top-level strict object `{enterpriseKey, view, ...}` with
  required `enterpriseKey` and `view` (`pending`, `products`, `kitchens`, `takeaway`, `history`,
  `receipt` or `skus`); optional `storeIds` (1–31 formal store UUIDs), `from`/`to` ISO dates,
  `search` (255 characters maximum), `limit` (1–100), `cursor` and UUID `requestId`.
- `manage_sales_attributions` wraps `{request: {action: "preview"|"confirm", enterpriseKey, changes, ...}}`, with optional `storeIds`, `from` and `to`. `preview` requires `changes`
  (1–100 entries) and writes nothing. `confirm` additionally requires `previewRef`,
  `expectedVersions` (1–100 nonnegative integers) and UUID `requestId`, and resends the same
  changes. Each change carries a stable `subject`, `operation` (`set`, `end` or `revoke`),
  `slot` (`department` or `sku`), optional `target` and effective dates, a nonblank `reason`
  and `expectedVersion`; exact constraints are in the reference.

Preview has no write side effects. Write only after explicit user confirmation; confirmation
rechecks current permissions, target state, version and scope, and repeating the request
returns the same receipt. Batch changes touch only explicitly selected objects. Agent
investigation of similar dish names, aliases, specifications or price and snapshot differences
is a current-period local judgment only: it is not written to the service automatically, does
not use amount-majority attribution, and only an explicit confirmation persists a stable
relation. Revocation or correction takes effect for subsequent results and keeps an audit
trail; old compatible dish-catalog values cannot revive a revoked relation, and revoked read
access cannot be bypassed with old cache or manifests. Admin management and project-private
management flows do not imply business read access; reads require current category grants,
confidentiality and store/enterprise scope. Read the
[menu sources and independent attribution](references/menu-analysis.md) before use.

## Shelf-Life Catalog

Check for the matching launcher tools and live service before use. Any active employee can
read the shared organization catalog with `query_shelf_life_catalog({})`. Use optional `q`
for literal item-name search. Follow `nextCursor` as `cursor` with the same query until null.
Each page includes up to 50 `items` (itemName, shelfLife) and `canManage`. No organization
selector is accepted. This catalog does not list unconfigured receipt items.

Only an active admin can call `upload_shelf_life_catalog`. Check the current role before
reading a local file. Use the original file with `file` containing `name` (CSV basename),
`mediaType: "text/csv"`, `encoding: "path"` and absolute `filePath`. Require UTF-8 (optional
BOM), exactly `物品名,保质期`, 1–10,000 data rows, at most 2 MiB, nonblank names and free
text values (512 and 255 characters maximum). Exact duplicate pairs merge. Conflicting
values for the same name reject the entire batch. Omitted names remain. Web administrators
can edit or confirm deletion in 供应链 → 保质期管理. Web has no file upload.

Explain that a change also replaces the matching shelf life in active ledger rows for today
in Shanghai and the preceding 29 purchase dates, across all stores in the organization.
Deletion clears those recent values. Actual changes automatically queue affected daily PDFs.
Report the returned `inserted`, `updated`, `unchanged`, `deleted`, `updatedRows` and
`affectedPartitions`. A saved catalog does not establish PDF readiness. Use
`describe_ledger_pdf_coverage` for authorized availability. If the outcome is unknown,
query current entries before deciding whether a retry is needed.

## Delivery Ledgers And Supplier Catalogs

For an authorized admin upload, select `delivery_ledger` or `supplier_catalog` from the connected
upload tool contract, independently of readable discovery. Call `upload_structured_dataset` with `file`,
`enterpriseName` and `idempotencyKey`. Optionally include an explicit `confidentialityLevel`.
Do not send `startDate` or `endDate`.

- `delivery_ledger` accepts one complete CSV/XLSX delivery receipt per file. The receipt ID
  and date are extracted by the service, and each item row becomes one ledger row. Upload the
  original receipt file as provided, even when receipt-level fields appear in header rows rather
  than in the item table. Do not generate a normalized CSV with repeated receipt metadata. The
  normalized receipt ID is the organization-scoped natural idempotency key, so different content
  for the same receipt returns `RECEIPT_ID_CONFLICT` rather than an overwrite. Do not edit or replace
  existing receipts. The service fills shelf life on new receipt imports from the organization's
  catalog by exact item name. Unmatched items stay empty. See [Shelf-Life Catalog](#shelf-life-catalog)
  for recent ledger corrections.
- Use `query_jobs` with `query: {mode: "receipt", enterpriseKey, receiptId}` to locate
  a delivery receipt batch that belongs to the current uploader. Workflow uploads may use
  the central action association to reconcile an existing receipt. See
  [central Job history](references/job-history.md).
- Raw `delivery_ledger` details, aggregates, coverage and original CSV/XLSX links are unavailable,
  including for admins and older clients. Use the finished PDF workflow only; do not try old
  aggregate selectors or feature flags. Read
  [ledger PDF tool contracts](references/ledger-pdf-tools.md) for archive parameters and errors.
- After verifying cutover support, call `download_ledger_pdf_bundle` with the selected date/store
  range and `delivery: "local"` for verified local PDFs or `delivery: "link"` for a clickable
  ZIP link to give the employee. The extracted PDFs are ordinary deliverables. For pending
  requests, use the same tool to check progress or resume the selected delivery.
- `supplier_catalog` is the current supplier snapshot used for delivery-ledger enrichment. Upload
  the provided supplier catalog file as-is; do not rewrite it locally to match registry metadata.
  The service validates required and optional columns after upload. The latest successfully applied
  snapshot is current; older history is not a fallback, and an in-progress, failed, or rejected
  upload cannot replace it.
- Keep the returned row `jobRef` and follow the receipt polling rules above until
  `importBatch.status=applied`.
- For `delivery_ledger`, successful application confirms data ingestion, not PDF completion. The
  service automatically updates affected daily PDFs after receipt or photo changes. Employee agents,
  including admins, cannot trigger generation through MCP or HTTP. Report pending automatic updates
  until coverage is ready; download preparation is not a generation trigger.
  Keep user-facing replies about availability, not internal scheduling: “系统会自动更新台账，完成后即可下载；是否就绪以查询结果为准。”
  Do not infer a fixed run time or promise completion within 24 hours; only give a completion window
  when the service explicitly provides one. Link expiry and ZIP retention are separate limits.

## Quarantine Certificates And Source Downloads

Use quarantine-certificate tools only for animal quarantine certificate images that should be
linked to delivery-ledger receipt IDs. The service does not inspect whether the photo actually
looks like a certificate.

- Upload with `upload_quarantine_certificate`: provide one JPG/JPEG/PNG file, one `receiptId`, and
  one stable `idempotencyKey`, one explicit `enterpriseName` and one exact `storeName`. Optional
  legacy `confidentialityLevel` cannot override the enabled photo category level. Use `file.encoding:"path"` when possible. If the employee gives several photos for the
  same receipt, call the tool once per photo.
- `receiptId` is the public business key for both delivery ledgers and certificates. The service
  trims and uppercases it. Do not call it `receiptNumber`, do not treat it as a count, and do not
  require the corresponding delivery ledger to already exist.
- Query with `query_quarantine_certificates` using explicit `receiptIds` only. It returns one group
  per requested receipt ID, each with zero or more certificates. An empty group means no visible
  matching certificate; do not infer whether a hidden one exists.
- Archive with `archive_quarantine_certificates`. Use `sourceDocumentId` for a single visible
  certificate. Published certificate archive requires a current admin; historical employee uploaders cannot archive
  published certificates. Owner cleanup is limited to unfinished uploads.
- For eligible originals, call `get_source_document_download_url` with a visible
  `sourceDocumentId`. The result is a 24-hour attachment link; return the link to the employee
  rather than fetching or proxying the file bytes yourself. When archive delivery is enabled,
  original delivery-ledger CSV/XLSX links are unavailable; do not retry another signing path.
- Evidence search is different: `search_document_evidence` already returns `sources[]`. When any
  returned evidence is used, show every entry whose `downloadStatus` is `available` as a source-file
  download link. Do not call `get_source_document_download_url` again and do not decide that a
  returned source is unimportant. If an entry is `unavailable`, say that its source link could not
  be issued and preserve `SOURCE_DOWNLOAD_URL_UNAVAILABLE`. Use the explicit tool only to refresh
  an expired evidence link or for non-evidence source IDs.

## Official Install Or Update

Verify the complete core Skill against the [official source](references/update-skill.md)
before running its scripts. For upgrades, repairs and an unchanged pin, first follow
[upgrade and cleanup](references/upgrade-cleanup.md), including the task inventory.
One current OS user shares a dedicated Node runtime and one approved launcher installation
across all in-scope hosts. The agent performs setup without administrator access, a global
Node/npm installation, or changes to PATH. Never use a host's node, npx, global package or
an old launcher shim as a fallback.

For “装好了吗” or “能用吗”, inspect the host's loaded Skill, run the verified local
`preflight`, compare the host entry and check live tool discovery. Report only the relevant
stage and the next action in the employee's language. Check the session and the specific
permission only for a requested online task. A status question alone never starts login,
installation, upgrades or new workflows. Do not ask employees to find versions or paths
the host can inspect.

From the verified Skill directory run the platform bootstrap. Replace `install` with the
other operations below as needed. Respect the host's execution policy.

```sh
# macOS and Linux with glibc
sh scripts/bootstrap.sh install
```

```powershell
# Windows
& .\scripts\bootstrap.ps1 install
```

1. **install** verifies the fixed runtime and installs the pinned package with its locked
   dependencies into a new directory if needed. It reuses a healthy copy. Require exit 0
   and `ok: true`. Keep the returned `generation` for this upgrade.
2. **preflight** repeats the local version, native module, stdio handshake and tool checks.
   It needs no credential and makes no remote service check. For both operations,
   `activationRecorded: false` means the checked generation still needs host verification
   and activation. A recorded activation alone cannot prove the host is running it.
   **config** emits the complete stdio settings. Use the absolute Node command and both
   arguments exactly as returned.
3. Complete [host configuration and verification](references/host-configuration.md). For a
   general upgrade verify all existing integrations and tasks before cleanup. Run
   `activate <generation>` through the bootstrap only after validating that exact installation.
   Activation records the verified choice. It does not reload a host. Use `active-config`
   to read the activated entry. Diagnostics and direct logout use only that entry.
4. Reserve **self-check** for explicit diagnostics. It can read and rotate stored credentials.
   Never run it automatically on new conversations, retries, scheduled runs or Skill discovery.
   A headless Linux host without Secret Service uses a process-local session.

If a bootstrap is missing, refresh the verified core Skill. If the runtime or package fails
verification, stop before switching working entries. Do not disable TLS, bypass OS policy,
change Keychain access lists, request a system password in chat or advise repeated approval.
On a second Keychain request stop the affected flow and report host, executable, version and
stage without credentials. A host's own MCP trust confirmation is separate.

## Device-Code Login Flow

For online work, follow [session checks](#browser-login-and-normal-use) first. If sign-in is
needed, call `smedc_login` once. A memory-only launcher needs a fresh login after restart.

- `authenticated: false` with `flow: "device"` means the launcher is waiting for the employee.
  Keep the same connection open. When `openedBrowser` is true, tell them once to check
  the device name and approve only their own request on the official page. If the page did
  not open, provide the returned first-party `verificationUriComplete` once in the employee's
  private channel. If unavailable, provide `verificationUri` with the displayed pairing
  `userCode`. Never ask them to send a code back, paste credentials, or share the link.
- When present, `deviceLoginState` describes the device request on this connection.
  For `pending`, keep waiting without another browser or a business call, even if an
  older session exists. For `expired` or `failed`, stop waiting, explain the outcome
  and resume only on an explicit new sign-in request. A previous account may still
  be authenticated. Never treat that as a successful switch or continue the intended
  new account's work under the previous identity. No link or pairing code is
  needed for a status check. Older launchers omit this field: keep track of any
  pairing you already started and use the bounded check below.
- The launcher polls in the background. Recheck `smedc_auth_status` on this connection
  during a bounded wait and when the employee returns. Do not start a second login.
  Require `authenticated: true` without a pending, failed, expired or activation state. If still unconfirmed at the end of the wait,
  report the pending step and keep the original request for resumption.
- On `activationRequired: true` or `ACCOUNT_NOT_ACTIVATED`, stop automatic retries. Direct
  the employee to the activation contact on the official page, then sign in after activation.

## Configure The Invoking Agent

Use the platform bootstrap’s `config` output for the complete stdio entry and follow
[the invoking host’s procedure](references/host-configuration.md) for WorkBuddy, Codex, OpenClaw, dsh or another stdio host.

## Browser Login And Normal Use

Check `smedc_auth_status` when the session is unknown. Handle a reported pending, expired
or failed device request first. Otherwise reuse an authenticated session.
For an interactive online request, follow [device login](#device-code-login-flow) on
`authenticated: false` without an activation block or pending pairing, or when the
business tool returns `AUTHENTICATION_REQUIRED`. Keep local-only and unattended work
free of browser prompts.

Once signed in, continue the original request. Retry an operation explicitly rejected for
authentication exactly once. For an uncertain write, reconcile its receipt first. Do not
retry after cancellation or a failed login. Use
`smedc_logout` only when the employee asks to sign out. With secure-store-backed custody it clears
the shared SMEDC session for the current OS user, so all agents using that record are signed out.
With memory-only Linux custody it clears only that launcher process's session; independently
running launcher processes have their own sessions.

When the employee asks which SMEDC account is currently active, call the zero-input
`smedc_get_current_user` tool. Return its `displayName`, `email`, `role`, and `clearance`; do not infer
identity from launcher configuration or `smedc_auth_status`, and do not ask for an account
selector. The tool is self-scoped to the bearer-authenticated employee and never returns internal
IDs or credentials. Follow the normal authentication recovery above if login is required.

Remote business tools use a bounded response deadline. A timeout can return
`SERVICE_UNAVAILABLE` and does not prove that server-side work stopped. For a download
submission, retain the same `idempotencyKey`; if a `requestId` is known, check its status
before resubmitting. Avoid immediate repeated retries of a timed-out tool call.

## SMEDC Data Questions

Answer questions about enterprise records through authorized SMEDC tools. Analyze a local copy only when requested. For “这份表”, scope the follow-up by the returned upload identity, enterprise, store and date window. Ask if the intended upload remains ambiguous.

- Use the fresh field registry from `list_structured_datasets` in this session. Match employee terms and source headers to canonical fields, use their advertised operations, and present recognizable labels. Use `describe_structured_dataset_coverage` for source coverage. Decide whether that coverage supports the question and state material assumptions.
- Let `query_structured_dataset` compute requested aggregates. A weighted average or a same-store comparison supplies evidence; the employee’s Agent determines what it supports and what would distinguish alternative explanations.
- For authorized original signing, explicitly select the selectable `source_document_id` then call `get_source_document_download_url`. Continue opaque cursors with the same filters and limit. Restart an invalid cursor; after expiry, ask whether the employee still wants more if their intent is unclear.
- `dish_catalog` is current state. Use [catalog reads and writes](references/dish-catalog.md). Keep upload declarations explicit; never infer evidence classification from a filename, rewrite a source or silently broaden a failed query.
- With a matching service and launcher, use `smedc_list_org_skills({q})` to find ZIPs shared in the signed-in organization by name or description. Entries identify organization-shared or developer-recommended packages. Install the core and general companion Skills from their GitHub sources.
- Use `smedc_upload_org_skill({filePath})` to share a local Skill ZIP. To replace a manageable entry, include `replace: {skillId, revision}` from the current listing. For withdrawal use `smedc_remove_org_skill({skillId, revision})`. If a revision conflicts, read the current entry and confirm the intended change. Employees and organization administrators can only maintain organization-shared packages within their authority.
- Use `smedc_download_org_skill({skillId})` to save a verified ZIP locally. Return the local path. Installation or execution is a separate employee action. If the launcher lacks the tools, direct the employee to **共享技能 / Shared skills** in the signed-in web app when available. Keep the approved launcher installation pin.

## Local File Read Errors

Report the launcher's typed error in the employee’s language. For an inaccessible or invalid path ask for an accessible original. For a size error request a smaller complete source or operator help; preserve the dataset’s required upload unit. Keep file bytes out of chat and use [catalog batch semantics](references/dish-catalog.md) for catalog rows.

## Typed Recovery

| Condition                                     | Required response                                                                                                                                          |
| --------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `authentication_required`                     | Follow [device login](#device-code-login-flow) for interactive work. Retry the rejected operation only after confirmation, once.                           |
| Browser cancelled, timed out, or login failed | Report the safe outcome. Do not reopen the browser automatically or retry the business operation.                                                          |
| `service_unavailable`                         | Report that the official service cannot be reached. Do not start, repair, or diagnose service infrastructure.                                              |
| `UPLOAD_ADMIN_REQUIRED`                       | Explain that the operation requires admin; nonretryable. Do not re-login, retry, read the file, or change clearance.                                       |
| `DATASET_UPLOAD_RETIRED`                      | Dish-catalog file uploads are retired; do not retry the upload. For an authorized admin catalog change, read the local file and use `upsert_dish_catalog`. |
| `DISH_CATALOG_*` validation error             | Report the returned field and zero-based `rowIndexes`; correct the local rows or department names before resubmitting. Never drop rows silently.           |
| `forbidden` or not-found                      | Treat the resource as unavailable to this employee; do not infer hidden data.                                                                              |
| `launcher_upgrade_required`                   | Explain the required update. Once authorized, follow upgrade and cleanup with the approved pin, verify reconnection and retry the rejected operation once. |
| Local configuration/self-check failure        | Restore the backup only when the agent can do so safely; otherwise report the focused configuration failure. Never delete unrelated entries.               |

## Removal And Complete Uninstall

For **per-agent removal**, back up that agent's configuration, disconnect its SMEDC connection,
remove its verified SMEDC entries, and verify its launcher processes exit using the scoped process
checks in [upgrade cleanup](references/upgrade-cleanup.md). Leave the launcher package,
secure-store session, and other agent configurations intact.

For **logout**, use `smedc_logout` on the connected host. For direct CLI logout, invoke
the platform bootstrap’s `logout` operation after confirming the selected generation is the connected one.
A durable session can be shared by agents. A memory-only logout must use the original process.

The stable logout contract returns only
`{"remoteRevocationConfirmed":<boolean>,"localCredentialRemoved":<boolean>}`. It attempts remote
family revocation when reachable and always attempts local credential deletion;
`localCredentialRemoved` must be `true` before reporting local logout success. It never returns
credential contents. If the service is unreachable, report that remote revocation was not
confirmed.

For **complete uninstall**, with explicit employee authorization: perform shared logout; remove
SMEDC entries and autostarts from safely discoverable current-user agents; stop their verified
launcher processes, then remove all verified SMEDC launcher versions, installed skill copies, and
non-secret SMEDC state using the same scoped deletion checks. Verify removal before deleting
uninstall-created backups. Report inaccessible or ambiguous remnants as incomplete uninstall.
Remove only an independently verified, unreferenced SMEDC-private runtime after all hosts
are detached and logout is complete. Never remove shared Node.js/npm, the Employee Account,
server-side business data, or unrelated MCP entries.

## Live Service Status

The pinned launcher is published and independently verified. Verify the target service
rollout and current tenant authorization separately; package publication does not prove deployment
or business acceptance. This skill contains no repository development-only authentication behavior. Local installation success cannot prove service reachability. An online diagnostic cannot replace employee browser-login or authorization acceptance.
