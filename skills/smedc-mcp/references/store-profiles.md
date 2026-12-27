# 门店资料（store_profiles）

官方 launcher 0.38.0 起支持门店资料。先确认工具发现、服务版本和本人权限。
查询用 `query_store_profiles`，维护用 `manage_store_profile`，上传用
`upload_store_profile_attachment`，签发临时链接用
`get_store_profile_attachment_download_url`。缺少工具或字段时说明版本缺口，不绕过
launcher 直接请求服务。

## 权限与候选企业

调用 `get_my_permissions {}` 取得当前权限卡，读取 `storeProfileEnterprises.read` 与
`storeProfileEnterprises.write`。两类候选每项都含 `enterpriseKey`、`enterpriseName`。读用
read 列表，写或上传用 write 列表；显式企业必须完全匹配该操作的列表。未指定企业时，只有
唯一候选才可自动选择并告知，多个就问，没有就报告不可用。不要从另一个操作的列表、历史
key 或组织名推断企业。

普通员工不需要巡检权限或管理员权限。门店资料属于同一固定类别 `store_profiles`，角色不
默认授予该类别。`canWrite` 在当前读权、该店显式写权与门店在用三者同时成立时才为真。
`allStores` 是包含以后新增门店的只读动态全部门店范围，不授予写权。管理员账号设置提供
Web 专用的三档门店资料设置（无权限、可读、可修改）；具体写权仍按前述条件由服务端判定。

## 查询

`query_store_profiles` 直接传顶层字段，不包在 `query` 或 `request` 中。必填 `enterpriseKey`；
`view` 默认 `summary`，`detail` 必须提供 `storeIds: [单个 UUID]` 且不得传 `search`。
`asOf` 可给 `YYYY-MM-DD`，默认上海（Asia/Shanghai）当天；`status` 可为 `active`、
`historical` 或 `all`。`search`、`limit`（最多 50）和 `cursor` 按需使用。
返回 `items[]` 与 `nextCursor`。翻页把 `nextCursor` 原样用作 `cursor` 并保持全部条件，
直到 `nextCursor` 为 `null`。

摘要的历史和附件数组留空。详情续页按同一个版本合并并排除已作废记录后再分析。
摘要含截至 `asOf` 的有效面积 `profile.buildingAreaM2`、`profile.usableAreaM2`，以及
`currentRent`、`attachmentCount`。详情含 `areaHistory`、`rentHistory`、`attachments`，
以及更新所需的当前版本。层数与位置字段只有当前值，不随 `asOf` 回溯。合成入参：

```json
{
  "enterpriseKey": "demo-enterprise",
  "view": "summary",
  "asOf": "2026-04-15",
  "status": "active",
  "search": "示例一店",
  "limit": 20
}
```

```json
{
  "enterpriseKey": "demo-enterprise",
  "view": "detail",
  "storeIds": ["11111111-1111-4111-8111-111111111111"],
  "asOf": "2026-04-15",
  "status": "all"
}
```

本页示例使用合成 UUID、版本号、名称及路径，实际值取当前目录或查询结果。

## 营业日（launcher 0.39.0 起）

服务支持时，查询添加 `includeBusinessDay: true`。每家店的 `businessDay` 是查询
`asOf` 生效的规则，未配置时为上海自然日（00:00 至次日 00:00），
`effectiveFrom` 和规则 `version` 为 `null`。详情的 `businessDayHistory` 随
`nextCursor` 翻页，含未来版本和被同日更新替代的版本。翻页保留 `asOf`、
`includeBusinessDay`、门店及其他条件。摘要不展开历史。

单店详情确认 `canWrite` 后，用 `manage_store_profile`，先传
`command.action: "preview_business_day_rule"`。预览和保存都传
`enterpriseKey`、`storeId`、`expectedVersion`（详情项的顶层 `version`）、
`effectiveFrom`（营业日日期）、`startTime`、`endTime`（24 小时制 `HH:mm`）及
`endDay`（`same_day` 或 `next_day`）。例如 08:00 至次日 03:00 用
`startTime: "08:00", endTime: "03:00", endDay: "next_day"`。

预览返回完整起止时刻及 `affectedPublishedDates`。确认生效日和受影响的已发布班表后，
用同一组字段换成 `command.action: "save_business_day_rule"`。按返回日期提示排班人员
复核重发，历史已发布班表保留原窗口。营业日修改沿用门店资料权限，人事管理可使用当前规则，
修改权限仍以该店 `canWrite` 为准。

## 维护

`manage_store_profile` 的入参为 `{ "command": { "action": ..., "enterpriseKey": ...,
"storeId": ..., "expectedVersion": ..., ... } }`。首次写入 `expectedVersion` 为 `null`；
之后必须用详情返回的版本字符串。每次写入后重新查询核对。版本冲突或结果未知时不要自动
重试，先回读并按当前状态与用户意图处理。

清空、覆盖、更正、作废和归档前核对对象、旧值和影响，按用户已确认的范围执行。`confirm: true` 只能对应用户已确认的那一个对象，不得自动设置或批量确认。

### save_profile

完整替换当前层数与位置，须一次传全 `floorCount`、`province`、`city`、`district`、
`streetAddress`、`buildingName`、`floorLabel`、`unitLabel`、`entranceNote`、`latitude`、
`longitude`、`coordinateSystem`；没有值的字段显式传 `null`。`coordinateSystem` 只能是小写
`gcj02`、`bd09` 或 `wgs84`。经纬度使用十进制字符串，和坐标系一起填或一起留空。先读单店详情，原样保留未修改字段，禁止用摘要中省略的坐标和入口说明覆盖详情。

```json
{
  "command": {
    "action": "save_profile",
    "enterpriseKey": "demo-enterprise",
    "storeId": "11111111-1111-4111-8111-111111111111",
    "expectedVersion": null,
    "floorCount": 2,
    "province": "示例省",
    "city": "示例市",
    "district": "示例区",
    "streetAddress": "示例路 1 号",
    "buildingName": "示例广场 A 座",
    "floorLabel": "2F",
    "unitLabel": "201",
    "entranceNote": "东门",
    "latitude": "31.2304",
    "longitude": "121.4737",
    "coordinateSystem": "gcj02"
  }
}
```

### save_area_records

`records` 每项为 `metric`（`buildingAreaM2` 或 `usableAreaM2`）、`areaM2`、`effectiveFrom`，
可选 `id`。一次最多两条，两种指标各最多一条。`areaM2` 是十进制字符串，最多 2 位小数；
只有显式 `null` 才清空。`effectiveFrom` 必填；`id` 用于更正已有记录。

```json
{
  "command": {
    "action": "save_area_records",
    "enterpriseKey": "demo-enterprise",
    "storeId": "11111111-1111-4111-8111-111111111111",
    "expectedVersion": "7",
    "records": [
      {
        "metric": "buildingAreaM2",
        "areaM2": "120.50",
        "effectiveFrom": "2026-04-01"
      },
      {
        "metric": "usableAreaM2",
        "areaM2": null,
        "effectiveFrom": "2026-04-01"
      }
    ]
  }
}
```

### save_rent_record

`rentPerSqmDay` 是单位 `元/㎡/日` 的十进制字符串，最多 4 位小数；不得估算，`"0"` 是正常
值，无特殊含义。`effectiveFrom` 必填；`note` 必填但可 `null`；可选 `id` 用于更正已有记录。

```json
{
  "command": {
    "action": "save_rent_record",
    "enterpriseKey": "demo-enterprise",
    "storeId": "11111111-1111-4111-8111-111111111111",
    "expectedVersion": "8",
    "rentPerSqmDay": "3.5500",
    "effectiveFrom": "2026-04-01",
    "note": null
  }
}
```

### void_rent_record

对已有租金记录传 `id` 和 `confirm: true` 作废。记录保留审计，作废后不再计入有效租金，
同一 `effectiveFrom` 可在作废后重录。

```json
{
  "command": {
    "action": "void_rent_record",
    "enterpriseKey": "demo-enterprise",
    "storeId": "11111111-1111-4111-8111-111111111111",
    "expectedVersion": "9",
    "id": "22222222222242228222222222222222",
    "confirm": true
  }
}
```

### archive_attachment

传 `attachmentId` 和 `confirm: true` 归档附件。

```json
{
  "command": {
    "action": "archive_attachment",
    "enterpriseKey": "demo-enterprise",
    "storeId": "11111111-1111-4111-8111-111111111111",
    "expectedVersion": "10",
    "attachmentId": "33333333333343338333333333333333",
    "confirm": true
  }
}
```

## 附件上传与下载

`upload_store_profile_attachment` 是官方 launcher 专属工具，须被当前 launcher 实际发现。
入参含 `enterpriseKey`、`storeId`、`expectedVersion`、`kind: "floor_plan"`、可选 `title` 和
本地绝对路径 `filePath`。支持 PDF、JPEG、PNG、WebP、DOCX、XLSX；写权即可，不额外要求
管理员或巡检权限。只传路径，文件字节、正文或 base64 不进入上下文。

```json
{
  "enterpriseKey": "demo-enterprise",
  "storeId": "11111111-1111-4111-8111-111111111111",
  "expectedVersion": "10",
  "kind": "floor_plan",
  "title": "二层平面图（合成）",
  "filePath": "/tmp/smedc-demo-floor-plan.pdf"
}
```

`get_store_profile_attachment_download_url` 接收 `enterpriseKey`、`storeId`、`attachmentId`，
按当前读权重新授权并返回短时链接。若当前存储不支持签链，使用网页的下载功能。需要时重新调用，不缓存或转存链接，不让文件字节经上下文。

```json
{
  "enterpriseKey": "demo-enterprise",
  "storeId": "11111111-1111-4111-8111-111111111111",
  "attachmentId": "33333333333343338333333333333333"
}
```
