# SMEDC MCP Skill

Official installation and MCP usage guidance for employee-owned agents accessing SMEDC
(Small and Medium Enterprises Data Center). [SKILL.md](skills/smedc-mcp/SKILL.md) pins the verified launcher package. [中文说明](README.zh.md).

Ask your agent “Is SMEDC ready on this computer?” It checks the installation, current
connection and loaded tools without signing in or upgrading. If an online task needs
sign-in, verify the device on the official page and return to the same conversation.

## Scope And Documentation

The Skill covers official launcher installation, browser login, authorization-safe uploads/queries
and typed recovery. Employees enter passwords only in the official browser page; agents never
handle passwords, tokens or authorization codes. This repository does not operate service
infrastructure or execute business reports.

| Topic | Maintained entrypoint |
| --- | --- |
| Installation, client configuration, login and MCP tools | [Core Skill](skills/smedc-mcp/SKILL.md) |
| Skill replacement | [Update procedure](skills/smedc-mcp/references/update-skill.md) |
| Launcher upgrade and cleanup | [Upgrade procedure](skills/smedc-mcp/references/upgrade-cleanup.md) |
| Enterprise onboarding | [Admin UI entry](skills/smedc-mcp/references/tenant-onboarding.md) |
| Permissions and controlled management | [Business authorization](skills/smedc-mcp/references/business-authorization.md) |
| Employee and department lookup | [Employee and business directories](skills/smedc-mcp/references/employee-directory.md) |
| Store workforce, attendance, labor efficiency and optional LeCai source | [Workforce and attendance](skills/smedc-mcp/references/workforce.md) |
| Incomplete employee records and identity issues | [Employee and business directories](skills/smedc-mcp/references/employee-directory.md#incomplete-records-and-identity-issues) |
| SKU updates, departments and deletions | [Dish catalog batch writes](skills/smedc-mcp/references/dish-catalog.md) |
| Headquarters workbooks, combo sales and store mappings | [Combo catalog and sales](skills/smedc-mcp/references/combo-sales.md) |
| Menu sources, permissions and verified order-level evidence | [Menu evidence and access requirements](skills/smedc-mcp/references/menu-analysis.md) |
| Upload status, recovery and Job history | [Import receipts and Job history](skills/smedc-mcp/references/job-history.md) |
| Configure or recover the three optional scheduled workflows | [Enterprise workflows](skills/smedc-mcp/references/enterprise-workflows.md) |
| Fill an inspection sheet or maintain a template | [Inspection questionnaires](skills/smedc-mcp/SKILL.md#inspection-questionnaires) |
| Cost-card directory and local CSV analysis | [Cost cards](skills/smedc-mcp/references/cost-cards.md) |
| Complete in-store snapshots within declared scope | [In-store orders](skills/smedc-mcp/references/in-store-orders.md) |
| Complete takeaway snapshots across all platforms | [Takeaway orders](skills/smedc-mcp/references/takeaway-orders.md) |
| Platform review facts and identity | [Store reviews](skills/smedc-mcp/references/store-reviews.md) |
| Service-generated daily PDF archives | [Ledger tools](skills/smedc-mcp/references/ledger-pdf-tools.md) |
| DeepSeek Harness client configuration | [dsh wiring](skills/smedc-mcp/references/dsh-compat.md) |

Package publication, service deployment, tenant activation and client acceptance are separate.
Current service evidence belongs to the [service repository's readiness record](https://github.com/YinXiaoyu-1998/SME_DATA_CENTER/blob/main/docs/implementation/staging-readiness.md).
Do not maintain another live-version snapshot here or infer business access from package installation.

## Install The Skill

Retrieve [this repository](https://github.com/YinXiaoyu-1998/smedc-mcp-skill) and install only
`skills/smedc-mcp/`, using the [complete-directory replacement procedure](skills/smedc-mcp/references/update-skill.md).

| Platform | Canonical target |
| --- | --- |
| macOS/Linux | `~/.agents/skills/smedc-mcp` |
| Windows | `%USERPROFILE%\.agents\skills\smedc-mcp` |

Preserve local customizations and unrelated Skills. Keep recovery copies outside discovery roots;
do not overlay directories or leave `.bak` Skills there. Verify contents and the host's loaded copy;
a pending reload means activation is incomplete.

## Update The Skill

Ask the agent: “Update the smedc-mcp-skill skill.” Both `smedc-mcp` and `smedc-mcp-skill`
resolve to the latest default-branch `skills/smedc-mcp/` revision from
[YinXiaoyu-1998/smedc-mcp-skill](https://github.com/YinXiaoyu-1998/smedc-mcp-skill).
The [update procedure](skills/smedc-mcp/references/update-skill.md) owns retrieval, backup,
replacement, verification and cleanup. Report source commit, installation path and reload status.
“Update only the smedc-mcp Skill” refreshes its files and preserves the launcher and login session. “Upgrade SMEDC” verifies the core Skill, aligns existing integrations to its exact pin, refreshes all official companion Skills already installed on this computer, and updates and verifies existing official scheduled workflows, including paused tasks.

## Official Launcher

The core Skill installs a verified, dedicated Node and a locked launcher for the current user.
No global Node/npm is required. The local stdio entry `smedc` uses the dedicated Node path,
the absolute launcher JS entry followed by `serve`, and `SMEDC_BASE_URL=https://api.smedatacenter.xyz`. Platform paths, exact commands,
self-check and host setup live in [Official Install Or Update](skills/smedc-mcp/SKILL.md#official-install-or-update).
macOS, Windows and Linux are supported; hosts without a secure store use memory-only sessions.
An upgrade follows the [complete upgrade procedure](skills/smedc-mcp/references/upgrade-cleanup.md);
self-check alone does not prove the host has reconnected to the new launcher.

## Optional Companions

[smedc-companion-skills](https://github.com/YinXiaoyu-1998/smedc-companion-skills) maintains
企业全景驾驶舱 (`smedc-business-analysis`), delivery ledger (`smedc-delivery-ledger`) and independent Meituan workflows. Install only
requested companions. A core Skill-only refresh leaves companions in place. The [general upgrade procedure](skills/smedc-mcp/references/upgrade-cleanup.md) refreshes installed companions and updates existing tasks. Companions
use this core Skill's approved launcher pin while owning their business workflows.

The optional `lecai` attendance source for the existing daily workflow uses the
[`smedc-download-lecai-attendance`](https://github.com/YinXiaoyu-1998/smedc-companion-skills/tree/main/skills/smedc-download-lecai-attendance)
companion for local downloads and validation, together with `smedc-workflows` workflow package
1.4.0 or a later compatible release. Launcher 0.40.0 is a candidate, not the approved pin. Confirm
the approved Skill pin, matching service capability and current host tool discovery before use.

For [local menu analysis](skills/smedc-mcp/references/menu-analysis.md#本地菜单分析), use
`smedc-restaurant-pos-cleaning` for data preparation and optional Excel delivery. For one offline
HTML report, pair it with the requested companion.

- `smedc-menu-profit-diagnosis-sop` reviews menu profitability.
- `smedc-yishuai-jiujiang-design` compares core dishes and supporting products.
- `smedc-menu-sku-slimming` reviews candidates for SKU reduction.
- `smedc-menu-quarterly-refresh` plans quarterly menu changes.

Verify availability in the official companion repository and the host's loaded copies.
Explicitly selected POS attachments can be processed locally. Order-linked SMEDC downloads
remain subject to the approved launcher release, matching service and current authorization.

## Maintenance

The complete `skills/smedc-mcp/` tree must match
[the service repository's copy](https://github.com/YinXiaoyu-1998/SME_DATA_CENTER/tree/main/skills/smedc-mcp)
byte-for-byte, including host-specific references. Change both in coordinated PRs. A Skill revision
is its Git commit, not a new launcher release. Documentation-only changes do not bump the launcher.

```bash
python3 -m unittest discover -s tests -v
```
