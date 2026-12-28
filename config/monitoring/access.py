"""Nur Zeit, HTTP-Status und Dauer aus den Caddy-Zugriffslogs ausgeben."""
import json
import sys
from datetime import datetime, timezone

for line in sys.stdin:
    try:
        entry = json.loads(line)
        if not entry.get("logger", "").startswith("http.log.access"):
            continue
        stamp = datetime.fromtimestamp(entry["ts"], timezone.utc).isoformat(timespec="seconds")
        print(stamp, int(entry["status"]), f'{float(entry["duration"])*1000:.1f} ms')
    except (ValueError, KeyError, TypeError, AttributeError, OverflowError, OSError):
        continue
