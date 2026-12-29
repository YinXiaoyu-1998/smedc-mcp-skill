# 门店人事、排班、人效与本人打卡

门店人事工具和员工目录中的打卡身份操作需要 0.39.0 或更新的官方 launcher 及匹配的服务。先核对宿主工具发现里的操作分支，再读当前企业、本人身份及门店范围。工具或分支不可用时，说明版本缺口。安装与升级使用核心 Skill 已核验的 pin。

## 查当前范围

`query_workforce` 和 `manage_workforce` 都接收 `{ "request": { "action": "...", ... } }`。

- 用 `query_workforce {request:{action:"context"}}` 查看当前业务企业、可管理的正式门店和各企业的本人身份。人事管理读写共用门店授权，即使当前账号是管理员，也需有该店授权。本人自助使用有效本人绑定。
- 管理操作传已确认的 `enterpriseKey`、门店 UUID 和选定的营业日。日视图的 `day` 用 `YYYY-MM-DD`，月视图的 `month` 用 `YYYY-MM`。查询今天时优先采用该店返回的 `businessDate`，凌晨可能仍属于前一天。切换业务企业或门店后重新查询版本和对象。
- 门店名单直接取 `schedule.employees`。只有账号授权、打卡机器人配置及打卡身份管理需要各自的管理员资格。要修改门店营业日规则，另走[门店资料](store-profiles.md)的授权与操作。

## 员工本人打卡

只有员工明确要求现在打卡时，调用以下操作。每次新请求生成并保留一致的 `requestId`，字符限英文字母、数字、点、下划线、冒号、连字符，最长 128 字符。在多个业务企业有本人绑定时先核对本次企业。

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
| 核对原卡                                     | `review_punch`，传店日、`punchId`、当日 `expectedVersion`、核对 `reason` 和 `review`。`review.kind` 可用 `acknowledge` 记录核对理由且不改工时、`exclude` 排除多余卡、`reset` 撤回核对或 `assign` 关联班段边界。关联时还需 `minute`、`edge`。                                 |
| 员工申请补卡或店长代录                       | `request_correction`，传 `enterpriseKey`、`day`、缺失的 `minute` 和 `edge`（`start` 或 `end`）、拟补时刻 `proposedAt`、`reason` 和考勤 `expectedVersion`。代录另传 `forEmployee: {employeeUid,storeId}`。                                                                    |
| 查询及审批                                   | `query_workforce` 的 `approvals`，传店、`month` 和 `view`（`pending`、`processed`、`submitted` 或 `all`）。`decide_correction` 传店、申请 `id`、当前 `evidenceVersion` 和 `decision`（`approved` 或 `rejected`）。驳回传 `comment`。对本人申请或已变化的证据按服务返回处理。 |
| 查月度出勤表                                 | `query_workforce` 的 `month`，传店和月份。下钻用 `attendance` 的对应营业日。分别报告计划工时、已核实工时和待核日，保留 `verifiedMinutes: null` 的未核实状态。                                                                                                                |

`shifts` 每项为 `{employeeUid,rest,segments:[{start,end}]}`。班段的 `start`、`end` 以及缺口的 `minute` 都是从营业日上海时间 00:00 起算的分钟。次日 02:00 为 `1560`。时段按实际先后展示，过午夜的钟点标“次日”。公休用 `rest: true, segments: []`。补卡的 `proposedAt` 使用完整 UTC ISO 8601 时刻。

## 管理配置

- 管理员可用 `query_workforce` 的 `access` 按 `enterpriseKey`、`userAccountId` 读取门店候选、当前选店和 `version`。`manage_workforce` 的 `set_access` 使用同一账号、企业、`expectedVersion` 与完整 `storeIds`，空列表撤销该企业的人事门店授权。
- `robot` 按 `enterpriseKey` 读取当前打卡机器人和配置版本。管理员核对 Web「管理设置 → 第三方接入」中的已接入机器人，再用 `set_robot` 传 `robotId` 与当前 `expectedVersion`。显式传 `robotId: null` 关闭打卡机器人。更换或关闭后旧身份与旧码失效。
- 员工打卡身份沿用[员工档案工具](employee-directory.md)。普通人事管理授权覆盖本店排班与考勤。打卡身份需有效管理员及该档案编辑资格。

## 乐才考勤来源与人效（0.40.0 起）

安装版本以核心技能元数据为准。只有官方 launcher 0.40.0 或更新兼容版、匹配的服务能力和宿主原生工具发现都确认所需的 action 与输入分支后，才可使用下列操作；未发现时说明版本或能力缺口，不改 pin、不自行升级，也不绕过工具发现。以下企业、门店、员工、标识和数值都是合成数据和合成样例。

<a id="labor-efficiency-query"></a>

### 人效查询 `labor_efficiency`

使用 `query_workforce` 的 `request`，例如：

```json
{
  "request": {
    "action": "labor_efficiency",
    "enterpriseKey": "demo-enterprise",
    "storeIds": ["00000000-0000-4000-8000-000000000011"],
    "startDate": "2027-01-01",
    "endDate": "2027-01-03",
    "grain": "half_hour",
    "byDepartment": true,
    "departmentIds": ["00000000-0000-4000-8000-000000000021"]
  }
}
```

- `storeIds` 只传当前已授权的正式门店 UUID。`startDate` 和 `endDate` 为包含端点的日期；`grain` 为 `day`、`half_hour`、`hour` 或 `meal`。`byDepartment` 控制是否按标准部门返回，`departmentIds` 可选地收窄部门。网页和员工 MCP 使用同一查询和结果口径。
- 响应包含 `action: "labor_efficiency"`、`rows`、`totals`、`nextCursor` 和 `warnings`。每次最多 31 天、93 个店日，逐页按同一条件传 `cursor`，不重复累加 `totals`。每行包含 `storeId`、`day`、`departmentId`、`departmentName`、`bucket`、`source`、`sales`、`orders`、`people`、`seconds`、`plannedSeconds`、`unassignedSeconds`、`unlocatedSeconds`、`unassignedSales`、`salesPerHour`、`ordersPerHour`、`salesPerPerson`、`ordersPerPerson`、`coverage`、`warnings` 和 `version`。`bucket` 为 `day` 或服务返回的时间标签；`source` 为 `lecai` 或 `native`；`coverage` 为 `complete`、`partial` 或 `unavailable`。
- `seconds` 和 `people` 全部未知时为 `null`。部分可核实时显示已知小计，`unknownPeople` 单列未知人数或人日。真实零按零显示。筛选部门时，`unassigned: true` 的待归属金额和工时另列，不加入选中部门合计。
- 菜品销售的部门归属只认企业智脑菜品库。按营业日核对菜品编码和规格，无法在授权范围内确认时标为待归属，保留在整店合计中。请核对菜品库的读取权限、匹配情况和部门信息。乐才的部门建议仅用于补全员工档案。
- 每个店日只采用一种工时来源，不把 `lecai` 与 `native` 相加，也不在所选来源缺失时改用另一方。`plannedSeconds` 是计划工时，不能代替 `seconds`。`seconds`、可定位区间、`unassignedSeconds`、`unlocatedSeconds`、`unassignedSales` 与 `sales`、`orders` 分别解释；`null` 表示未知或不可计算，不能当零，零分母也不产生 0 人效。不要用平均比率倒推合计、均摊缺卡或做完整排名；沿用返回的 `version`、`warnings` 和覆盖说明可比性。
- 查询前、提交前以及把结果交付给员工或写入报告前，都要复核当前权限。人效使用**当前门店人事授权与所需销售类别授权的交集**（intersection）；管理员身份不隐含数据读取权。无权门店不得进入查询、合计、警告或差额。撤权或出现旧游标后，重新读取并丢弃旧结果，也不从其他权限推断无权内容。
- 本查询只返回授权汇总，不提供个人考勤明细。外部考勤、乐才和人效计算不得伪造、回写或修改原生班表、原生打卡或审批。**原生本人打卡隔离**：员工的 `punch`、`mine` 和补卡仍使用原本人绑定及原审批关系；外部身份匹配不改变登录账号、企微配对、本人打卡或审批。

<a id="external-attendance-import"></a>

### 外部考勤导入（仅已认领工作流）

`manage_workforce` 的 `import_external_attendance` 只接受服务已认领并返回的当前工作流动作，不能用于手工上传、任意日期补采或员工本人打卡。先用 `get_workflow_status` 和冻结动作核对原 `workflowId`、`runId`、`actionId`、`installationId`、`assignmentEpoch`、`controlVersion`，并原样传入 `workflowAction`。不要构造、复用过期或扩大旧动作绑定；只有服务能力和宿主原生工具发现都露出该 action 及输入分支时才可用。

```json
{
  "request": {
    "action": "import_external_attendance",
    "enterpriseKey": "demo-enterprise",
    "workflowAction": {
      "workflowId": "wf-synthetic",
      "runId": "run-synthetic",
      "actionId": "action-synthetic",
      "installationId": "installation-synthetic",
      "assignmentEpoch": 1,
      "controlVersion": 1
    },
    "file": {
      "encoding": "path",
      "path": "/synthetic/normalized-attendance.json"
    }
  }
}
```

- `file.encoding` 为 `path`，`file.path` 指官方 launcher 可在指定电脑读取的规范化 JSON。不要上传原表、截图、登录信息、凭据或无关个人资料，也不要把员工姓名、工号或打卡明细写进日志、摘要和通知。
- 规范化 JSON 为 `{companyRef, observedAt, days:[{storeId, day, coverage:[{path, rows, zeroConfirmed?}], rows:[...]}]}`。`observedAt` 是带时区偏移的完整 ISO 时间。每行含 `externalId`、`name`、`path`、`actualSeconds`、`shifts`、`punches`，以及可选 `identityConflict`、`plannedSeconds`、`dueSeconds`、`status`、`locked`、`confirmed`、`attendancePath`、`employmentType`、`loan`、`homeStoreId`。`actualSeconds` 可为 `null`；`shifts` 与 `punches` 的 `start`、`end` 是带时区的完整 ISO 日期时间或 `null`。保留空端点和跨夜事实，不要发送裸 HH:mm 或改写日期。
- 工作流包 1.4.1 起配套服务能力 1.3.1 或更新兼容版。普通日结的 `path` 保留所属部门全路径，`attendancePath` 必须是已核实的考勤部门全路径，按后者确定工作门店及节点覆盖。跨店时 `day.storeId` 为工作店，`homeStoreId` 为档案店，双方同日同批提交。普通跨店行不标为小时借调。考勤部门缺失、简称不唯一或超出有效范围时保留受影响的店日待核。页面无收档字段时，非空、范围稳定且核验完整的日结可以入库。保留锁定和员工确认状态，明确未收档的行不得提交。
- 行的 `path` 必须是已核实的来源路径。`loan: true` 的 `day.storeId` 是实际工作店，行的 `path` 是该工作店路径，且必须提供 `homeStoreId`；只有已核实、互不重叠的借调区间才提交。不能凭推测把同一段投入在两个店都写入。
- 每批只含同一日的一家或多家门店，借调两端一起提交。规范 JSON 最多 16 MiB、1,000 店、每店 20,000 行。launcher 自动按每块最多 768 KiB、100 店、每店 1,000 行传输，服务核齐所有分块后一次生效。不要手工拆开关联组。逐个来源根节点填写 `coverage`，行数含日结和借调。仅当该节点该日独立核实已经收档且普通日结明确零行，才允许 `zeroConfirmed: true`。部分导出、缺日、未知或未确认都不算已完成的零，也不能清空已有数据。
- 已认领的动作身份是 `{kind: "attendance", companyRef, storeNames, window: {startDate, endDate}, sourceHash}`。`sourceHash` 是规范化 JSON 文件字节（不含结尾换行）的 SHA-256，每次运行按原轮冻结内容计算；不要另算或改写旧动作的摘要。`window` 的起止日期必须是冻结的 `snapshot.lecaiWindow` 中的同一天。
- 成功响应为 `{action: "import_external_attendance", receiptId, created, linked, pending, days: [{storeId, day, version, changed, rows}]}`。成功提交会自动确认对应的服务工作流动作，不需要再用 `record_workflow_action` 另记确认。响应丢失或结果不明时，用原 `workflowId` 和 `runId` 调 `get_workflow_status` 查动作索引，用 `record_workflow_action` 的 `get` 回读服务回执并核对原绑定；先查后重试。相同内容不增量累加，晚到的旧批次不能覆盖新版本。
- 来源配置与七日窗口见[每日任务的乐才来源](enterprise-workflows.md#optional-lecai-attendance-source)。本地下载、字段和验证由 `smedc-download-lecai-attendance` 配套技能负责，工作流包为 1.4.0 或后续兼容版本。
