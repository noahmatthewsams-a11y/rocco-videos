#!/usr/bin/env python3
"""Find outlier YouTube Shorts for a topic with yt-dlp (free, no API key).

An outlier is a video with far more views than its channel's subscriber count
would predict. Outliers show which ideas, not which big channels, are winning.

Usage:
  python3 find_outliers.py "how traffic lights work" "how things work" \
      --per-query 30 --max-seconds 90 --top 15 --transcripts 3 --out research

Outputs (in --out):
  outliers.json   ranked videos with views, subscribers, outlier score, engagement
  outliers.md     the same as a readable table
  transcripts/    auto-captions (plain text) for the top --transcripts videos
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor


def ytdlp_cmd():
    exe = shutil.which("yt-dlp")
    if exe:
        return [exe]
    try:
        import yt_dlp  # noqa: F401
        return [sys.executable, "-m", "yt_dlp"]
    except ImportError:
        sys.exit("yt-dlp is not installed. Install it free with: pip install yt-dlp")


YT = None


def run_json(args, timeout=120):
    r = subprocess.run(YT + args, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0 or not r.stdout.strip():
        return None
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError:
        return None


def search(query, n, recent):
    prefix = "ytsearchdate" if recent else "ytsearch"
    data = run_json(["--flat-playlist", "-J", f"{prefix}{n}:{query} #shorts"], timeout=180)
    out = []
    for e in (data or {}).get("entries", []) or []:
        vid = e.get("id")
        if vid:
            out.append(vid)
    return out


def details(vid):
    d = run_json(["-J", "--skip-download", "--no-warnings",
                  f"https://www.youtube.com/shorts/{vid}"])
    if not d:
        return None
    return {
        "id": vid,
        "url": f"https://www.youtube.com/shorts/{vid}",
        "title": d.get("title"),
        "channel": d.get("channel") or d.get("uploader"),
        "subscribers": d.get("channel_follower_count"),
        "views": d.get("view_count"),
        "likes": d.get("like_count"),
        "comments": d.get("comment_count"),
        "duration": d.get("duration"),
        "upload_date": d.get("upload_date"),
        "description": (d.get("description") or "")[:300],
    }


def score(v):
    views = v.get("views") or 0
    subs = max(v.get("subscribers") or 0, 1000)
    v["outlier_score"] = round(views / subs, 2)
    eng = (v.get("likes") or 0) + 3 * (v.get("comments") or 0)
    v["engagement_rate_pct"] = round(100 * eng / views, 2) if views else None
    if v.get("upload_date"):
        try:
            age = (dt.date.today() - dt.datetime.strptime(v["upload_date"], "%Y%m%d").date()).days
            v["days_old"] = max(age, 1)
            v["views_per_day"] = int(views / v["days_old"])
        except ValueError:
            pass
    return v


def vtt_to_text(path):
    seen, lines = set(), []
    for line in open(path, encoding="utf-8", errors="ignore"):
        line = re.sub(r"<[^>]+>", "", line).strip()
        if not line or "-->" in line or line.startswith(("WEBVTT", "Kind:", "Language:")):
            continue
        if line not in seen:
            seen.add(line)
            lines.append(line)
    return " ".join(lines)


def transcript(vid, folder):
    os.makedirs(folder, exist_ok=True)
    base = os.path.join(folder, vid)
    subprocess.run(YT + ["--skip-download", "--write-auto-subs", "--write-subs",
                         "--sub-langs", "en.*,en", "--sub-format", "vtt",
                         "-o", base, f"https://www.youtube.com/shorts/{vid}"],
                   capture_output=True, text=True, timeout=120)
    vtts = [f for f in os.listdir(folder) if f.startswith(vid) and f.endswith(".vtt")]
    if not vtts:
        return None
    txt = vtt_to_text(os.path.join(folder, vtts[0]))
    out = base + ".txt"
    with open(out, "w", encoding="utf-8") as f:
        f.write(txt)
    for v in vtts:
        os.remove(os.path.join(folder, v))
    return out


def main():
    global YT
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("queries", nargs="+")
    ap.add_argument("--per-query", type=int, default=30)
    ap.add_argument("--max-seconds", type=int, default=90, help="Shorts only: max duration")
    ap.add_argument("--min-views", type=int, default=50000)
    ap.add_argument("--max-days", type=int, default=0, help="Only videos newer than this (0 = any)")
    ap.add_argument("--recent", action="store_true", help="Search newest uploads first")
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--transcripts", type=int, default=3)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--out", default="research")
    a = ap.parse_args()
    YT = ytdlp_cmd()
    os.makedirs(a.out, exist_ok=True)

    ids = []
    for q in a.queries:
        found = search(q, a.per_query, a.recent)
        print(f"search '{q}': {len(found)} results", file=sys.stderr)
        ids += [i for i in found if i not in ids]
    if not ids:
        sys.exit("No results. YouTube may be blocking requests; try again later or update yt-dlp.")

    with ThreadPoolExecutor(a.workers) as ex:
        vids = [v for v in ex.map(details, ids) if v]
    print(f"details fetched: {len(vids)}/{len(ids)}", file=sys.stderr)

    keep = []
    for v in vids:
        if (v.get("duration") or 0) > a.max_seconds or (v.get("views") or 0) < a.min_views:
            continue
        score(v)
        if a.max_days and v.get("days_old", 10**6) > a.max_days:
            continue
        keep.append(v)
    keep.sort(key=lambda v: v["outlier_score"], reverse=True)
    top = keep[:a.top]

    for v in top[:a.transcripts]:
        v["transcript_file"] = transcript(v["id"], os.path.join(a.out, "transcripts"))

    meta = {"queries": a.queries, "pulled": dt.datetime.now().isoformat(timespec="minutes"),
            "candidates": len(vids), "kept": len(keep)}
    with open(os.path.join(a.out, "outliers.json"), "w") as f:
        json.dump({"method": meta, "videos": top}, f, indent=1)

    rows = ["| # | Title | Channel | Views | Subs | Outlier x | Eng % | Age (d) |",
            "|---|---|---|---|---|---|---|---|"]
    for i, v in enumerate(top, 1):
        title = (v["title"] or "").replace("|", "/")[:70]
        rows.append(f"| {i} | [{title}]({v['url']}) | {v['channel']} | {v['views']:,} | "
                    f"{(v.get('subscribers') or 0):,} | {v['outlier_score']} | "
                    f"{v.get('engagement_rate_pct')} | {v.get('days_old', '')} |")
    with open(os.path.join(a.out, "outliers.md"), "w") as f:
        f.write(f"Queries: {', '.join(a.queries)} · pulled {meta['pulled']}\n\n" + "\n".join(rows) + "\n")
    print(json.dumps({"kept": len(keep), "top": len(top), "out": a.out}))


if __name__ == "__main__":
    main()
