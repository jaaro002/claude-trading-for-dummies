#!/usr/bin/env python3
"""Write risk/crypto_signal.json: is each coin above its 50-day average?

Uses the last complete UTC day's close from Binance's public daily price
archive (BTCUSDT, ETHUSDT). The risk wall reads the file and blocks crypto
buys unless it is fresh and says the coin is above its average. If anything
fails, the old file is left alone (and goes stale, which blocks buys).
"""
import csv
import io
import json
import sys
import time
import urllib.request
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "risk" / "crypto_signal.json"
LIMITS = json.loads((ROOT / "risk" / "limits.json").read_text())
BASE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/data/spot"


def get(url):
    for i in range(5):
        try:
            return urllib.request.urlopen(url, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (i + 1))
        except Exception:
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"could not fetch {url}")


def rows_from_zip(blob):
    z = zipfile.ZipFile(io.BytesIO(blob))
    for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))):
        if r and r[0].isdigit():
            t = int(r[0])
            t = t // 1000 if t > 10**14 else t  # microseconds or milliseconds
            yield datetime.fromtimestamp(t / 1000, timezone.utc).date(), float(r[4])


def closes(pair, today):
    out = {}
    first_month = (today.replace(day=1) - timedelta(days=75)).replace(day=1)
    m = first_month
    while m < today.replace(day=1):  # whole months, from the monthly archive
        blob = get(f"{BASE}/monthly/klines/{pair}/1d/{pair}-1d-{m:%Y-%m}.zip")
        nxt = (m + timedelta(days=32)).replace(day=1)
        if blob:
            out.update(rows_from_zip(blob))
        else:  # monthly archive not published yet (early in a month): use daily files
            d = m
            while d < nxt:
                day_blob = get(f"{BASE}/daily/klines/{pair}/1d/{pair}-1d-{d:%Y-%m-%d}.zip")
                if day_blob:
                    out.update(rows_from_zip(day_blob))
                d += timedelta(days=1)
        m = nxt
    d = today.replace(day=1)
    while d < today:  # this month, day by day (each file appears the next day)
        if d not in out:
            blob = get(f"{BASE}/daily/klines/{pair}/1d/{pair}-1d-{d:%Y-%m-%d}.zip")
            if blob:
                out.update(rows_from_zip(blob))
        d += timedelta(days=1)
    return dict(sorted(out.items()))


def main():
    cfg = LIMITS["crypto"]
    n = cfg["signal_sma_days"]
    today = datetime.now(timezone.utc).date()
    result = {}
    for c in cfg["allowed_symbols"]:
        series = closes(f"{c}USDT", today)
        days = sorted(series)
        if len(days) < n or (today - days[-1]).days > 3:
            print(f"{c}: not enough recent data ({len(days)} days, last {days[-1] if days else None})",
                  file=sys.stderr)
            return 1
        last = days[-n:]
        sma = sum(series[d] for d in last) / n
        close = series[days[-1]]
        result[c] = {"as_of": days[-1].isoformat(), "close": round(close, 2),
                     f"sma{n}": round(sma, 2), "above": close > sma}
    tz = ZoneInfo(LIMITS.get("timezone", "America/New_York"))
    doc = {"generated_at": datetime.now(tz).isoformat(timespec="seconds"),
           "source": "Binance daily closes (USDT), last complete UTC day",
           "rule": f"buy when close > {n}-day average, sell when below", "coins": result}
    OUT.write_text(json.dumps(doc, indent=2) + "\n")
    print(json.dumps(doc, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
