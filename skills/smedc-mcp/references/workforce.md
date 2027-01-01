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
- 在支持独立归属的服务上，按营业日取门店例外、外卖映射和标准部门关系。仅未接管的目录行沿用原归属，撤销后不得用旧目录值补回。按营业日核对菜品编码和规格，无法在授权范围内确认时标为待归属，保留在整店合计中。请核对菜品库的读取权限、匹配情况和部门信息。乐才的部门建议仅用于补全员工档案。
- 每个店日只采用一种工时来源，不把 `lecai` 与 `native` 相加，也不在所选来源缺失时改用另一方。`plannedSeconds` 是计划工时，不能代替 `seconds`。`seconds`、可定位区间、`unassignedSeconds`、`unlocatedSeconds`、`unassignedSales` 与 `sales`、`orders` 分别解释；`null` 表示未知或不可计算，不能当零，零分母也不产生 0 人效。不要用平均比率倒推合计、均摊缺卡或做完整排名；沿用返回的 `version`、`warnings` 和覆盖说明可比性。
- 查询前、提交前以及把结果交付给员工或写入报告前，都要复核当前权限。人效使用**当前门店人事授权与所需销售类别授权的交集**（intersection）；管理员身份不隐含数据读取权。无权门店不得进入查询、合计、警告或差额。撤权或出现旧游标后，重新读取并丢弃旧结果，也不从其他权限推断无权内容。
- 本查询只返回授权汇总，不提供个人考勤明细。外部考勤、乐才和人效计算不得伪造、回写或修改原生班表、原生打卡或审批。**原生本人打卡隔离**：员工的 `punch`、`mine` 和补卡仍使用原本人绑定及原审批关系；外部身份匹配不改变登录账号、企微配对、本人打卡或审批。

<a id="labor-evidence-traces"></a>

### 人效版本 2 与贡献下探（0.41.0+，服务和工具发现门控）

旧请求继续保留：不传 `version` 的 `labor_efficiency` 保留 0.40.0 起的响应字段。新版服务对兼容查询和新版查询使用相同的生效归属。旧环境必须注明版本，不跨版本直接比较。在能力齐备时，专项、周报、月报均显式选择版本 2。以下为 0.41.0+ 候选契约，只有官方 launcher 0.41.0 或更新兼容版、匹配的服务能力（matching service）和宿主原生工具发现（native host tool discovery）都确认所需 action、版本与输入分支后才可使用；缺少时报告版本或能力缺口，保留安装 pin 0.40.0，不改 pin、不绕过发现、不声称已上线。

新版合计及混合部门小计的 `rateBases.sales` 和 `rateBases.orders` 分别提供可配对的 `numerator`、`seconds`、`people`、纳入单元数 `units` 与未纳入数 `excludedUnits`。原始金额保留供对账。解释人效时使用对应指标的实际分子和工时，核实为零的营业时段保留工时，缺考勤不能补零。跨期只比较同一组实际可比的门店及餐段，单列样本变化。归属说明业务收入记在哪个部门，不能代替实际制作、接待或打包工作量。

计算人时配方毛利时，确认工具发现支持 `includeRecipeRefs`，在按部门的版本 2 汇总及每页贡献请求都传 `includeRecipeRefs: true`。用销售行的 `menuEvidence` 核对归属依据和版本、SPU、SKU、换算、`menuRef`、`costRef`，同时核对正式门店、营业日、原行和 `orderRef`。配方引用只取授权范围内的可用卡。缺失或冲突时先核查资料修订，保留可复算的销售和工时。仅查销售人效时省略此字段。

逐项读取 `metricCoverage.sales` 和 `metricCoverage.orders` 的 `state`、`reasons`、`unlocated`。同一档口的时刻差异只影响可能涉及的时段。跨桶未定位金额和单量不能逐桶相加，上一级范围应独立查询。只使用双方均有可比证据的指标和实际样本，文字、图表与驾驶舱沿用同一结论。旧回包无法确定时仅列已核小计，不据此推断涨跌。已知退菜即使缺 SKU 或单位也要保留负向收入，无法核定耗料时不将正向配方子集作为整档毛利或排名依据。

新版汇总在同一范围和权限下显式传 `version: 2`：

```json
{
  "request": {
    "action": "labor_efficiency",
    "version": 2,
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

- `version: 2` 响应在原有字段外返回 `resultRef` 和 `rows[].metricRef`。引用绑定本次企业、门店、日期、粒度、部门选择、计算版本、请求人和当时权限；固定结果版本与摘要，不把旧格式结果解释成新口径。后续补查、更换归属或来源版本变化后重新取汇总，不复用过期引用。

下探某个指标的直接贡献使用 `action: "labor_contributions"`，范围参数与本次汇总相同但不带 `version`，另带 `resultRef`、`metricRef`。首批省略 `cursor`，后续使用返回的 `nextCursor`。下例中的引用只示范格式，实际使用时必须原样传回本次汇总的引用。

```json
{
  "request": {
    "action": "labor_contributions",
    "enterpriseKey": "demo-enterprise",
    "storeIds": ["00000000-0000-4000-8000-000000000011"],
    "startDate": "2027-01-01",
    "endDate": "2027-01-03",
    "grain": "half_hour",
    "byDepartment": true,
    "departmentIds": ["00000000-0000-4000-8000-000000000021"],
    "resultRef": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "metricRef": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
  }
}
```

**调查部门归属（候选 0.42.0+）。** 仅在官方 launcher、服务和宿主原生工具发现都支持该分支时，对上面的部门明细请求增加 `includeAttributionEvidence: true`。保持 `byDepartment: true`，汇总请求不传此字段。换模式时从首页重取，后续各页保持相同选项。只查部门无需配方或成本权限。缺少该能力时沿用可用的普通明细或旧版汇总，明确哪些判断无法验证。

```json
{
  "request": {
    "action": "labor_contributions",
    "enterpriseKey": "demo-enterprise",
    "storeIds": ["00000000-0000-4000-8000-000000000011"],
    "startDate": "2027-01-01",
    "endDate": "2027-01-03",
    "grain": "half_hour",
    "byDepartment": true,
    "includeAttributionEvidence": true,
    "departmentIds": ["00000000-0000-4000-8000-000000000021"],
    "resultRef": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "metricRef": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
  }
}
```

- 先核对销售行的 `attributionEvidence.policyVersion`、`sourceIdentityRef` 和来源行。依照 `relationState`、`reasonCodes` 区分未配置、仅名称差异（`name_difference`）、硬冲突、排除、已撤销（`revoked`）和受限（`suppressed`）。仅按授权返回的 `menuRef`、`candidateRefs` 和 `candidates` 逐项核验。缺证时不推断被隐藏的部门。
- 对大额未解项主动查同店菜单、目录、同店同日已归属销售和反例。单靠相似名称或档口多数不足以改派。展示名差异需稳定商品身份和独立佐证。同码换品、规格冲突、撤销或受限不得从旧关系继承，独立有效的正式部门按服务原值保留。
- 分开核实 `orderState` 与部门线索。退款待核、单头不唯一或未完成时不补销售和单量。没有正工时则保留可核销售，停算对应比率。按同一原行只计一次，正式值与本期试算分别报告。部门判断不推导 SKU 或成本，分析不写回。只有用户另行确认长期关系后，才走正式维护流程。

- 必须先取得同范围、同权限、同计算版本的汇总引用，再按权分页领取该指标的贡献页。每页返回直接组成、完整合计、当前页小计、后续游标和受权叶子引用；首屏只展示必要的直接组成，完整合计取服务返回或按去重规则核平，不把分页小计相加冒充完整合计。再次翻页原样传回同一范围、`resultRef`、`metricRef` 及上页返回的游标，不跨指标、结果或范围复用游标。每页最多 500 行，同次人效仍受 31 日、93 店日限制；不得拆批规避授权或拼接不完整授权，跨批人日和订单无法去重时只列可证小计。
- **汇总读权与明细读权分开。** 汇总权限相同不代表可读个人贡献。只有确实拥有既有员工明细授权时才返回员工贡献；无权时终止在可读汇总，不用姓名、员工档案、排班或估算补造考勤，也不在 HTML、脚本、缓存、导出或工作簿隐藏页放入越权员工行。销售叶子和成本叶子各自核验本身类别权限，缺一项只影响依赖它的指标，不用无权侧数据推算。
- **按权分页与失效。** 服务把当前用户、范围、计算版本和权限绑定到引用；切换用户、伪造或跨范围引用、翻页前撤权、来源或归属版本变化都不能继续旧页。取每页前重新鉴权，撤权后立即停用旧游标并丢弃受影响缓存；资料变化时提示刷新对应指标，拒绝把不同版本混入同一结果。重算或改归属后返回新的可下探结果，旧摘要不能拼接新证据。
- 按 `hoursVisible` 判断能否显示人员贡献。为 false 时，`total.seconds` 可以核对整组工时，`subtotal.seconds` 为 null，明细中没有 `hours`。贡献页中的员工明细采用本报告员工代号、实际工作店日、当时部门、日结实际核算秒数或有效时段交集、来源版本和受权叶子引用；跨店支援按实际工作店一次计入，零工时不挤入其他日期。销售叶子保留门店、营业日、渠道、归属版本、来源摘要和原始行号，成本另查已授权的菜单 v3，用同店同日的销售原行引用关联单位换算、配方和同卡原料引用，明细与汇总取同一有效单元。日结与打卡推算不强行拼平。
- 报告和对话直接给判断、关键数字与行动，不逐行复述表格已有数字，不写模板化免责声明。每个业务数字（含合计、比率、图表与建议目标）都是入口，逐层点开到计算式、有效单元和受权原始记录后再返回原结论；实际值来自同一证据引用，层内用未舍入输入计算、展示时才舍入，不从已舍入比率倒推。没有明细权限的层级停在可读汇总。必要的事实缺口只在整份报告末尾一个默认折叠的「事实缺口」抽屉出现一次，不需要时省略；不在每张卡、指标或页脚重复。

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
