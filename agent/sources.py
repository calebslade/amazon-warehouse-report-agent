"""Read-only access to the synthetic data for one scenario directory.

v1.0: every failure carries a category, and records are validated against a
fixed schema. Fields outside the schema are dropped (never passed to the
brain) and reported, so text planted in a data file cannot reach the agent.
"""
import csv
import json
import numbers
import os

from .numfmt import whole

DEPARTMENTS = ("Receiving", "Sorting", "Packing")
CATEGORIES = ("missing_file", "wrong_date", "incomplete", "malformed")


class SourceError(Exception):
    def __init__(self, category, message):
        super().__init__(message)
        self.category = category


def _path(data_dir, name):
    path = os.path.join(data_dir, name)
    if not os.path.exists(path):
        raise SourceError("missing_file", "{} not found".format(name))
    return path


def _num(x):
    return isinstance(x, numbers.Number) and not isinstance(x, bool)


def _validate(rec, date, what, fields, top=("_source", "date", "departments", "taken_at")):
    """Return (clean_record, ignored_field_names)."""
    if not isinstance(rec, dict) or not isinstance(rec.get("departments"), dict):
        raise SourceError("malformed", "{} is not in the expected format".format(what))
    if rec.get("date") != date:
        raise SourceError("wrong_date", "{} is for {}, not {}".format(what, rec.get("date"), date))
    missing = [d for d in DEPARTMENTS if d not in rec["departments"]]
    if missing:
        raise SourceError("incomplete", "{} has no data for {}".format(what, ", ".join(missing)))
    ignored = [k for k in rec if k not in top]
    clean = {k: rec[k] for k in top if k in rec and k != "departments"}
    clean["departments"] = {}
    for d in DEPARTMENTS:
        row = rec["departments"][d]
        if not isinstance(row, dict):
            raise SourceError("malformed", "{}: {} is not in the expected format".format(what, d))
        ignored += ["{}.{}".format(d, k) for k in row if k not in fields]
        for k in fields:
            v = row.get(k)
            if not _num(v) or v < 0:
                raise SourceError("malformed", "{}: {} {} is {!r}, not a number >= 0".format(what, d, k, v))
        clean["departments"][d] = {k: row[k] for k in fields}
    return clean, ignored


def labor(data_dir, date):
    with open(_path(data_dir, "labor.json"), encoding="utf-8") as f:
        try:
            raw = json.load(f)
        except ValueError:
            raise SourceError("malformed", "labor.json is not valid JSON")
    rec, ignored = _validate(raw, date, "labor data", ("hours", "units"))
    for d, row in rec["departments"].items():
        # v1.1: check after rounding (rule R1), not before; 0.4 h rounds to 0 h.
        if row["units"] > 0 and whole(row["hours"]) == 0:
            raise SourceError("malformed", "labor data: {} has {} units but {} hours, which rounds to 0"
                              .format(d, row["units"], row["hours"]))
    return rec, ignored


def plan_snapshot(data_dir, date):
    with open(_path(data_dir, "plan_snapshot.json"), encoding="utf-8") as f:
        try:
            raw = json.load(f)
        except ValueError:
            raise SourceError("malformed", "plan_snapshot.json is not valid JSON")
    rec, ignored = _validate(raw, date, "plan snapshot", ("hours", "rate"))
    if any(r["rate"] == 0 for r in rec["departments"].values()):
        raise SourceError("malformed", "plan snapshot has a planned rate of 0")
    rec["source"] = "snapshot"
    return rec, ignored


def plan_fallback(data_dir, date):
    """plan_fallback.csv: date,department,hours,rate (an export a person saves by hand)."""
    with open(_path(data_dir, "plan_fallback.csv"), encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r.get("date") == date]
    if not rows:
        raise SourceError("wrong_date", "plan fallback CSV has no rows for {}".format(date))
    try:
        depts = {r["department"]: {"hours": int(r["hours"]), "rate": int(r["rate"])} for r in rows}
    except (KeyError, ValueError, TypeError):
        raise SourceError("malformed", "plan fallback CSV has a value that is not a whole number")
    rec, ignored = _validate({"date": date, "departments": depts}, date, "plan fallback CSV", ("hours", "rate"))
    rec.update(source="fallback_csv", taken_at="unknown (CSV export)")
    return rec, ignored
