#!/usr/bin/env python3
"""Builds feed.xml for the 'Skrotzki Poker' podcast.
Usage: python3 build_feed.py https://USER.github.io/REPO
Reads episodes.json; needs ffprobe for durations."""
import json, os, subprocess, sys
from datetime import datetime, timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape

base = sys.argv[1].rstrip("/")
here = os.path.dirname(os.path.abspath(__file__))
eps = json.load(open(os.path.join(here, "episodes.json"), encoding="utf-8"))

def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    s = int(float(out.strip()))
    return f"{s//3600}:{s%3600//60:02d}:{s%60:02d}"

items = []
for e in sorted(eps, key=lambda e: e["n"], reverse=True):
    path = os.path.join(here, "episodes", e["file"])
    when = datetime.strptime(e["date"], "%Y-%m-%d").replace(hour=12, tzinfo=timezone.utc)
    items.append(f"""    <item>
      <title>{e['n']}. {escape(e['title'])}</title>
      <description>{escape(e['desc'])}</description>
      <enclosure url="{base}/episodes/{e['file']}" length="{os.path.getsize(path)}" type="audio/x-m4a"/>
      <guid isPermaLink="false">skrotzki-poker-ep{e['n']:02d}</guid>
      <pubDate>{format_datetime(when)}</pubDate>
      <itunes:duration>{duration(path)}</itunes:duration>
      <itunes:episode>{e['n']}</itunes:episode>
      <itunes:episodeType>full</itunes:episodeType>
      <itunes:explicit>true</itunes:explicit>
    </item>""")

feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Skrotzki Poker</title>
    <link>{base}/</link>
    <atom:link href="{base}/feed.xml" rel="self" type="application/rss+xml"/>
    <language>de</language>
    <description>Skrotzki erzählt von seinen Live-Poker-Sessions, sein Kumpel Dentist kann es nicht fassen. Humorvoll, sarkastisch und ziemlich derb. Mit KI-Stimmen vertont.</description>
    <itunes:author>Skrotzki Poker</itunes:author>
    <itunes:image href="{base}/cover.jpg"/>
    <itunes:category text="Leisure"><itunes:category text="Games"/></itunes:category>
    <itunes:explicit>true</itunes:explicit>
    <itunes:type>serial</itunes:type>
    <itunes:block>Yes</itunes:block>
{chr(10).join(items)}
  </channel>
</rss>
"""
open(os.path.join(here, "feed.xml"), "w", encoding="utf-8").write(feed)
print("feed.xml written with", len(items), "episode(s)")
