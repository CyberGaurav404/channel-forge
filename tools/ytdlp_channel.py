#!/usr/bin/env python3
# ytdlp_channel.py - channel snapshot via yt-dlp, no YouTube API key needed.
# Output matches channel-forge's channel.json schema, so it feeds `research` directly.
#
#   python3 ytdlp_channel.py "https://www.youtube.com/@handle/videos" --limit 30
#   python3 ytdlp_channel.py "@handle" --limit 12 --out my_channel.json
#
# Metadata only: no video is downloaded.
import argparse
import json
import subprocess
import sys


def fetch(url, limit):
    cmd = ["yt-dlp", "--flat-playlist", "--dump-single-json",
           "--playlist-end", str(limit), "--no-warnings", url]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        sys.stderr.write((p.stderr or "")[-600:])
        raise SystemExit("yt-dlp failed")
    return json.loads(p.stdout)

def convert(d, limit):
    entries = (d.get("entries") or [])[:limit]
    vids = []
    for e in entries:
        if not isinstance(e, dict):
            continue
        vids.append({
            "id": e.get("id") or "",
            "title": e.get("title") or "",
            "published": "",
            "duration_seconds": int(e.get("duration") or 0),
            "views": int(e.get("view_count") or 0),
            "likes": 0,
            "comments": 0,
        })
    handle = d.get("uploader_id") or ""
    if not handle.startswith("@"):
        handle = "@" + handle.lstrip("@") if handle else ""
    return {
        "id": d.get("channel_id") or d.get("id") or "",
        "title": d.get("channel") or d.get("uploader") or d.get("title") or "",
        "handle": handle,
        "description": (d.get("description") or "")[:2000],
        "subscribers": int(d.get("channel_follower_count") or 0),
        "video_count": len(vids),
        "total_views": sum(v["views"] for v in vids),
        "country": "",
        "keywords": d.get("tags") or [],
        "videos": vids,
        "source": "yt-dlp",
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("channel")
    ap.add_argument("--limit", type=int, default=30)
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    url = a.channel
    if not url.startswith("http"):
        h = url if url.startswith("@") else "@" + url
        url = f"https://www.youtube.com/{h}/videos"
    elif not url.rstrip("/").endswith(("videos", "shorts", "streams")):
        url = url.rstrip("/") + "/videos"
    ch = convert(fetch(url, a.limit), a.limit)
    out = a.out or f"{ch['handle'].lstrip('@') or 'channel'}_channel.json"
    with open(out, "w", encoding="utf-8") as handle:
        json.dump(ch, handle, ensure_ascii=False, indent=1)
    print("wrote", out, "|", ch["title"], "|", ch["subscribers"], "subs |", len(ch["videos"]), "videos")

if __name__ == "__main__":
    main()
