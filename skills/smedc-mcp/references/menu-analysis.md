# 菜单经营数据与逐单关联

**Launcher 0.33.0 已发布，支持菜单分区和逐单关联。** 按[核心 Skill 元数据](../SKILL.md)中的精确版本安装。使用前核对当前宿主已加载的版本、服务能力和实际授权。不要安装 npm latest 或绕过官方 launcher 请求服务。

`menuAnalysis.version=3`、最近可用日选择、独立部门归属及 `query_sales_attributions` / `manage_sales_attributions` 是 0.41.0+ 候选说明：只有已批准的官方 launcher 0.41.0 或更新兼容版、匹配服务部署和宿主原生工具发现都露出对应版本、工具、操作分支与输入 schema 时才可使用；否则按版本或能力缺口处理，保留 0.40.0 安装 pin，不声称已上线。旧版 v1、v2 的既有说明和旧报告范围继续按原版本解释。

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
- 报告和交付摘要直接写经营判断、关键数字和行动，不逐行复述表格中已有的数字，不写防御式套话、自我否定或模板化免责声明。需要交代的事实缺口、来源、假设、覆盖和排除只在整份成品末尾一个默认折叠（默认收起）的「事实缺口」抽屉（可含「数据口径与排除范围」）出现一次；不需要时省略，不在每张卡、指标或页脚重复。每个业务数字都是可点的入口：正文、图表、汇总、比较和建议目标共用同一计算项引用并逐层下探到授权原始行；层内用未舍入输入复算，只在展示时舍入，不用已舍入比率倒推分子，支持返回原结论并保留门店、日期、部门、渠道等范围。没有明细权限时停在可读汇总，不在 HTML、脚本、缓存或工作簿隐藏页夹带越权记录。

### 本机交接

以下是配套技能的命令格式。由宿主按名称调用，在各自已核实的技能目录中执行。参数使用本次私有工作目录中的实际路径，输出使用新目录或新文件。方括号表示可选项，执行时去掉方括号。配置和回答格式见相应技能的 `SKILL.md`。

- 准备技能使用 `python3 scripts/prepare.py --config CONFIG.json --output NEW_DIR [--excel]`。单独整理时加 `--excel`，交付可跳转的工作簿和离线核对页。为报告准备时保留本次清单、单店 `facts.json` v1 与匹配的 `trace.json`。核对金额、规格和去重桌次时，从报告中的数字逐层查看授权原始记录。
- 所选报告技能使用 `python3 scripts/build_report.py --facts FACTS.json --output OUT.html [--answers ANSWERS.json]`。输入为该店本轮已核验的事实文件。没有回答文件时省略 `--answers`。只交付所选的一份离线 HTML。不要从另一个技能目录导入私有代码，也不向外发送资料。

已发现并支持 v3 的环境使用 `menuAnalysis.version=3`；此前已发布的兼容环境使用 `menuAnalysis.version=2`。把本轮经验证的 `authorizationScope` 和 `storeScope` 原样传入准备配置，核对 files 中的 sourceStoreName、mapping 和当前正式门店。模拟的两份快照须具有同一授权与门店标识。旧版 v1 缺稳定身份，仅限隔离的归档对照。领取关联包时 launcher 持内部短时票据逐份重新鉴权，下载结束前再核验；禁止转交票据或自行拼接下载地址。独立原件下载仍使用原短时链接。换身份或权限变更后重新核权取数。每次传答案都从本轮 facts 带入 enterprise、store、start、end、fingerprint，并保留同目录的 manifest.json。

### 换报告前复核

- 对 SMEDC 来源，重新调用 `smedc_get_current_user`、`get_my_permissions`，核对组织、账号、企业、门店、期间及各来源的当前完整授权。按需要复查可读数据集与覆盖。暂停、收权、账号变更或无法核验时停止使用受影响的缓存、旧清单和派生事实。可以继续处理当前仍获准的部分，不能用旧文件补回受限数据。
- 对照同一 `asOf`、口径版本、输入摘要及关联 `fingerprint`。原清单、权限卡和覆盖数量都不能独自证明版本未变。公开工具不能证实时，重新领取受影响的分区与关联文件并比对摘要。用户指定附件则复核文件摘要和本次选择。同源同版本且权限有效时复用已确认的事实。来源、范围或口径变化时重新准备受影响的部分。仅经营目标变化时复用事实，重做相应方案。
- 当期菜单或成本缺失时，保留可核实的订单和销售，成本覆盖只汇总到文末单个事实缺口抽屉。旧版 v1/v2 中营业日开始后才观察到的门店卡不能自动回推历史；v3 起按下文最近可用日规则在取数截止时刻内选择并注明前后距离。仅在用户明确选择「按当前配方模拟」后，才用 `download_structured_partitions` 分别直取同店、同一指定观测日的 `store_dish_catalog` 和 `store_cost_cards`，不带 `menuAnalysis`。两份清单须分别核验门店、版本和摘要，观测日期都应与准备配置的 `simulation.date` 一致。仅在本次已确认后设置 `simulation.confirmed` 为 `true`。单列模拟范围和观测日期。模拟不能证明历史实际毛利、当期在售或零销量。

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

`download_structured_partitions` — `menuAnalysis.version=3` 逐行引用，0.41.0+ 服务和工具发现门控。

```json
{
  "mode": "range",
  "delivery": "direct",
  "dataset": "item_sales",
  "enterpriseName": "合成餐饮",
  "storeNameContains": ["合成一店"],
  "startDate": "20261217",
  "endDate": "20261217",
  "menuAnalysis": { "version": 3, "asOf": "2026-12-18T06:00:00+08:00" }
}
```

- 仅直接下载 `item_sales` 可传 `menuAnalysis`。省略整个选项只取原分区。可选 `asOf` 是带时区的 ISO 时间，省略取服务当前时刻。它限制观测证据，不恢复旧分区、已删除的目录行或已归档的成本卡。v3 可选到晚于销售日但在截止时间之内的最近观测，保留实际观测日。
- `version: 2` 是 0.33.0 起的兼容分支，旧 v1/v2 结果保持可读；`version: 3` 为 0.41.0+ 候选分支，仅在匹配服务与宿主工具发现确认后使用。请求版本号和交付文件版本号分别核验，不能把 v2 结果解释成 v3 新口径。
- 关联请求最多 31 个门店日，起止日均计入，日期跨度也不能超过 31 天。按店或日期拆成互不重叠的范围，保持同一截止时刻并逐段复核。五类新分区只走 `direct`，不带 `comboAttribution`、`requestId`、`waitSeconds` 或下载幂等键。单独取核销按事件日，门店菜单与门店成本卡按观测日。
- 检查 MCP `isError` 和返回状态。核对 `localDirectory` 下 manifest.json、`files`、`partitionCount`、`totalRowCount`、每份字节数、SHA-256 和实际行数。逐文件读 `menuCoverage.datePolicy`、`complete` 与 `observedAt`，按上海时区解释。完整事件日优先于同日尾段，不能重复相加。缺少店日不当作零。
- 关联文件取返回的 `menuAnalysis.file`，launcher 已验证字节数和摘要。v2 交给其他程序前再核对 `byteSize`、`checksumSha256`、`rowCount`（含清单在内的 JSONL 行数）、`schemaVersion: 2`、`rules: menu-relations.v2`、`fingerprint` 和 `asOf`。首条 `manifest` 的版本、规则、指纹、截止时刻、企业、门店、日期、时区与输入文件摘要须和本次请求及原分区一致。兼容新增字段，缺少必需字段或遇到不支持的版本、规则、哈希不符时停止使用相关结果。
- v3 关联文件同样核对 `byteSize`、`checksumSha256`、`rowCount`（含首条 manifest 的 JSONL 行数）、`fingerprint` 和 `asOf`，并核对 `schemaVersion: 3`、`rules: menu-relations.v3`。每份来源在清单只登记一次，明细逐行引用各自选中的菜单和成本（可来自不同层级、不同日期），并携带外卖单头核单结果、独立部门归属及关系版本。篡改行号、重复引用、遗漏行、跨店引用、过期清单必须拒绝；缺少必需字段、未知格式或不支持的版本/规则/哈希时停止使用相关结果。
- `MENU_RANGE_LIMIT` 时缩小范围。`MENU_SOURCE_CHANGED` 时重新核对权限、覆盖并领取。`MENU_INTEGRITY_ERROR` 时停止消费并报告。`MENU_COVERAGE_UNAVAILABLE`、`MENU_UNAVAILABLE` 或 `MENU_ACCESS_DENIED` 时分别检查来源、服务和当前权限。不把失败当成空数据。仅保留本次已获准的本地文件，按[分区下载](partition-downloads.md)处理共享引用和清理。权限变化后不得复用旧结果代替新的授权检查，已下载的副本需要在本地处理。

## 理解关联证据

v3 先按门店和营业日建立 `source.reference` 索引，逐行取 `item.menuRef`、`item.costRef`、`menuDelta`、`costDelta`、`orderMatch` 和 `attribution`。外卖单头见 `takeawayOrder`。不要用一个店日的第一份菜单或成本覆盖其他行。以下表格说明兼容格式。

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

核对 v2 与 v3 的 zeroCoverage。只有 active 的完整数据集检查可作完整零日，尾段按截止时刻处理，冲突需复核。跨批以 eventId 去重核销，按同一截止核对消费、撤销和余额。清单包含必要前驱和后继观测，真正超限时先按门店再按日期拆分，统一 asOf。销售、菜单与配方产出单位分别检查，主料标志和制作时间用于核查原料和工时。

### 最近可用日与取数时点（0.41.0+）

以下规则是 `menuAnalysis.version=3` 的唯一经营口径，无需用户选择日期算法或严格模式；只有服务和工具发现支持 v3 时生效。v2 及更早结果继续按原版本说明解释。

- 每条销售按实际销售门店和营业日分别选择菜品身份与成本，两者可命中不同层级、不同日期。先按同店，再按适用的总部/集团；同店 20 天前可用、总部昨天可用时仍先用同店。同层按北京时间自然日距离排：前后双向查找，距离相同选较早一天，同日多次观测取 `asOf` 之前最后一次成功观测；没有最长回看天数，也不因下一期价格或配方变化取消计算。最近一期没有该菜、卡未配置或金额无效时继续查同店其他期。
- 菜品先穷尽同企业同正式门店全部可读快照（含历史），命中即止；同店穷尽后才查有权读取的同企业总部历史与当前版本。成本先穷尽同店同 SPU、SKU 的可用门店卡，再查集团历史与当前中明确适用本店或可证实通用的卡；企业通用卡必须能证实适用于本店。早期未拆店的集团卡空门店字段不能直接当成企业通用，需核对原适用门店；不把他店专用卡给本店。当前记录与历史一起比较，当前记录取可证实的最后内容更新或成功发布日，成本卡取实际关联的导入批次；无可靠日期按同层最后候选并标明日期未知，不虚构今天或建档日。无同店来源权限时只能在独立获准的集团范围内使用集团资料，不能据此声称门店没有数据。
- 门店菜品、门店成本卡、门店菜单观测、总部目录及集团卡分别按现有类别独立授权；集团授权不能从全部门店读取权推导。归档、撤权、明确不适用、商品编码已被另一商品复用等不能靠旧版本翻回。相同时间不同有效候选不能消歧、同名不同规格、套餐与单品同名、同日多份不同配方无法确定适用时保留销售和待确认，不任选一条。总部同名或不同售价不推翻已明确匹配的门店 SKU；部门可独立匹配。
- 成本要求同一商品身份、有效配置、未被明确删除、加工份数大于零且含税合计成本大于零；单位配方成本 = 含税合计成本 ÷ 加工份数。同一张卡多行原料只计一次，整卡合计只除一次，不能按原料行求和。真实零成本须有明确业务依据，不能把未配置、零占位或预估成本当正式配方成本。销售与成本单位不同时必须有已确认换算，如“串”与“10 串装”；配方多选一时用适用门店、规格和已确定关系消歧。缺成本不阻断销售、部门和其他指标，继续计入销售并标无有效成本。
- **取数时点冻结。** `asOf` 限定这一次能看到的资料集合：只纳入截止时刻前已经存在且成功的观测/发布/导入，同一截止点重复取数结果稳定。截止后补采、新增更近快照、换卡、改归属或撤权不会改写已保存的冻结结果；新的一次取数使用新的 `asOf` 重新选择，已保存报告重开仍按当时资料解释。冻结只针对资料时点，不延长读取权限：每次查询、交付和翻页仍按当前授权重新核验，撤权后停止使用旧缓存和旧清单，不能以历史结果绕过当前权限。
- 关联证据逐行标明选中的来源层级（同店或总部/集团）、当前或历史、有效观测日、距营业日的有符号天数、选择原因、版本引用及必要单位换算，保留对当次原件的受权追溯。菜单与成本命中不同日期时按各自引用解释；只有实际存在且获准读取的叶子可进入报告。

使用邻近日期配方时说明估计依据和有符号的天数。若前后可用卡的差异可能影响菜单调整或排班建议，主动用两种已核配方复算，找出结论是否翻转。无需用户选择取数算法。同码异品或不同份量不能只凭编码套价。销售结构、退赠后的品项收入和理论配方毛利分别解释，退款不证明材料已退回。

### 外卖双号、独立归属与确认复用（0.41.0+）

仅在服务与宿主工具发现确认 `menuAnalysis.version=3` 及对应归属分支后使用以下规则；v2 旧报告的店内默认范围不变。

- **外卖双号核单。** v3 可在受权范围内补充外卖订单单头供核对，单头索引同时建立外卖订单号和收银订单号。外卖订单号唯一命中时优先；未命中再试收银订单号。两个号命中同一订单只算一次；指向不同订单、同键多单或候选不唯一时保留冲突，不选第一行、不填平、不双计。按组织、业务企业、正式门店、营业日、平台和订单号核对，并核验平台、订单状态、退款与销售符号；单头未核实不计有效单数，非零金额另列。同店不同平台同码、同平台不同单号、同码跨店均不得串单、串店或互相继承；下单时间不可靠只影响分时。外卖证据只有在本次明确范围并要求外卖分析时才纳入外卖指标，不得悄悄把外卖混进旧店内报告。
- **部门归属独立维护。** 部门结论来自独立的销售归属关系，不再把总部菜品库旧 `department_name` 字段当作正式关系。关系按组织、业务企业隔离，区分员工→部门、标准菜品→部门（企业默认）、门店商品→部门（门店覆盖）、外卖商品→部门（企业+门店+平台+原始商品编码+必要规格）、外卖商品→菜品（同身份到本店 SKU 或企业标准 SKU，必要时附已核实单位换算）、出品部门→标准部门默认。店名、展示名、菜名只是证据，不能单独做永久身份；平台编码不能直接当成企业标准编码。
- **一条销售只归属一次。** 优先级依次为：已确认的同店商品或该平台商品直接归属（显式门店例外优先，可明确“不参与部门产出”阻止默认规则再填入）；已能识别企业标准 SKU 时用独立维护的企业默认；已确认外卖商品关联先解析目标身份，再读该目标门店例外或企业默认，若只指向部门就停在部门，不虚构 SKU、成本或份数；已确认本店本渠道出品部门默认；以上都不命中保留待归属。同级同时命中不同目标保留待核，不按金额多数强行归属，不复制整笔销售到多个部门，也不自行按比例拆金额；套餐子菜只在已核实实际子项和拆分依据下归属，套餐头不重复计量。映射只决定部门，不决定配方份数。
- **同店同平台商品及规格确认可复用。** 同一组织、企业、正式门店、平台、原始商品编码和必要规格（如有可靠平台店铺或稳定变体标识再细分）一旦经管理员确认，在后续期间同身份自动复用；其他门店或平台同名商品不自动继承，若管理员明确批量选择则逐个保存各自稳定键。一个外卖商品可只确认部门、只关联菜品或两者都维护。同店多铺同码、名称或份量实质变化、编码复用、同码多规格或同名多部门时不得用旧规则扩大匹配，需按可靠标识细分或保留待核。餐盒、纯费用、差价和明确排除项先分类，不混入档口产出。
- **Agent 主动查证相似菜名仅限本期。** 本地 Agent 可主动交叉核对原菜名、关联菜名、别名、规格、单位、做法、配料、价差、前后快照和同店例外，先处理高影响疑点再查未命中并寻找反证；宣传前缀等名称差异只有在同店对照、规格和单位一致等证据支持时才能按同菜分析。存在大份、小份或儿童份时先判断规格与部门，再判断成本换算，不能只凭名称相近生成对应。查证结论、理由、反证和影响金额仅用于本期本地复算和解释，**不自动写入服务端或后台候选表**，也不把案例菜名、品牌词表或门店特例写进系统或通用规则；下期重新验证，不把未确认推断带成永久关系。未确认推断不得覆盖正式确认的例外、排除或归属，也不与正式关系重复计一次。
- **确认写入与撤权边界。** 预览不写入：`manage_sales_attributions` 的 `preview` 不产生关系或其他写入副作用，只有用户明确选择稳定对象、目标与适用范围并授权后才调用 `confirm` 写入。确认时服务重新核验当前权限、目标状态、关系版本和选择范围，过期预览须刷新，重复提交返回同一回执，批量修改只处理明确勾选对象，未选对象保持不变。读取者不能隐式写入；管理员管理权也不隐含业务读取权，写入和读取分别按当前类别授权、密级、企业/门店范围核验。撤销或更正通过受控操作保留审计并立即影响后续口径；旧菜品库兼容字段仍显示原值不代表独立关系仍有效，已撤销的关系不得从旧读路径复活。撤权后重新查询只读取当前允许内容，旧清单和缓存不能恢复隐藏数据；已发送报告不自动重发。
- **归属工具契约（0.41.0+，服务和工具发现门控）。** `query_sales_attributions` 是只读查询，顶层严格对象为 `{enterpriseKey, view, ...}`，不包在 `request` 内：`enterpriseKey` 必填；`view` 必填且为 `pending`、`products`、`kitchens`、`takeaway`、`history`、`receipt` 或 `skus`；可选 `storeIds`（1–31 个正式门店 UUID）、`from`/`to`（ISO 日期）、`search`（最多 255 字符）、`limit`（1–100）、`cursor`（最多 256 字符的不透明游标）和 `requestId`（UUID）。不接受任意字段、组织选择器或绕过授权。

`query_sales_attributions` 查询示例（0.41.0+，服务和工具发现门控；首次查询可省略 `cursor`）：

```json
{
  "enterpriseKey": "demo-enterprise",
  "view": "takeaway",
  "includeDetails": true,
  "storeIds": ["00000000-0000-4000-8000-000000000011"],
  "from": "2026-12-01",
  "to": "2026-12-31",
  "search": "卤蛋",
  "limit": 50
}
```

- `manage_sales_attributions` 接收 `{request:{action:"preview"或"confirm",enterpriseKey,changes,...}}`。`preview` 与 `confirm` 都必填 `enterpriseKey`、`changes`（1–100 项，仅稳定身份与用户选定目标，不用展示名当身份），可选 `storeIds`（1–31 个门店 UUID）、`from`/`to`。`confirm` 还必须带 `previewRef`（1–128 字符）、`expectedVersions`（1–100 个非负整数）和 UUID 形式的 `requestId`，并重传同一组变更；`preview` 不写入、不产生关系。
- 每个 `changes` 项按 `attributionChangeSchema`：`subject`、`operation`（`set`/`end`/`revoke`）、`slot`（`department`/`sku`）、可选 `target`、可选 `effectiveFrom`/`effectiveTo`、非空 `reason`（1–512 字符）和 `expectedVersion`。`subject` 的 `kind` 为 `standard`（source、code、sku、entryId）、`store`（source、storeId、code、channel=`店内销售`、可选 spec）、`takeaway`（source、storeId、code、channel=`美团外卖`/`京东秒送`/`淘宝闪购`、可选 spec、shopId、variantId）或 `kitchen`（source、storeId、code、channel=店内销售或外卖渠道）；`source` 当前契约为 `meituan`，商品编码为 1–255 字符且不得首尾空白或 `--`，ID 为 UUID。`target` 为 `department`（departmentId）、`excluded`（不参与产出）或 `sku`（scope=`store`/`enterprise`、sku、spu、可选 spec、entryId，以及可选换算 conversion `{numerator,denominator}`）；`set` 必须提供与 `slot` 同类的 target，`end`/`revoke` 不带 target 且 `end` 要 `effectiveFrom`、不得带 `effectiveTo`，`sku` slot 仅适用于 `takeaway` 主体，企业级 SKU 目标须带 `entryId` 且门店级不得带，起止日期须有效且 `from <= to`。无效字段或未知分支按校验错误处理，不重试原样请求。

对有原始销售的门店或外卖商品，设置关系时从当前查询逐条复制 `sourceVersion`，不得自行生成。先核对名称、规格、单位、直接及继承影响金额和各生效段。预览金额只反映所查范围内可能受影响的品项，不代表已核人效。来源变化时重查并对照原选择。

更正或撤销某段既有关系时按 slot 从 `departmentPeriods` 或 `skuPeriods` 选定修订并复制原 `version`、`effectiveFrom`、`effectiveTo` 到 `sourcePeriod`，版本锁仍传当前 `expectedVersion`。新日期写在对应的 `request.changes[i].effectiveFrom`、`request.changes[i].effectiveTo`，撤销时在该项带回原期间非空的起止日期。只从某日起终止用 `end`。只有明确要清掉全部期间时才使用 `clearAll:true`，不能把限期撤销转为全期清空。

新增门店映射时选择明确门店和有原始销售的日期范围，最多 31 店日。预览直接使用查询返回的对象与对应版本（部门用 `version`，商品关联用 `skuVersion`）。确认时原样带回范围、变更、`previewRef` 与 `expectedVersions`，沿用同一个请求号查询未知结果。

#### 区分查询窗口、正式生效期和本期试算

`request.from` 与 `request.to` 只限定影响金额的查询窗口。写入期间逐项指定，包含两端营业日。省略开始日代表没有下界，省略结束日代表没有上界。两者都省略会覆盖历史和未来，不能用查询窗口代替。仅做本期试算时保持在本地，不调用确认写入。

分析、估算或询问覆盖率都只读。先按[部门人效证据](workforce.md)调查，分列已确认、本期候选、待核及排除，按影响金额集中说明值得长期维护的商品和例外。不创建候选记录，不把本地判断传给 `confirm`。新会话重新取证。用户另行要求保存时，重查当前权限、来源、目标版本和原修订，只按选定的店、渠道、规格与生效期走下方流程，不把相似推断扩到其他店。保存后查回执并重取人效，剔除已生效的本地候选以免重复。

查商品或排期时使用 `includeDetails: true`。从 `departmentPeriods` 或 `skuPeriods` 选中相应修订，核对其 `segments` 的全部实际影响范围。修订版本和外层起止日用于 `sourcePeriod`，当前关系头版本用于 `expectedVersion`，两者可能不同。版本 0 为原目录默认，没有可撤的正式修订。仅从指定日期停止时用 end。清除全期只在明确授权且核对历史和未来影响后用 revoke 加 clearAll，不带 sourcePeriod 和日期。

下面五组是独立的合成示例，各含预览与确认。实际调用必须使用本次返回的身份和引用。用户确认前只做预览，确认时原样复用变更，凭同一 requestId 核查未知结果。修改任一选择须重新预览。

##### 仅十二月生效

已存在第 1 版全期默认。十一月底和次年一月保留原归属。

```json
{
  "request": {
    "action": "preview",
    "enterpriseKey": "demo-enterprise",
    "storeIds": ["00000000-0000-4000-8000-000000000011"],
    "from": "2026-12-01",
    "to": "2026-12-31",
    "changes": [
      {
        "subject": {
          "kind": "takeaway",
          "source": "meituan",
          "storeId": "00000000-0000-4000-8000-000000000011",
          "channel": "美团外卖",
          "code": "001",
          "spec": "标准份"
        },
        "operation": "set",
        "slot": "department",
        "sourceVersion": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "expectedVersion": 1,
        "target": {
          "kind": "department",
          "departmentId": "00000000-0000-4000-8000-000000000021"
        },
        "effectiveFrom": "2026-12-01",
        "effectiveTo": "2026-12-31",
        "reason": "仅十二月调整出品部门"
      }
    ]
  }
}
```

```json
{
  "request": {
    "action": "confirm",
    "enterpriseKey": "demo-enterprise",
    "storeIds": ["00000000-0000-4000-8000-000000000011"],
    "from": "2026-12-01",
    "to": "2026-12-31",
    "changes": [
      {
        "subject": {
          "kind": "takeaway",
          "source": "meituan",
          "storeId": "00000000-0000-4000-8000-000000000011",
          "channel": "美团外卖",
          "code": "001",
          "spec": "标准份"
        },
        "operation": "set",
        "slot": "department",
        "sourceVersion": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "expectedVersion": 1,
        "target": {
          "kind": "department",
          "departmentId": "00000000-0000-4000-8000-000000000021"
        },
        "effectiveFrom": "2026-12-01",
        "effectiveTo": "2026-12-31",
        "reason": "仅十二月调整出品部门"
      }
    ],
    "previewRef": "preview-synthetic-1",
    "expectedVersions": [1],
    "requestId": "00000000-0000-4000-8000-000000000031"
  }
}
```

##### 明确要求全期默认

用户已确认包括历史和未来的全部期间。仅查十二月销售影响，不能声称已评估全年金额。

```json
{
  "request": {
    "action": "preview",
    "enterpriseKey": "demo-enterprise",
    "storeIds": ["00000000-0000-4000-8000-000000000011"],
    "from": "2026-12-01",
    "to": "2026-12-31",
    "changes": [
      {
        "subject": {
          "kind": "takeaway",
          "source": "meituan",
          "storeId": "00000000-0000-4000-8000-000000000011",
          "channel": "美团外卖",
          "code": "001",
          "spec": "标准份"
        },
        "operation": "set",
        "slot": "department",
        "sourceVersion": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "expectedVersion": 0,
        "target": {
          "kind": "department",
          "departmentId": "00000000-0000-4000-8000-000000000021"
        },
        "reason": "明确确认全期默认部门"
      }
    ]
  }
}
```

```json
{
  "request": {
    "action": "confirm",
    "enterpriseKey": "demo-enterprise",
    "storeIds": ["00000000-0000-4000-8000-000000000011"],
    "from": "2026-12-01",
    "to": "2026-12-31",
    "changes": [
      {
        "subject": {
          "kind": "takeaway",
          "source": "meituan",
          "storeId": "00000000-0000-4000-8000-000000000011",
          "channel": "美团外卖",
          "code": "001",
          "spec": "标准份"
        },
        "operation": "set",
        "slot": "department",
        "sourceVersion": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "expectedVersion": 0,
        "target": {
          "kind": "department",
          "departmentId": "00000000-0000-4000-8000-000000000021"
        },
        "reason": "明确确认全期默认部门"
      }
    ],
    "previewRef": "preview-synthetic-2",
    "expectedVersions": [0],
    "requestId": "00000000-0000-4000-8000-000000000032"
  }
}
```

##### 从十二月十五日起终止

此前日期保留。终止会覆盖后续排期，先核对所有受影响段。

```json
{
  "request": {
    "action": "preview",
    "enterpriseKey": "demo-enterprise",
    "storeIds": ["00000000-0000-4000-8000-000000000011"],
    "from": "2026-12-01",
    "to": "2026-12-31",
    "changes": [
      {
        "subject": {
          "kind": "takeaway",
          "source": "meituan",
          "storeId": "00000000-0000-4000-8000-000000000011",
          "channel": "美团外卖",
          "code": "001",
          "spec": "标准份"
        },
        "operation": "end",
        "slot": "department",
        "sourceVersion": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "expectedVersion": 1,
        "effectiveFrom": "2026-12-15",
        "reason": "从指定营业日起终止"
      }
    ]
  }
}
```

```json
{
  "request": {
    "action": "confirm",
    "enterpriseKey": "demo-enterprise",
    "storeIds": ["00000000-0000-4000-8000-000000000011"],
    "from": "2026-12-01",
    "to": "2026-12-31",
    "changes": [
      {
        "subject": {
          "kind": "takeaway",
          "source": "meituan",
          "storeId": "00000000-0000-4000-8000-000000000011",
          "channel": "美团外卖",
          "code": "001",
          "spec": "标准份"
        },
        "operation": "end",
        "slot": "department",
        "sourceVersion": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "expectedVersion": 1,
        "effectiveFrom": "2026-12-15",
        "reason": "从指定营业日起终止"
      }
    ],
    "previewRef": "preview-synthetic-3",
    "expectedVersions": [1],
    "requestId": "00000000-0000-4000-8000-000000000033"
  }
}
```

##### 撤销十二月的指定修订

原修订是第 2 版，另有后续排期使当前头版本为 3。只撤该段，按此前排期回退。

```json
{
  "request": {
    "action": "preview",
    "enterpriseKey": "demo-enterprise",
    "storeIds": ["00000000-0000-4000-8000-000000000011"],
    "from": "2026-12-01",
    "to": "2026-12-31",
    "changes": [
      {
        "subject": {
          "kind": "takeaway",
          "source": "meituan",
          "storeId": "00000000-0000-4000-8000-000000000011",
          "channel": "美团外卖",
          "code": "001",
          "spec": "标准份"
        },
        "operation": "revoke",
        "slot": "department",
        "sourceVersion": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "expectedVersion": 3,
        "effectiveFrom": "2026-12-01",
        "effectiveTo": "2026-12-31",
        "sourcePeriod": {
          "version": 2,
          "effectiveFrom": "2026-12-01",
          "effectiveTo": "2026-12-31"
        },
        "reason": "只撤销十二月修订"
      }
    ]
  }
}
```

```json
{
  "request": {
    "action": "confirm",
    "enterpriseKey": "demo-enterprise",
    "storeIds": ["00000000-0000-4000-8000-000000000011"],
    "from": "2026-12-01",
    "to": "2026-12-31",
    "changes": [
      {
        "subject": {
          "kind": "takeaway",
          "source": "meituan",
          "storeId": "00000000-0000-4000-8000-000000000011",
          "channel": "美团外卖",
          "code": "001",
          "spec": "标准份"
        },
        "operation": "revoke",
        "slot": "department",
        "sourceVersion": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "expectedVersion": 3,
        "effectiveFrom": "2026-12-01",
        "effectiveTo": "2026-12-31",
        "sourcePeriod": {
          "version": 2,
          "effectiveFrom": "2026-12-01",
          "effectiveTo": "2026-12-31"
        },
        "reason": "只撤销十二月修订"
      }
    ],
    "previewRef": "preview-synthetic-4",
    "expectedVersions": [3],
    "requestId": "00000000-0000-4000-8000-000000000034"
  }
}
```

##### 外卖商品关联到已核门店 SKU

先用 view=skus 读取同店目标及 targetVersion。设置 SKU 时在 changes 项同时传来源 sourceVersion 和目标 targetVersion。逐一核对原选择、当前候选、菜名、规格、单位和换算。若换品或权限变化，停止旧提交，按现有读权重新选择。单独改部门、终止或撤销不要带 targetVersion。

```json
{
  "request": {
    "action": "preview",
    "enterpriseKey": "demo-enterprise",
    "storeIds": ["00000000-0000-4000-8000-000000000011"],
    "from": "2026-12-01",
    "to": "2026-12-31",
    "changes": [
      {
        "subject": {
          "kind": "takeaway",
          "source": "meituan",
          "storeId": "00000000-0000-4000-8000-000000000011",
          "channel": "美团外卖",
          "code": "001",
          "spec": "标准份"
        },
        "operation": "set",
        "slot": "sku",
        "sourceVersion": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "expectedVersion": 0,
        "targetVersion": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
        "effectiveFrom": "2026-12-01",
        "effectiveTo": "2026-12-31",
        "target": {
          "kind": "sku",
          "scope": "store",
          "spu": "P01",
          "sku": "S01",
          "spec": "标准",
          "conversion": {
            "numerator": 1,
            "denominator": 1
          }
        },
        "reason": "核实十二月卤蛋按个对应"
      }
    ]
  }
}
```

```json
{
  "request": {
    "action": "confirm",
    "enterpriseKey": "demo-enterprise",
    "storeIds": ["00000000-0000-4000-8000-000000000011"],
    "from": "2026-12-01",
    "to": "2026-12-31",
    "changes": [
      {
        "subject": {
          "kind": "takeaway",
          "source": "meituan",
          "storeId": "00000000-0000-4000-8000-000000000011",
          "channel": "美团外卖",
          "code": "001",
          "spec": "标准份"
        },
        "operation": "set",
        "slot": "sku",
        "sourceVersion": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "expectedVersion": 0,
        "targetVersion": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
        "effectiveFrom": "2026-12-01",
        "effectiveTo": "2026-12-31",
        "target": {
          "kind": "sku",
          "scope": "store",
          "spu": "P01",
          "sku": "S01",
          "spec": "标准",
          "conversion": {
            "numerator": 1,
            "denominator": 1
          }
        },
        "reason": "核实十二月卤蛋按个对应"
      }
    ],
    "previewRef": "preview-synthetic-5",
    "expectedVersions": [0],
    "requestId": "00000000-0000-4000-8000-000000000035"
  }
}
```

上述两个归属工具只在已批准且更新的 launcher、匹配服务部署和宿主原生工具发现都露出对应工具、操作分支与输入 schema 时调用；缺少工具或分支时报告能力缺口，不改安装 pin 0.40.0，不直接请求 HTTP 或绕过服务授权。

### 旧版 v1/v2 店内菜单分析的取舍

旧版 v2 仅纳入店内销售的单品与套餐子菜，按营业日开始前可证实的门店快照、SPU、规格与唯一 SKU 关联，不跨店推断或用当前卡补写历史；v3 按最近可用日规则选择同店及适用总部/集团资料，默认店内范围仍保持不变，外卖保留在原件中并默认排除，仅在本次明确要求外卖分析且已有授权时另列外卖指标。各门店适用同一规则。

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

原始 XLSX 使用真实绝对路径和本次稳定幂等键。不要传 `orderScope` 或 `confidentialityLevel`。申报来源门店全名、所有工作表的明细总行数（不含表头及合计）和真实观测时间（上海时间，精确到秒，+08:00）。零条只记查询证据，不上传空表。店名不一致时核对映射，不改写原件。

v1 只接受单日，起止日期相同。完整交易日必须早于观测日。`store_cost_cards`、`coupon_redemptions_partial` 和带 `workflowAction` 的定时任务仍只用 v1。当天尾段不能用零点作截止。如 observedAt 为 06:00:00，页面闭区间到 05:59:59。

提交前核对已有覆盖，保留原件和筛选证据。保存 `jobRef`，用 `query_jobs` 的 `import_receipt` 读回，丢失响应先按原幂等键查找，未决不重发。分区以 `published`、集团成本卡以 `importBatch.status=applied` 为准。入库后复查门店日覆盖、内容和关联结果。详见[导入回执与恢复](job-history.md)。

### 多店整月手动补采

**Launcher 0.33.0 支持批量补采。** 先核实已连接的 `upload_structured_dataset` 支持 `menuSource.version=2`，且 `list_structured_datasets` 中该数据集的 `menuSourceVersions` 包含 2，再使用下例。下载时的 `menuAnalysis.version` 与上传版本各自独立。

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

- `item_sales` 按营业日，`coupon_redemptions` 按核销或撤销自然日。外层日期用 YYYYMMDD，连续 1–31 个完整日，首尾均计入，结束日须早于上海观测日。最多 1,000 家店，店数乘天数不超过 10,000。按月导出，平台超限时缩小日期或门店范围。
- `store_dish_catalog` 可以多店合并，起止日均为实际观测日。每店须有菜品行，套餐表至少包含表头。仅在同店内核对 SKU 唯一性。
- 配套下载技能的证据文件顶层指定 `menuSourceVersion: 2`，`expected`、`before`、`after`、`export.scope` 用 `startDate`、`endDate`（YYYY-MM-DD）代替 `date`。核对所选正式门店与实际明细的门店集合一致。缺失的店日单独复查，不推断为零，不清除原分区。
- 同机传输中断且查明原任务仍在上传时，保持原文件、原幂等键和全部参数不变，可在会话有效期内续传。完整交易分区与本次候选摘要不同时（包括原始行号变化），服务以 `MENU_SOURCE_CONFLICT` 拒绝整份批次。核实冲突后单独导出未覆盖范围，不能改写表头或把月报拆成伪造的单日原件。
