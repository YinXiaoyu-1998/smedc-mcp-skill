# Partition downloads

For the candidate menu datasets, first check the [menu release and permission requirements](menu-analysis.md).
They require direct delivery. Only an `item_sales` range accepts the optional `menuAnalysis` branch.

## Filtered Partition Range Downloads (Release Gated)

Filtered coverage and range downloads require Launcher `0.8.0` or newer and matching filtered range
service deployment. Verify the connected service and the official exact pin before use; branch
code and recommended-version metadata alone do not establish availability. Discover the
connected host's tools.

For `business` and `dishes`, coverage accepts `dataset`, optional `enterpriseName`, and optional
`storeNameContains`. Apply the same enterprise/store scope to coverage and every download.
`storeNameContains` is 1–20 NFC-normalized, trimmed strings, each 1–255 characters: literal,
case-sensitive substring matching, OR within the array, AND with merchant IDs and backend
authorization. Empty arrays and blank entries are invalid. Use service-returned `storeIds`;
never guess merchant IDs or silently exclude stores. Coverage and manifests describe only
currently readable matching partitions, not completeness or hidden stores.

Call `download_structured_partitions` with `dataset`, exact `enterpriseName`, inclusive
`startDate`/`endDate` in `YYYYMMDD`, optional `storeIds` (at most 10,000) and `storeNameContains`.
Check MCP `isError`; failures never imply no data. Use the returned `localDirectory`, counts
and `files[]`; signed URLs remain internal. Preserve exact row/byte totals and reject a returned
store outside the requested literals. Narrow/split failed date batches and remove their failed
parent before analysis. If one day still fails, request a narrower store scope.

API requests and stalled transfers have 30-second bounds; downloads have a 240-second invocation
budget. A rejected access token refreshes once. Cancellation stops transfer retries. Multipart
uploads retain their progressing-upload duration; failed/cancelled uploads attempt session
cleanup through a separate bounded request.

The consuming workflow owns scratch cleanup. Shared downloads remain until the last consumer
releases them through its shared index; never delete another consumer's directory. Service data
cleanup is operator-only, including for admins. Do not run operator cleanup or dataset repair
from this skill.

## Optional Partition Bundle Downloads (Release Gated)

Range download is the default. Select ZIP delivery when the connected launcher and service support
the cutover contract. `tools/list` alone cannot establish matching deployment. If ZIP support is
unavailable, regenerate a saved plan in supported direct range mode.

Call `download_structured_partitions` with `mode: "range"`, `delivery: "bundle"` and the same
authorized dataset, enterprise, date and store scope as the direct form above. ZIP allows up to
2,000 `storeIds` and does not accept `comboAttribution`. Preserve a stable `idempotencyKey`
(1–128 characters, no surrounding whitespace) with the scope before submission; the launcher can
derive one from the scope when omitted. Reuse it for identical retries after a lost response.

- Use the returned `localDirectory`, counts and `files[]` for delivered data. The launcher
  verifies files and uses signing URLs internally. Row and byte counts may be decimal strings.
  An `empty` delivery with a verified local manifest is a valid empty extract.
- When the result is `queued` or `running`, save `requestId` and follow `retryAfterSeconds`.
  Use `{mode: "resume", requestId}` to continue delivery or `{mode: "status", requestId}`
  to check progress. ZIP range and resume accept optional `waitSeconds` (0–25, default 25).
  Status takes only the mode and request ID and returns no files or signing links, even when
  it reports `succeeded` or `empty`.
- Check MCP `isError` and the result status. Treat `failed`, `partial_failed` or `expired`
  as unsuccessful delivery. Refresh a stale or expired request with a new key for the same
  authorized scope. Wait before retrying `PARTITION_DOWNLOAD_ACTIVE_LIMIT_EXCEEDED`.
  For timeouts and `PARTITION_DOWNLOAD_LIMIT_EXCEEDED`, replace the failed batch with narrower
  date ranges. For a one-day failure, ask for a narrower store scope.

Default bundle limits are 500 partitions and 256 MiB raw bytes, with 24-hour retention and
signing URLs valid for up to 15 minutes. Active limits default to 16 per organization and 4 per
requester. API and transfer-stall bounds are 30 seconds and the launcher download budget is 240
seconds per call. Cancellation stops transfer retries.

The consuming workflow owns scratch cleanup. Shared downloads remain until their last consumer
releases them through the shared index. Service data cleanup is operator-only.
