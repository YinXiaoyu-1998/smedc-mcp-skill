# 门店人事、排班与本人打卡

门店人事工具和员工目录中的打卡身份操作需要 0.39.0 或更新的官方 launcher 及匹配的服务。先核对宿主工具发现里的操作分支，再读当前企业、本人身份及门店范围。工具或分支不可用时，说明版本缺口。安装与升级使用核心 Skill 已核验的 pin。

## 查当前范围

`query_workforce` 和 `manage_workforce` 都接收 `{ "request": { "action": "...", ... } }`。

- 用 `query_workforce {request:{action:"context"}}` 查看当前业务企业、可管理的正式门店和各企业的本人身份。人事管理读写共用门店授权，即使当前账号是管理员，也需有该店授权。本人自助使用有效本人绑定。
- 管理操作传已确认的 `enterpriseKey`、门店 UUID 和选定的营业日。日视图的 `day` 用 `YYYY-MM-DD`，月视图的 `month` 用 `YYYY-MM`。查询今天时优先采用该店返回的 `businessDate`，凌晨可能仍属于前一天。切换业务企业或门店后重新查询版本和对象。
- 门店名单直接取 `schedule.employees`。只有行政账号授权、打卡机器人配置及打卡身份管理需要各自的管理员资格。要修改门店营业日规则，另走[门店资料](store-profiles.md)的授权与操作。

## 员工本人打卡

只有员工明确要求现在打卡时，调用以下操作。每次新请求生成并保留一致的 `requestId`，字符限英文字母、数字、点、下划线、冒号、连字符，最长 128 字符。多人事企业有本人绑定时先核对本次企业。

```json
{
  "request": {
    "action": "punch",
    "enterpriseKey": "demo-enterprise",
    "requestId": "punch-20261227-example-1"
  }
}
```

操作者来自当前登录账号，实际打卡时刻由服务端记录。请求只有以上三项。本人打卡应由员工当下发起，定时任务和提醒只提示员工。成功后返回门店、原始时刻、营业日与状态。按上海时间报告原始时刻。无排班、公休和归日待核也可能已成功记下原卡，按返回状态向员工说明。

结果未知时，用 `query_workforce {request:{action:"mine",enterpriseKey,day}}` 查本人当日记录。需要重放时使用同一个 `requestId`，保留原始时刻，避免多记一笔。当天无可用身份时，指引员工联系能维护本人档案的管理员。本人可在 `mine` 读已发布班段、打卡和补卡申请。补卡用 `request_correction`，以最新缺口及版本为依据。

## 门店管理

以下操作使用同一店的人事门店授权。所有写入都按明确意图执行。班表发布、补卡决定、权限替换或机器人改动前，核对选中的对象、版本与影响。冲突或结果未知时先回读。

| 目标                                         | 工具及操作                                                                                                                                                                                                                                                                   |
| -------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 查当店名单、营业窗口、草稿、发布版和本店模板 | `query_workforce` 的 `schedule`，传 `enterpriseKey`、`storeId`、`day`。有历史版需要时按返回的 `revisions` 加 `revision`。                                                                                                                                                    |
| 保存或复制草稿                               | `manage_workforce` 的 `save_draft`，传选中店日和该日当前 `expectedVersion`，以及完整 `shifts`。复用模板或复制同店其他日期前，按目标营业窗口和当日名单核对每个班段。                                                                                                          |
| 发布或重发                                   | `publish`，传店日、当前草稿 `expectedVersion` 和当日 `window.version` 作为 `windowVersion`，原样传回 `null`。                                                                                                                                                                |
| 保存本店模板                                 | `save_template`，传店、模板 `name` 和 `shifts`。                                                                                                                                                                                                                             |
| 核对当日考勤                                 | `query_workforce` 的 `attendance`，传店日。用原卡和班段边界说明缺卡、迟到、早退及待核原因。                                                                                                                                                                                  |
| 核对原卡                                     | `review_punch`，传店日、`punchId`、当日 `expectedVersion`、核对 `reason` 和 `review`。`review.kind` 为 `exclude`、`reset` 或 `assign`，关联班段边界时还需 `minute`、`edge`。                                                                                                 |
| 员工申请补卡或店长代录                       | `request_correction`，传 `enterpriseKey`、`day`、缺失的 `minute` 和 `edge`（`start` 或 `end`）、拟补时刻 `proposedAt`、`reason` 和考勤 `expectedVersion`。代录另传 `forEmployee: {employeeUid,storeId}`。                                                                    |
| 查询及审批                                   | `query_workforce` 的 `approvals`，传店、`month` 和 `view`（`pending`、`processed`、`submitted` 或 `all`）。`decide_correction` 传店、申请 `id`、当前 `evidenceVersion` 和 `decision`（`approved` 或 `rejected`）。驳回传 `comment`。对本人申请或已变化的证据按服务返回处理。 |
| 查月度出勤表                                 | `query_workforce` 的 `month`，传店和月份。下钻用 `attendance` 的对应营业日。分别报告计划工时、已核实工时和待核日，保留 `verifiedMinutes: null` 的未核实状态。                                                                                                                |

`shifts` 每项为 `{employeeUid,rest,segments:[{start,end}]}`。班段的 `start`、`end` 以及缺口的 `minute` 都是从营业日上海时间 00:00 起算的分钟。次日 02:00 为 `1560`。时段按实际先后展示，过午夜的钟点标“次日”。公休用 `rest: true, segments: []`。补卡的 `proposedAt` 使用完整 UTC ISO 8601 时刻。

## 管理配置

- 管理员可用 `query_workforce` 的 `access` 按 `enterpriseKey`、`userAccountId` 读取门店候选、当前选店和 `version`。`manage_workforce` 的 `set_access` 使用同一账号、企业、`expectedVersion` 与完整 `storeIds`，空列表撤销该企业的人事门店授权。
- `robot` 按 `enterpriseKey` 读取当前打卡机器人和配置版本。管理员核对 Web「管理设置 → 第三方接入」中的已接入机器人，再用 `set_robot` 传 `robotId` 与当前 `expectedVersion`。显式传 `robotId: null` 关闭打卡机器人。更换或关闭后旧身份与旧码失效。
- 员工打卡身份沿用[员工档案工具](employee-directory.md)。普通人事管理授权覆盖本店排班与考勤。打卡身份需有效管理员及该档案编辑资格。
