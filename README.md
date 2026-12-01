# Dagster synthetic asset metadata audit

Compare two in-memory snapshots of synthetic asset metadata. The
`audit.report(baseline, current)` function validates both snapshots and returns
compact JSON with current row and failure totals and a sorted list of assets.
It uses Dagster's public `MetadataValue.text` API to round-trip each status.

A snapshot is a list of at most 100 records. Each record has exactly `asset`,
`row_count` and `status`. Asset names are nonblank, unique within each
snapshot, case sensitive and at most 64 characters. Row counts are
nonnegative integers and exclude booleans. Status is `ok` or `failed`.
Invalid input raises `ValueError` before any report is returned.

```python
from audit import report

baseline = [{"asset": "orders", "row_count": 3, "status": "ok"}]
current = [{"asset": "orders", "row_count": 5, "status": "ok"}]
print(report(baseline, current))
```

This reports 5 current rows, 0 failures and one changed asset with a row
delta of 2. The per-asset classifications are `new`, `removed`, `unchanged`
and `changed`. The row delta is null for new or removed assets. A removed
asset's current status is also null.

## Dependency and verification

The reference is Dagster core 1.13.21 at source commit
`013e5710a7290cec4d607e34ad087601c59eeaa4`. [Dagster release](https://github.com/dagster-io/dagster/releases/tag/1.13.21)

`requirements.txt` identifies the published package version. To reproduce the
original dependency provenance, install core from `python_modules/dagster`
in a checkout at the reference commit. After provisioning, run
`python -B -m unittest -v test_audit` in a disposable Linux environment with
network access denied and Dagster telemetry disabled. The suite checks exact
output bytes, classifications, input bounds and atomic rejection.

Dagster is an external dependency under Apache-2.0. [Pinned Dagster license](https://github.com/dagster-io/dagster/blob/013e5710a7290cec4d607e34ad087601c59eeaa4/LICENSE)
