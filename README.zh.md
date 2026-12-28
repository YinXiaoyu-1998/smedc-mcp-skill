# 企业智脑 MCP Skill

面向员工自有智能体的企业智脑（SMEDC）安装与 MCP 使用指导。
已验证的安装包版本见核心 Skill 元数据。
当前安装权威入口为 [SKILL.md](skills/smedc-mcp/SKILL.md)。[English](README.md)。

想确认能否使用，直接问智能体“这台电脑上的企业智脑能用吗？”它会检查本机安装、当前连接和实际加载的工具。检查本身不会启动登录或升级。使用在线功能时，如需登录，只在官方页面核对设备并确认，回到原会话即可继续。

## 范围与文档

核心 Skill 负责官方 launcher 安装、浏览器登录、受权上传／查询和错误恢复。
员工只在官方浏览器页面输入密码，智能体不处理密码、token 或授权码。
本仓库不操作服务基础设施，也不执行业务报表。

| 主题 | 唯一维护入口 |
| --- | --- |
| 安装、客户端配置、登录与 MCP 工具 | [核心 Skill](skills/smedc-mcp/SKILL.md) |
| Skill 完整替换 | [更新流程](skills/smedc-mcp/references/update-skill.md) |
| Launcher 升级与清理 | [升级流程](skills/smedc-mcp/references/upgrade-cleanup.md) |
| 企业入驻 | [管理员 UI 入口](skills/smedc-mcp/references/tenant-onboarding.md) |
| 业务权限与受控管理 | [业务授权](skills/smedc-mcp/references/business-authorization.md) |
| 查询人员和部门 | [员工与业务目录](skills/smedc-mcp/references/employee-directory.md) |
| 门店排班、考勤、人效与可选乐才来源 | [门店人事与人效](skills/smedc-mcp/references/workforce.md) |
| 员工待补全、身份问题与纠错 | [员工与业务目录](skills/smedc-mcp/references/employee-directory.md#incomplete-records-and-identity-issues) |
| 按 SKU 更新菜品、归属部门或删除目录行 | [菜品目录批量维护](skills/smedc-mcp/references/dish-catalog.md) |
| 导入总部套餐、查询实际子菜销售与门店映射 | [套餐组成与销售](skills/smedc-mcp/references/combo-sales.md) |
| 菜单来源、逐单关联、权限与版本检查 | [菜单数据与逐单关联使用条件](skills/smedc-mcp/references/menu-analysis.md) |
| 确认上传结果、恢复中断操作与查询任务历史 | [导入回执与任务历史](skills/smedc-mcp/references/job-history.md) |
| 配置或恢复三项可选定时任务 | [企业工作流](skills/smedc-mcp/references/enterprise-workflows.md) |
| 填报巡检卷或维护模板 | [巡检工具与权限](skills/smedc-mcp/SKILL.md#inspection-questionnaires) |
| 成本卡目录与本地 CSV 分析 | [成本卡](skills/smedc-mcp/references/cost-cards.md) |
| 店内订单声明范围内的完整快照 | [店内订单指导](skills/smedc-mcp/references/in-store-orders.md) |
| 平台外卖全部平台的完整快照 | [外卖订单指导](skills/smedc-mcp/references/takeaway-orders.md) |
| 平台评价事实与身份 | [门店评价](skills/smedc-mcp/references/store-reviews.md) |
| 服务端每日 PDF 台账 | [台账工具](skills/smedc-mcp/references/ledger-pdf-tools.md) |
| DeepSeek Harness 配置 | [dsh 接入](skills/smedc-mcp/references/dsh-compat.md) |

包发布、服务部署、租户激活和客户端验收分别取证。
服务状态统一见[服务仓库的核验记录](https://github.com/YinXiaoyu-1998/SME_DATA_CENTER/blob/main/docs/implementation/staging-readiness.md)，
这里不复制另一份线上版本快照，也不以安装成功推断业务授权。

## 安装 Skill

获取[本仓库](https://github.com/YinXiaoyu-1998/smedc-mcp-skill)，仅安装 `skills/smedc-mcp/`，
遵循[完整目录替换流程](skills/smedc-mcp/references/update-skill.md)。

| 平台 | Canonical 目录 |
| --- | --- |
| macOS/Linux | `~/.agents/skills/smedc-mcp` |
| Windows | `%USERPROFILE%\.agents\skills\smedc-mcp` |

保留本地定制和无关 Skills；恢复副本放在发现目录之外，不覆盖合并，也不在发现目录留下 `.bak`。
确认文件及宿主实际加载的新副本，需要重载时不得宣称已生效。

## 更新 Skill 本体

对 agent 说：“帮我更新 smedc-mcp-skill 这个 skill。”两个名称 `smedc-mcp` 和 `smedc-mcp-skill`
均指向 [YinXiaoyu-1998/smedc-mcp-skill](https://github.com/YinXiaoyu-1998/smedc-mcp-skill)
默认分支的最新 `skills/smedc-mcp/`。获取、备份、替换、验证和清理遵循[更新流程](skills/smedc-mcp/references/update-skill.md)。
完成后报告来源 commit、安装路径和重载状态。只更新 Skill 保留 launcher 与登录会话；
仅刷新时也可以说“只更新 smedc-mcp 这个 Skill，不升级 launcher”。
“帮我升级一下 SMEDC”或“帮我升级一下企业智脑”会核验基础 Skill、按批准的 pin 更新已有连接，更新本机所有已安装的官方配套 Skill，并读回验证本机已有官方定时任务（含暂停任务）。旧版可先用英文名或 Skill ID。

## 正式 Launcher

核心 Skill 为当前用户安装经过校验的专属 Node 和固定版本的 Launcher，无需全局 Node 或 npm。
禁止安装 npm `latest` 或由 launcher 自更新。MCP entry 为 `smedc`，使用本地 stdio、
专属 Node 的绝对路径、Launcher JS 入口绝对路径与 `serve` 两个参数，以及 `SMEDC_BASE_URL=https://api.smedatacenter.xyz`。
平台路径、精确命令、自检和宿主配置统一见[安装流程](skills/smedc-mcp/SKILL.md#official-install-or-update)。
支持 macOS、Windows、Linux；没有安全存储时使用内存会话。
升级须完成[完整升级流程](skills/smedc-mcp/references/upgrade-cleanup.md)，单独自检不证明宿主已重连新版。

## 可选配套技能

[smedc-companion-skills](https://github.com/YinXiaoyu-1998/smedc-companion-skills)
维护企业全景驾驶舱（`smedc-business-analysis`）、配送台账（`smedc-delivery-ledger`）和独立美团工作流。
新配套技能由用户选择安装。仅刷新基础 Skill 时保留已安装的配套技能；通用升级按[升级规程](skills/smedc-mcp/references/upgrade-cleanup.md)刷新本机已安装的官方配套 Skill，并处理已有官方任务及所需依赖。
Companion 使用核心 Skill 批准的 launcher pin，并各自维护业务流程。

每日任务的可选 `lecai` 考勤来源使用配套技能 [`smedc-download-lecai-attendance`](https://github.com/YinXiaoyu-1998/smedc-companion-skills/tree/main/skills/smedc-download-lecai-attendance) 在本机下载和校验，并配合 `smedc-workflows` 工作流包 1.4.0 或后续兼容版本。官方 launcher 0.40.0 仍为候选，并非已批准的 pin；使用前确认已批准的 Skill pin、匹配的服务能力与当前宿主工具发现。

[本地菜单分析](skills/smedc-mcp/references/menu-analysis.md#本地菜单分析)按交付物选择。只要 Excel 时，使用菜单分析数据准备（`smedc-restaurant-pos-cleaning`）。需要报告时，配合以下任一技能生成一份本地离线 HTML。

- 菜单盈利结构诊断（`smedc-menu-profit-diagnosis-sop`）
- 一帅九将产品结构设计（`smedc-yishuai-jiujiang-design`）
- 菜单 SKU 精简（`smedc-menu-sku-slimming`）
- 菜单季度上新调改（`smedc-menu-quarterly-refresh`）

先核实所需入口已在官方配套仓提供且宿主已加载。用户指定的 POS 附件可在本地处理。通过企业智脑读取逐单关联仍需正式发行、批准安装和服务端授权。

## 维护

完整 `skills/smedc-mcp/` 必须与[服务仓库副本](https://github.com/YinXiaoyu-1998/SME_DATA_CENTER/tree/main/skills/smedc-mcp)
逐字节一致，包括宿主专用 reference；通过配套 PR 同步。Skill 修订以 Git commit 标识，
不等于 launcher 发布；纯文档修改不增加 launcher 版本。

```bash
python3 -m unittest discover -s tests -v
```
