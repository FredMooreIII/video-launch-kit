#!/usr/bin/env python3
"""Make a calendar (.ics) file of posting reminders. No extra packages needed.

Usage: python3 make_ics.py events.json OUT.ics [--tz America/New_York] [--remind 15] [--id VIDEO_FOLDER_NAME]

--id keeps each reminder's identity stable, so opening a re-made file updates the reminders instead of adding duplicates.
Each event's "key" (optional) does the same per event; it defaults to the title.

events.json: a list of {"title": "...", "start": "2026-12-04 12:00", "minutes": 15, "description": "..."}
Times are local to --tz.
"""
import hashlib, json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

def esc(s):
    return str(s).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\r", "").replace("\n", "\\n")

def fold(line):
    # RFC 5545: lines longer than 75 octets continue on the next line with a leading space
    out, b = [], line.encode("utf-8")
    while len(b) > 75:
        cut = 75
        while (b[cut] & 0xC0) == 0x80:  # don't split a UTF-8 character
            cut -= 1
        out.append(b[:cut].decode("utf-8")); b = b" " + b[cut:]
    out.append(b.decode("utf-8"))
    return "\r\n".join(out)

def main():
    args = sys.argv[1:]
    if len(args) < 2: sys.exit(__doc__)
    tz = args[args.index("--tz") + 1] if "--tz" in args else None
    remind = int(args[args.index("--remind") + 1]) if "--remind" in args else 15
    run_id = args[args.index("--id") + 1] if "--id" in args else Path(args[1]).stem
    events = json.loads(Path(args[0]).expanduser().read_text(encoding="utf-8"))  # ~ allowed
    out_path = Path(args[1]).expanduser()
    now = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")  # utcnow() warns on Python 3.12
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Video Launch Kit//Posting Plan//EN", "CALSCALE:GREGORIAN"]
    zone = None
    if tz:
        try:
            from zoneinfo import ZoneInfo
            zone = ZoneInfo(tz)
        except Exception:
            zone = None  # unknown zone or no tz database: fall back to a TZID label
            print(f"Note: no time zone data for {tz} (Windows needs: pip install tzdata). Times are labeled, not converted.")
    seen = {}
    for e in events:
        k = e.get("key", e["title"]); seen[k] = seen.get(k, 0) + 1
        if seen[k] > 1: k = f"{k} #{seen[k]}"  # same title twice must not share a calendar ID
        start = datetime.strptime(e["start"], "%Y-%m-%d %H:%M")
        end = start + timedelta(minutes=int(e.get("minutes", 15)))
        if zone:
            # store in UTC so every calendar app shows the right local time
            start = start.replace(tzinfo=zone).astimezone(timezone.utc)
            end = end.replace(tzinfo=zone).astimezone(timezone.utc)
            fmt = lambda d: d.strftime("%Y%m%dT%H%M%SZ"); when = ":"
        else:
            fmt = lambda d: d.strftime("%Y%m%dT%H%M%S")
            when = (f";TZID={tz}:" if tz else ":")
        L += ["BEGIN:VEVENT", f"UID:{hashlib.sha1((run_id + '|' + k).encode()).hexdigest()}@video-launch-kit", f"DTSTAMP:{now}",
              f"DTSTART{when}{fmt(start)}", f"DTEND{when}{fmt(end)}",
              "SUMMARY:" + esc(e["title"]), "DESCRIPTION:" + esc(e.get("description", "")),
              "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:" + esc(e["title"]), f"TRIGGER:-PT{remind}M", "END:VALARM",
              "END:VEVENT"]
    L.append("END:VCALENDAR")
    with open(out_path, "w", encoding="utf-8", newline="") as fh:  # newline="" keeps the \r\n (works on Python 3.9, the Mac default)
        fh.write("\r\n".join(fold(x) for x in L) + "\r\n")
    print(f"{len(events)} reminders -> {out_path}")

if __name__ == "__main__":
    main()
