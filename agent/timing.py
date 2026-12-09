"""T1: a report for day D may run from 02:00 on D+1 (site local time).
Earlier runs are allowed but flagged EARLY_RUN, because late labor entries
may not have been posted yet."""
import datetime

SETTLE_HOUR = 2


def default_now(date):
    d = datetime.date.fromisoformat(date)
    return datetime.datetime.combine(d + datetime.timedelta(days=1), datetime.time(6, 30))


def check(date, now):
    d = datetime.date.fromisoformat(date)
    settle = datetime.datetime.combine(d + datetime.timedelta(days=1), datetime.time(SETTLE_HOUR))
    if now < datetime.datetime.combine(d + datetime.timedelta(days=1), datetime.time(0)):
        return {"ok": False, "early": False, "reason": "day {} has not ended yet".format(date)}
    return {"ok": True, "early": now < settle, "now": now.isoformat(timespec="minutes"),
            "settles_at": settle.isoformat(timespec="minutes")}
