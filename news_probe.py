"""A two-minute check of why the headline download came back empty on 1 January 2027. Prints counts, the first
headline's time and the reply's keys. No keys or account details are printed.

    python -u news_probe.py
"""
import os
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from alpaca.data.historical.news import NewsClient
from alpaca.data.requests import NewsRequest

NY = ZoneInfo("America/New_York")
UTC = timezone.utc


def main():
    key, sec = os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"]
    raw, typed = NewsClient(key, sec, raw_data=True), NewsClient(key, sec)
    lo, hi = datetime(2024, 1, 2, 16, 0, tzinfo=NY), datetime(2024, 1, 3, 9, 30, tzinfo=NY)
    tries = [
        ("as the test asked", dict(symbols="AAPL,MSFT,TSLA", start=lo, end=hi, include_content=False, exclude_contentless=False, sort="asc")),
        ("times in UTC", dict(symbols="AAPL,MSFT,TSLA", start=lo.astimezone(UTC), end=hi.astimezone(UTC), include_content=False, exclude_contentless=False, sort="asc")),
        ("times with no zone", dict(symbols="AAPL,MSFT,TSLA", start=lo.astimezone(UTC).replace(tzinfo=None), end=hi.astimezone(UTC).replace(tzinfo=None))),
        ("one share", dict(symbols="AAPL", start=lo, end=hi)),
        ("no content flags", dict(symbols="AAPL,MSFT,TSLA", start=lo, end=hi)),
        ("no shares named", dict(start=lo, end=hi)),
        ("one share, all January 2024", dict(symbols="AAPL", start=datetime(2024, 1, 1, tzinfo=UTC), end=datetime(2024, 2, 1, tzinfo=UTC))),
        ("one share, a week in 2016", dict(symbols="AAPL", start=datetime(2016, 3, 1, tzinfo=UTC), end=datetime(2016, 3, 8, tzinfo=UTC))),
        ("one share, last week", dict(symbols="AAPL", start=datetime(2026, 12, 21, tzinfo=UTC), end=datetime(2026, 12, 28, tzinfo=UTC))),
        ("one share, no dates", dict(symbols="AAPL")),
        ("one share, from 2025", dict(symbols="AAPL", start=datetime(2025, 1, 1, tzinfo=UTC), sort="asc")),
        ("a busy small share, no dates", dict(symbols="MARA")),
    ]
    for name, kw in tries:
        try:
            req = NewsRequest(**kw)
            got = raw.get_news(req)
            items = got.get("news", []) if isinstance(got, dict) else got
            first = items[0] if items else {}
            if items:
                stamps = sorted(a.get("created_at") for a in items)
                print(f"   oldest {stamps[0]} newest {stamps[-1]}", flush=True)
            print(f"{name}: sent {req.to_request_fields()} | reply {type(got).__name__} keys {list(got)[:4] if isinstance(got, dict) else ''} "
                  f"| {len(items)} items | first {first.get('created_at')} {str(first.get('symbols'))[:40]} {str(first.get('headline'))[:50]}", flush=True)
        except Exception as e:
            print(f"{name}: fault {type(e).__name__} {str(e)[:160]}", flush=True)
    try:
        got = typed.get_news(NewsRequest(symbols="AAPL", start=lo, end=hi))
        data = got.data if hasattr(got, "data") else {}
        print(f"typed client: {type(got).__name__} | {({k: len(v) for k, v in data.items()})}", flush=True)
    except Exception as e:
        print(f"typed client: fault {type(e).__name__} {str(e)[:160]}", flush=True)


if __name__ == "__main__":
    main()
