# Employee And Business Directories

Use this reference when the connected, approved launcher and matching service expose
`query_employee_directory` and `manage_employee_directory`. Both tools use an explicit
`enterpriseKey` from the authenticated organization's enterprise directory. The service derives
the organization from the authenticated account. An employee UID identifies a directory record.
SMEDC user account IDs identify login and authorization subjects.

| Goal                                                                    | Tool and action                                                                                                                                        |
| ----------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Read active stores and departments                                      | `query_employee_directory { request: { action: "list_directory", enterpriseKey } }`                                                                    |
| Read pending, historical or retired directory items as an administrator | Use `list_directory` with `management: true`                                                                                                           |
| List readable employee records                                          | `query_employee_directory { request: { action: "list_employees", enterpriseKey } }`                                                                    |
| Read one employee record                                                | `query_employee_directory { request: { action: "get_employee", enterpriseKey, employeeUid } }`                                                         |
| Add a record                                                            | `manage_employee_directory { request: { action: "create_employee", enterpriseKey, name, departmentId, scope } }`                                       |
| Edit, mark departed or restore                                          | `manage_employee_directory { request: { action: "update_employee", enterpriseKey, employeeUid, expectedVersion, name, departmentId, scope, status } }` |
| Manage a store or department                                            | Use `manage_store` or `manage_department` with `enterpriseKey` and the matching `operation`                                                            |

The employee scope is `{ ownership: "group", storeId: null }` for a group employee or
`{ ownership: "store", storeId }` for an employee assigned to a store. Read the directory for
current identifiers before writing. A manager who lacks employee read authority can still create a
record within the manager's enterprise and receives the new employee UID. Editing an existing
record requires both management and business read authority; reassignment also requires authority
for the new scope. Employee status uses `active` or `departed`. Departing employees retain their
record and original assignment. SMEDC account access is managed separately.

Employee listing defaults to `active`. Optional filters include name search, department ID,
store ID and status. Reuse a returned cursor only with the same enterprise and filters. The
access indicator describes the readable scope; an empty list with no access is not a headcount.

Store management operations are `create`, `rename`, `confirm`, `historical`, `retire` and
`restore`. Department operations are `create`, `rename`, `retire` and `restore`. Existing
items use their returned ID and `version` as `expectedVersion`. On conflict, reread the record
and compare changes before retrying. Retirement of a store or department with active employee
assignments is blocked.

Monthly profit statements use only the returned directory UUID and version. For other name-based store writes use the exact confirmed official name. If an original report uses a different
name, return the service's validation failure and source location so the submitter can correct the
source. Review workflows use their existing platform mapping before submitting the SMEDC
`storeName`.

## Attendance identity

With launcher 0.39.0 or later and matching service support, current administrators who
can edit the selected employee's record can manage that employee's attendance identities.
Use the existing directory tools with the same `request` envelope.

- Call `query_employee_directory` with `action: "identity"`, `enterpriseKey` and
  `employeeUid`. Use the returned identity `version`, eligible login accounts and WeCom
  status. Choose the account explicitly and resolve ambiguous identities before writing.
- Call `manage_employee_directory` with `action: "bind_account"`, the same enterprise
  and employee, `expectedVersion` from the identity read and the selected `userAccountId`.
  Explicitly pass `userAccountId: null` to remove the account binding.
- Use `pair_wecom` or `unbind_wecom` with the same enterprise, employee and current
  identity `expectedVersion`. Share the returned short-lived pairing code only with
  the selected employee. They send `绑定打卡 <配对码>` in a private chat to this enterprise's
  selected attendance robot. After pairing they send `打卡` alone to record a punch.
  Re-read `identity` to confirm pairing. Keep codes out of shared notes and logs.

The employee record keeps the same UID. Attendance identity and live store workforce
permissions are checked separately. For ordinary attendance and self-service, see
[workforce and self-service punches](workforce.md).

## Incomplete records and identity issues

These are candidate branches for the official launcher 0.40.0. Use them only after an approved
launcher pin, matching service capability and the invoking host's native tool discovery expose
the action and input fields. The current Skill pin alone does not establish availability.

`query_employee_directory` `list_employees` accepts optional `includeIncomplete: true` and
`incompleteOnly: true`. Pass `includeIncomplete: true` to `get_employee` as well. When the
incomplete view is enabled, `departmentId` and `departmentName` may be `null`, and the record may
carry `incomplete` and `thirdPartyEmployeeIds`. A null department means unknown or not filled; it
does not mean group scope. Completeness is separate from active/departed status. Complete the
record through the existing `update_employee` with its current `expectedVersion`, and a valid
department and store scope. Re-read after the update; do not create a duplicate. SMEDC's
maintained department remains authoritative, not a source department. `thirdPartyEmployeeIds`
identifies external sources and is not a login account.

Use `query_employee_directory` `list_identity_issues` with `{action: "list_identity_issues",
enterpriseKey, storeId}`. The response has `issues[]`; each issue has `id`, `version`, `name`,
`externalId`, `reason`, `days` and `employeeUid`, which may be `null`. Issues include conflicts and
`reason: "linked"` records. Call `manage_employee_directory` `resolve_identity` with the same
enterprise and store plus the issue `id` and current `expectedVersion`. Pass an existing
`employeeUid` to link, or `employeeUid: null` to confirm a new person and create a pending
employee. A verified name change can be confirmed with the existing UID when the reason is
`changed`. A transfer does not rewrite previously confirmed store or department history.
It returns `{employeeUid}`. Reread the issue after a version conflict and verify the
employee.
Do not choose by name alone or resolve outside current directory authorization; store workforce
management permission does not add general directory editing authority.

On first import an unambiguous exact same-name active match within the same enterprise and confirmed home store is linked automatically. Future imports use the scoped external ID. A person with no candidates receives a new UID with department pending. Conflicts and former employees require review.

Resolving an external attendance identity leaves login-account binding, WeCom pairing, native
self-service punch and correction approvals separate. It must not change those identities or
their relationships. Use only synthetic records in examples.
