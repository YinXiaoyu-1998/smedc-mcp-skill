# Dish catalog batch writes

Use the connected `upsert_dish_catalog` tool for the current enterprise catalog. Each SKU has one current row. For an original two-sheet 总部菜品／总部套餐 workbook, follow the [workbook import and combo sales guide](combo-sales.md). The launcher reads the local workbook and submits the parsed content in batches. For individual row edits, complete composition replacements and explicit SKU removals, use the batch procedure below.

Writing requires the current active `admin` role plus the enterprise's enabled `dish_catalog`
category configuration. Writing does not grant read access: reads still need the `dish_catalog`
category grant and that enterprise's group scope, and admins have no read bypass.

## Batch inputs

- `enterpriseName`: exact registered enterprise of the current organization.
- `rows`: rows to create or replace. Omitted nullable fields are cleared by default. Required fields are `spuId`, `skuId`, `dishName`, `brandName`, `baseCategoryName`,
  `level1CategoryCode`, `salePrice`; nullable fields are `level2CategoryCode`,
  `specificationName`, `dishAlias`, `departmentName`.
- `dishType` on a row: `single` or `combo`. Omitting it retains the existing type.
- `preserveManualFields`: true retains the existing department, alias and known dish type during a refresh.
- `compositions`: complete replacements for the specified combo SKUs. Confirm the full composition before submitting a replacement.
- `removeSkuIds`: SKUs to permanently delete. Removing an absent SKU is a no-op.
- `sourceFileName`: optional audit-only name; the server reads no file.

Rows, compositions and removals together total 1–1000 entries; the whole request is at most 16 MiB UTF-8 JSON. A batch is
atomic. Duplicate `skuId` values, one SKU in both `rows` and `removeSkuIds`, or more than 1000
entries are rejected before any side effect. Preserve source text verbatim: do not trim, change
case/full-width forms, or rewrite values. Omit or send null to clear a nullable field; an empty
string is preserved as empty text. `salePrice` must be a plain decimal string with at most 14
integer and 6 fractional digits; zero is valid, and the service canonicalizes it without rounding
(for example `018.50` becomes `18.5`).

Length limits: `spuId` and `skuId` 128; `dishName` 512; `brandName`, `baseCategoryName` and
`specificationName` 255; `level1CategoryCode` and `level2CategoryCode` 128; `dishAlias` 512;
`departmentName`, `sourceFileName` and `enterpriseName` 255. Lengths count Unicode code points.

## Department ownership

1. Read the enterprise's directory with
   `query_employee_directory { request: { action: "list_directory", enterpriseKey } }` before
   assigning departments.
2. Use only the exact `name` of an item whose `status` is `active`. Do not guess, trim, translate,
   create, or restore a department; a missing or retired name fails the whole batch.
3. The service resolves the name to the stable department ID. Reads show the current name, so a
   rename needs no catalog rewrite. A retired department stays readable on existing rows. For an ordinary reassignment, select an active name or explicitly clear the assignment.

## Submit and verify

1. Confirm the employee is an admin and identify the exact registered enterprise.
2. Read the local CSV/XLSX yourself with the file tools. Do not upload it through
   `upload_structured_dataset`; that path is retired for `dish_catalog`.
3. Map columns to the row fields and submit only the rows that should change. For a targeted edit,
   first query the current rows (`sku_id`, required fields and `department_name`) and compare
   locally; a submitted row replaces the full stored row, so include every required field and every
   retained nullable value.
4. Resolve department names from the active directory. For an existing SKU, retain the verified assignment unless the employee requests a change. Clear the department only for an explicitly unassigned row.
5. Call `upsert_dish_catalog` with at most 1000 entries per batch. Do not silently drop rows to fit;
   split into ordered batches and tell the employee that each batch commits independently.
6. Report `{received, created, updated, unchanged, removed}`. `unchanged` means the content and
   department already matched, and `updated_at` did not change.

### Example row change and removal

```json
{
  "enterpriseName": "示例餐饮",
  "rows": [
    {
      "spuId": "SPU-1001",
      "skuId": "SKU-1001",
      "dishName": "招牌肉夹馍",
      "brandName": "示例品牌",
      "baseCategoryName": "主食",
      "level1CategoryCode": "L1-01",
      "level2CategoryCode": "L2-0103",
      "specificationName": "标准份",
      "salePrice": "18.50",
      "dishAlias": "肉夹馍",
      "departmentName": "烧烤部"
    }
  ],
  "removeSkuIds": ["SKU-0999"],
  "sourceFileName": "菜单_20261111.xlsx"
}
```

`removeSkuIds` is a permanent hard delete: deleted rows cannot be restored, the audit record keeps
counts only, and there is no historical snapshot to recover. Keep a local copy before destructive
changes when the employee may need rollback. Replaying identical content is safe and does not
refresh `updated_at`; concurrent writes are last-write-wins, so re-read when an outcome is unknown.

## Read the result

Read current state through `query_structured_dataset` with `dataset: "dish_catalog"`. Filter by the verified `enterprise_key` for the intended enterprise. Use
`department_name` for department filters and groups, and `updated_at` for freshness;
`department_id` and `created_at` are selectable but hidden by default. Default order is
`sku_id` ascending. There is no `snapshot_date`; never look for dated versions, latest-snapshot
selection, diffs, or added/removed/discontinued status across snapshots.
`describe_structured_dataset_coverage` returns `{rowCount, lastUpdatedAt}` for `dish_catalog`, not a
source or snapshot list; zero rows with an authorized catalog resource means the current catalog is
empty.

## Handle a rejected batch

Use the reported field to interpret zero-based `rowIndexes`. For row validation these identify entries in `rows` (up to 50). Composition validation can instead identify the entry in `compositions`. Map indexes to the submitted batch before identifying a source record.

| Error                                   | HTTP | Meaning                                                         |
| --------------------------------------- | ---- | --------------------------------------------------------------- |
| `DISH_CATALOG_INVALID_INPUT`            | 400  | Field, length, decimal, shape or duplicate remove ID is invalid |
| `DISH_CATALOG_DUPLICATE_SKU`            | 400  | A `skuId` appears more than once in `rows`                      |
| `DISH_CATALOG_SKU_CONFLICT`             | 400  | A `skuId` appears in both `rows` and `removeSkuIds`             |
| `DISH_CATALOG_DEPARTMENT_NOT_FOUND`     | 400  | Department name is missing or retired                           |
| `DISH_CATALOG_DEPARTMENT_AMBIGUOUS`     | 400  | Duplicate active names; fix the department directory first      |
| `DISH_CATALOG_ENTERPRISE_NOT_AVAILABLE` | 400  | Enterprise name is not registered in this organization          |
| `DISH_CATALOG_BATCH_TOO_LARGE`          | 400  | Rows, compositions and removals exceed 1000 entries             |
| `UPLOAD_ADMIN_REQUIRED`                 | 403  | Caller is not a current active admin                            |
| `AUTHORIZATION_NOT_ENABLED`             | 403  | Business authorization is not enabled                           |
| `RESOURCE_CATEGORY_NOT_CONFIGURED`      | 403  | The fixed `dish_catalog` category is not validly configured     |
| `PAYLOAD_TOO_LARGE`                     | 413  | Request body exceeds 16 MiB                                     |
| `DATASET_UPLOAD_RETIRED`                | 400  | The legacy catalog file upload path was used                    |

Do not retry a validation or authorization error unchanged. Fix the named rows or configuration
first. After a timeout or unknown outcome, re-read the current rows before replaying.
