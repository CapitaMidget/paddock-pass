"""Writes site/news.json from a news RSS feed. Runs on GitHub."""
import json, sys, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

FEED = "https://motorsport.com/rss/v8supercars/news/"
SOURCE = "Motorsport.com"

def parse(xml):
    items = []
    for i in ET.fromstring(xml).iter("item"):
        title = (i.findtext("title") or "").strip()
        link = (i.findtext("link") or "").strip()
        if not title or not link.startswith("https://"):
            continue
        try:
            date = parsedate_to_datetime(i.findtext("pubDate")).strftime("%d %b %Y")
        except (TypeError, ValueError):
            date = ""
        items.append([date, title, SOURCE, link])
    return items[:10]

if __name__ == "__main__":
    try:
        req = urllib.request.Request(FEED, headers={"User-Agent": "PaddockPass/0.1"})
        items = parse(urllib.request.urlopen(req, timeout=30).read())
    except Exception as e:
        # The app keeps its built-in headlines if this fails.
        print("::warning::News feed failed:", e)
        items = []
    with open("site/news.json", "w") as f:
        json.dump({"updated": datetime.now(timezone.utc).isoformat(), "items": items}, f)
    print(len(items), "headlines")
