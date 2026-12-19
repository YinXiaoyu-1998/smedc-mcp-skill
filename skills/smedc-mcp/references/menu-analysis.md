# 菜单经营数据与逐单关联

**Launcher 0.32.0 已发布，支持菜单分区和逐单关联。** 按[核心 Skill 元数据](../SKILL.md)中的精确版本安装。使用前核对当前宿主已加载的版本、服务能力和实际授权。不要安装 npm latest 或绕过官方 launcher 请求服务。

## 本地菜单分析

企业智脑（SMEDC）核心技能负责受权取数和核对证据。[官方配套技能](https://github.com/YinXiaoyu-1998/smedc-companion-skills)在员工电脑上准备数据、计算并交付文件。只核对某笔订单、授权或覆盖时，直接返回可核实的结果，无需安装报告技能。

| 用户要做的事                                | 按名称调用的配套技能              | 单店交付物            |
| ------------------------------------------- | --------------------------------- | --------------------- |
| 整理 POS 附件、已有标准表或已授权的菜单资料 | `smedc-restaurant-pos-cleaning`   | 可复核的 Excel 工作簿 |
| 核对菜品、点菜、售价与毛利贡献              | `smedc-menu-profit-diagnosis-sop` | 菜单盈利结构诊断      |
| 比较核心菜与配套菜、核对点单联动            | `smedc-yishuai-jiujiang-design`   | 一帅九将产品结构设计  |
| 复核冗余、保护菜及精简候选                  | `smedc-menu-sku-slimming`         | 菜单 SKU 精简         |
| 规划季度上新、汰换和试菜                    | `smedc-menu-quarterly-refresh`    | 菜单季度上新调改      |

### 确认安装和输入

1. 先核对官方配套仓提供的版本和宿主实际加载的技能。只整理数据需要准备技能。生成报告需要准备技能和用户选择的一个报告技能。缺失时按[可选配套技能](../SKILL.md#optional-companion-skills)处理。获得安装授权后，从同一已验证提交安装对应的完整 `skills/<技能 ID>/` 目录，按各自说明核对 Python 3.11+、依赖及宿主重载。不要覆盖同名的其他来源技能。没有确认所需目录可用时，说明缺口。
2. 用户指定的 Excel 或 CSV 优先，只读取其指定范围。附件路线可独立在本地运行，不需要为此登录、上传或自动补查企业资料。已有可信标准表仅校验和投影。只有菜品汇总时不推算订单、人数或共现。若需在线取数，先按下文核验发布状态、权限和覆盖。任何路线均不隐含新建采集或定时任务。
3. 确认业务企业、正式门店与营业期间。多店分开准备，逐店交付。只集中询问本轮尚未明确且会影响判断的口径或目标。品牌定位、保护菜、已有帅与厨政判断只取本轮明确提供的信息，不用 `search_document_evidence` 查询背景，不套用其他工作流的配置，不写入长期记忆。只在用户明确授权的本次方案中使用假设并标明，不能作为其他门店或以后报告的默认值。

### 主动判断与补问

- Agent 主动分析销售、点单、角色与搭配，提出优先动作、备选与验证方法。用户明确指定的核心产品优先。未指定时根据本店实际判断，包括是否将酒饮选作核心产品。不得把单一企业的名单或品类去留推广到其他企业。餐具、包装只留对账。缺成本仍可分析销量、点击和搭配。
- 鼓励补充定位、客群、主料、餐段、可售与产能资料。只有授权、无法消歧的店期、跨期配方许可、真实经营目标、保护决定和审批等才需要用户或本次已有材料确认。集中问影响当前动作的必要缺项，其他部分继续。区分现任帅和本次指定帅，未指定时交专业技能择优推荐。
- 报告和交付摘要直接写经营判断、数字和行动。禁止防御式套话、自我否定和反复免责。来源、假设、覆盖和排除仅收在成品底部一张默认收起的「数据口径与排除范围」卡片。免责声明默认省略，必要时最多一句且只在卡片内。

### 本机交接

以下是配套技能的命令格式。由宿主按名称调用，在各自已核实的技能目录中执行。参数使用本次私有工作目录中的实际路径，输出使用新目录或新文件。方括号表示可选项，执行时去掉方括号。配置和回答格式见相应技能的 `SKILL.md`。

- 准备技能使用 `python3 scripts/prepare.py --config CONFIG.json --output NEW_DIR [--excel]`。单独整理时加 `--excel`，交付可跳转的工作簿和离线核对页。为报告准备时保留本次清单、单店 `facts.json` v1 与匹配的 `trace.json`。核对金额、规格和去重桌次时，从报告中的数字逐层查看授权原始记录。
- 所选报告技能使用 `python3 scripts/build_report.py --facts FACTS.json --output OUT.html [--answers ANSWERS.json]`。输入为该店本轮已核验的事实文件。没有回答文件时省略 `--answers`。只交付所选的一份离线 HTML。不要从另一个技能目录导入私有代码，也不向外发送资料。

新分析使用 `menuAnalysis.version=2`。把本轮经验证的 `authorizationScope` 和 `storeScope` 原样传入准备配置，核对 files 中的 sourceStoreName、mapping 和当前正式门店。模拟的两份快照须具有同一授权与门店标识。旧版 v1 缺稳定身份，仅限隔离的归档对照。领取关联包时 launcher 持内部短时票据逐份重新鉴权，下载结束前再核验；禁止转交票据或自行拼接下载地址。独立原件下载仍使用原短时链接。换身份或权限变更后重新核权取数。每次传答案都从本轮 facts 带入 enterprise、store、start、end、fingerprint，并保留同目录的 manifest.json。

### 换报告前复核

- 对 SMEDC 来源，重新调用 `smedc_get_current_user`、`get_my_permissions`，核对组织、账号、企业、门店、期间及各来源的当前完整授权。按需要复查可读数据集与覆盖。暂停、收权、账号变更或无法核验时停止使用受影响的缓存、旧清单和派生事实。可以继续处理当前仍获准的部分，不能用旧文件补回受限数据。
- 对照同一 `asOf`、口径版本、输入摘要及关联 `fingerprint`。原清单、权限卡和覆盖数量都不能独自证明版本未变。公开工具不能证实时，重新领取受影响的分区与关联文件并比对摘要。用户指定附件则复核文件摘要和本次选择。同源同版本且权限有效时复用已确认的事实。来源、范围或口径变化时重新准备受影响的部分。仅经营目标变化时复用事实，重做相应方案。
- 当期菜单或成本缺失时，保留可核实的订单和销售，成本覆盖列在文末。营业日开始后才观察到的门店卡不能自动回推历史。仅在用户明确选择「按当前配方模拟」后，才用 `download_structured_partitions` 分别直取同店、同一指定观测日的 `store_dish_catalog` 和 `store_cost_cards`，不带 `menuAnalysis`。两份清单须分别核验门店、版本和摘要，观测日期都应与准备配置的 `simulation.date` 一致。仅在本次已确认后设置 `simulation.confirmed` 为 `true`。单列模拟范围和观测日期。模拟不能证明历史实际毛利、当期在售或零销量。

## 开始前

1. 仅在官方发行、核心 Skill 批准兼容版本并完成授权升级后，重新连接宿主，核对已加载 launcher 与服务部署。查看本次需要的工具参数，例如下载的 `menuAnalysis`、上传的 `menuSource` 或总部工作簿的 `workflowAction`。缺少对应分支时说明版本缺口，保留现有功能与任务。
2. 通过 `get_my_permissions({})` 查看当前权限，再用 `list_structured_datasets({})` 核对可读数据集、来源列、规范字段和日期口径。门店级 `item_sales`、`coupon_redemptions`、`store_dish_catalog`、`store_cost_cards` 各自需要配置密级及授权。已有菜品销售或全部门店权限不会开通新类别。`coupon_redemptions_partial` 共用核销类别。店内订单另需 `in_store_orders` 权限。总部目录和成本卡各需对应业务企业的集团级 `dish_catalog` 和 `cost_cards` 授权。
3. 读取以服务当前授权为准。管理员和上传者也要满足密级、类别、业务企业、归属、门店及必需维度，不能拼接不完整的授权。普通员工读取不需要运行自动任务。对受限或不可用的来源只报告可见范围和可核实的缺口，不推断隐藏数据是否存在、数量、候选或差额。

## 受权读取

先确认业务企业、正式门店和营业日。以下均为合成示例。用服务返回的企业名和门店标识替换示例，组织由会话决定。

`describe_structured_dataset_coverage` — 先查品项覆盖，按需要对其他可读分区分别复查。

```json
{
  "dataset": "item_sales",
  "enterpriseName": "合成餐饮",
  "storeNameContains": ["合成一店"]
}
```

`storeNameContains` 是子串筛选。检查同名和相似店，下载时可再传覆盖中已核实的 `storeIds` 缩小范围。逐一核对实际返回的店日，不扩充原请求。目录和成本卡的现查结果沿用[当前目录](dish-catalog.md)和[成本卡](cost-cards.md)，不能证明历史时点的值。

`download_structured_partitions` — 在同一范围保留原始品项 CSV，并额外取得受权关联 JSONL。

```json
{
  "mode": "range",
  "delivery": "direct",
  "dataset": "item_sales",
  "enterpriseName": "合成餐饮",
  "storeNameContains": ["合成一店"],
  "startDate": "20261217",
  "endDate": "20261217",
  "menuAnalysis": { "version": 2, "asOf": "2026-12-18T06:00:00+08:00" }
}
```

- 仅直接下载 `item_sales` 可传 `menuAnalysis`。省略整个选项只取原分区。可选 `asOf` 是带时区的 ISO 时间，省略取服务当前时刻。它限制观测证据，不恢复旧分区、已删除的目录行或已归档的成本卡。查询当天新导出的门店菜单不能替代过去的观测。
- 关联请求最多 31 个门店日，起止日均计入，日期跨度也不能超过 31 天。按店或日期拆成互不重叠的范围，保持同一截止时刻并逐段复核。五类新分区只走 `direct`，不带 `comboAttribution`、`requestId`、`waitSeconds` 或下载幂等键。单独取核销按事件日，门店菜单与门店成本卡按观测日。
- 检查 MCP `isError` 和返回状态。核对 `localDirectory` 下 manifest.json、`files`、`partitionCount`、`totalRowCount`、每份字节数、SHA-256 和实际行数。逐文件读 `menuCoverage.datePolicy`、`complete` 与 `observedAt`，按上海时区解释。完整事件日优先于同日尾段，不能重复相加。缺少店日不当作零。
- 关联文件取返回的 `menuAnalysis.file`，launcher 已验证字节数和摘要。交给其他程序前再核对 `byteSize`、`checksumSha256`、`rowCount`（含清单在内的 JSONL 行数）、`schemaVersion: 2`、`rules: menu-relations.v2`、`fingerprint` 和 `asOf`。首条 `manifest` 的版本、规则、指纹、截止时刻、企业、门店、日期、时区与输入文件摘要须和本次请求及原分区一致。兼容新增字段，缺少必需字段或遇到不支持的版本、规则、哈希不符时停止使用相关结果。
- `MENU_RANGE_LIMIT` 时缩小范围。`MENU_SOURCE_CHANGED` 时重新核对权限、覆盖并领取。`MENU_INTEGRITY_ERROR` 时停止消费并报告。`MENU_COVERAGE_UNAVAILABLE`、`MENU_UNAVAILABLE` 或 `MENU_ACCESS_DENIED` 时分别检查来源、服务和当前权限。不把失败当成空数据。仅保留本次已获准的本地文件，按[分区下载](partition-downloads.md)处理共享引用和清理。权限变化后不得复用旧结果代替新的授权检查，已下载的副本需要在本地处理。

## 理解关联证据

按 JSONL 的 `kind` 区分记录。只返回本次请求有权读取的事实与状态，不代替用户作经营决策。

| 记录                        | 核对方式                                                                                                                                                                                                                       |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `coverage`、`eventCoverage` | 逐店逐营业日核对订单声明范围、菜单观测及不确定性、总部及成本状态。核销另看当日和次日的 complete、partial、unavailable，部分覆盖只到截止时刻之前。                                                                              |
| `item`                      | 以门店、营业日、`reference` 对照原始品项分区的摘要与原始行号。按文本订单号及明确店内范围核对 `orderStatus` 和 `order`。保留同秒、同单加菜、赠送与退菜，退菜专列和负数事件不重复扣减。非店内来源保留 outside_scope。            |
| `order`                     | 核对 `number`、`candidates`、原订单状态、人数、用餐方式、订单金额和菜品收入。每单只算一次。`difference` 为品项收入合计减订单菜品收入。多候选或无法比较时不得选第一行或用订单金额填平。                                         |
| `menu`、`dish_catalog`      | 结合门店双表和总部观测核对 SPU、规格及 SKU。保留未售行、套餐组成、部门原值和冲突。缺少充分可售依据时不能宣称零销量。占位规格仅在唯一且无冲突时归一。                                                                           |
| `cost_cards`                | 分开核对适用期、门店卡和通用卡、配方及加工份数。品项上的 `estimate` 和 `cards` 分列。`costStatus` 为 candidate 仍需核对口径。多配方不相加，invalid、conflict、review、period_uncertain 和 unavailable 均不得自动当作确定成本。 |
| `coupon`                    | 消费与撤销保持独立，按 `order`、`orderDate`、`reversed` 和 `effective` 核对归属。同单多券不能放大金额。跨午夜重号、找不到原消费或匹配歧义时保留未决，不按邻近时间猜测，不披露券码。                                            |
| `quality`                   | 逐店日核对 `itemRows`、订单数、匹配状态分布与来源摘要。订单、核销和配方各按自身粒度使用，不能与品项展开相乘。菜品销售和套餐销售汇总只用于对账。                                                                                |

核对 v2 的 zeroCoverage。只有 active 的完整数据集检查可作完整零日，尾段按截止时刻处理，冲突需复核。跨批以 eventId 去重核销，按同一截止核对消费、撤销和余额。清单包含必要前驱和后继观测，真正超限时先按门店再按日期拆分，统一 asOf。销售、菜单与配方产出单位分别检查，主料标志和制作时间用于核查原料和工时。

### 店内菜单分析的取舍

仅纳入店内销售的单品与套餐子菜。按营业日开始前可证实的门店快照、SPU、规格与唯一 SKU 关联，不跨店推断或用当前卡补写历史。外卖保留在原件中，分析时排除。各门店适用同一规则。

- 在 `coverage` 中检查 `storeCostSnapshot` 和 `storeCostObservedAt`。门店成本卡另按观测日直接下载 `store_cost_cards`，用 `storeCard.version` 对照 CSV 的 SHA-256，按 `sourceRow` 找首行，再按同一 SPU、SKU 取全部原料。卡内合计成本只除一次加工份数，不能按原料行求和。
- `item.exclusion` 为空时，优先取 `storeCard.unitCost`。另存集团配方 `cards` 和门店菜单预估 `estimate`。用 `alternativeStatus`、`alternativeConflict` 提示不同来源的差异。仅有其他来源的 candidate 不能替代门店卡。
- 无法唯一确认 SKU 或期间时排除对应销售。卡缺失、未配置、单份成本非正或成本期间不明时，不纳入毛利计算，不补零。按 `exclusion` 汇总原因、销售行数、份数与品项收入，在报告末尾折叠展示，并区分销量和毛利分母。

## 原件入库

仅在明确授权上传后，按[管理员前置检查](../SKILL.md#admin-only-uploads-evidence-structured-quarantine)确认当前有效管理员，再读本地原件。独立下载不隐含上传。使用对应的[配套采集入口](https://github.com/YinXiaoyu-1998/smedc-companion-skills)验证真实筛选、导出任务、门店、日期、明细行数和哈希，保留原件字节与前导零。自动任务另按[企业工作流](enterprise-workflows.md#menu-sources-release-gated)处理。

| 数据集                       | 采集入口                                    | 单份日期和 `menuSource.filters`                                                                                      |
| ---------------------------- | ------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| `item_sales`                 | `smedc-download-meituan-item-sales`         | 完整营业日，`all_items_sales_and_returns_unsplit`，全渠道、单品与套餐明细、销售与退菜，加料和餐盒不另拆              |
| `coupon_redemptions`         | `smedc-download-meituan-coupon-redemptions` | 完整核销自然日，`all_coupon_events`，收银门店、全平台、全部券型、消费与撤销                                          |
| `coupon_redemptions_partial` | 同一核销入口                                | 当日零点至 observedAt 之前，`all_coupon_events`，仅为临时覆盖                                                        |
| `store_cost_cards`           | `smedc-download-meituan-cost-cards`         | `all_store_cost_cards`，按门店逐一导出堂食菜品的 33 列原件，含未配置行。保留文件名「门店全名MMDD-成本卡导出.xlsx」。 |
| `store_dish_catalog`         | `smedc-download-meituan-store-dish-catalog` | 实际观测日，一店一份含菜品与套餐的双表，`all_store_dishes_and_combos`                                                |
| `dish_catalog`               | `smedc-download-meituan-dish-catalog`       | 集团双表走 `upsert_dish_catalog` 和 `workbookPath`，不走分区上传                                                     |
| `cost_cards`                 | `smedc-download-meituan-cost-cards`         | 完整集团原件走行导入，保留标准和例外配方，不传日期或 `menuSource`                                                    |

`upload_structured_dataset` — v1 合成示例，单一完整营业日的品项原件。

```json
{
  "dataset": "item_sales",
  "enterpriseName": "合成餐饮",
  "startDate": "20261217",
  "endDate": "20261217",
  "idempotencyKey": "example-items-20261217-a",
  "file": {
    "name": "item_sales.xlsx",
    "mediaType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "encoding": "path",
    "filePath": "/example/item_sales.xlsx"
  },
  "menuSource": {
    "version": 1,
    "storeNames": ["合成一店"],
    "rowCount": 5,
    "observedAt": "2026-12-18T06:00:00+08:00",
    "filters": "all_items_sales_and_returns_unsplit"
  }
}
```

五类新分区的 v1 上传仍只传单日原始 XLSX，起止日期相同，使用真实绝对路径和本次稳定幂等键。不传 `orderScope` 或 `confidentialityLevel`。声明实际有明细的来源店全名、全部工作表的正整数明细行数和上海时间（精确到秒，+08:00）。完整日必须早于观测日。当天尾段不能用零点作截止。如 observedAt 为 06:00:00，页面闭区间到 05:59:59。零条只记查询证据，不上传空表。店名不一致不可本地改表。`store_cost_cards`（门店成本卡）、`coupon_redemptions_partial`（核销临时段）和带 `workflowAction` 的工作流动作仍只用 v1。

提交前先核对既有覆盖与本次范围的差异，不擅自覆盖。保存返回的 `jobRef`，用 `query_jobs` 的 `import_receipt` 读回。分区以 `published`、集团成本卡以 `importBatch.status=applied` 为准。已受理、超时、单批成功均不能证明全量完成。按[导入回执与恢复](job-history.md)先查原动作及 Job，按原 `jobRef`／幂等键恢复，未决不重发。确认 `published` 后还须重新检查各类覆盖，并核对内容。

### 多店整月手动补采（候选 0.33.0，尚未发布）

候选 0.33.0 尚未发布，服务和新版 launcher 均须支持并获批后再用；当前 pin 仍为 0.32.0，不能使用 v2。仍用 `upload_structured_dataset`，不新增工具。手动 `menuSource.version=2` 的字段仍为 `storeNames`、`rowCount`、`observedAt`、`filters`（`rowCount` 为整份原件全部工作表的正整数明细总行数）；外层 `startDate`、`endDate` 使用 `YYYYMMDD`。

`upload_structured_dataset` — 多店整月品项原件，`menuSource.version=2`。

```json
{
  "dataset": "item_sales",
  "enterpriseName": "合成餐饮",
  "startDate": "20261101",
  "endDate": "20261130",
  "idempotencyKey": "example-items-202611-a",
  "file": {
    "name": "item_sales.xlsx",
    "mediaType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "encoding": "path",
    "filePath": "/example/item_sales.xlsx"
  },
  "menuSource": {
    "version": 2,
    "storeNames": ["合成一店", "合成二店"],
    "rowCount": 2400,
    "observedAt": "2026-12-02T08:00:00+08:00",
    "filters": "all_items_sales_and_returns_unsplit"
  }
}
```

- 多日 v2 只允许完整的 `item_sales`（按营业日）和完整的 `coupon_redemptions`（按核销/撤销自然日）。`startDate`、`endDate` 都须早于 `observedAt` 的上海日期；含首尾 1-31 天；最多 1000 店，且店数×天数不超过 10000。
- `store_dish_catalog` 的 v2 只允许同一个实际观测日，可多店；`startDate`、`endDate` 和 `observedAt` 的上海日期须相同。同一 SKU 跨店独立，不能跨店去重、合并或补齐。
- 多店 XLSX 保留原件，核验所有所选店和日期；来源缺店日单独复查，不能推断为零，也不能抹掉旧分区。
- 配套下载技能的 v2 evidence 顶层为 `menuSourceVersion: 2`，`expected`、`before`、`after`、`export.scope` 用 `startDate`、`endDate`（`YYYY-MM-DD`）代替 `date`。
