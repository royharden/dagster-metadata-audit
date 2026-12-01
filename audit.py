"""Deterministic comparison of bounded synthetic asset metadata snapshots."""
import json

from dagster import MetadataValue


def validate(records):
    if type(records) is not list or len(records) > 100:
        raise ValueError("snapshot must be a list of at most 100 records")
    result = {}
    for record in records:
        if type(record) is not dict or set(record) != {"asset", "row_count", "status"}:
            raise ValueError("record requires exactly asset, row_count, status")
        name, count, status = record["asset"], record["row_count"], record["status"]
        if type(name) is not str or not name.strip() or len(name) > 64 or name in result:
            raise ValueError("asset must be unique, nonempty and at most 64 characters")
        if type(count) is not int or count < 0:
            raise ValueError("row_count must be a nonnegative integer")
        if type(status) is not str or status not in ("ok", "failed"):
            raise ValueError("status must be ok or failed")
        result[name] = (count, MetadataValue.text(status).value)
    return result


def report(baseline, current):
    """Validate both snapshots before constructing any report bytes."""
    before, after = validate(baseline), validate(current)
    assets = []
    for name in sorted(before.keys() | after.keys()):
        old, new = before.get(name), after.get(name)
        change = "new" if old is None else "removed" if new is None else (
            "unchanged" if old == new else "changed"
        )
        assets.append({"asset": name, "change": change,
                       "row_delta": new[0] - old[0] if old and new else None,
                       "status": new[1] if new else None})
    return json.dumps({"current_total_rows": sum(r[0] for r in after.values()),
                       "current_failures": sum(r[1] == "failed" for r in after.values()),
                       "assets": assets}, separators=(",", ":"), ensure_ascii=True)
