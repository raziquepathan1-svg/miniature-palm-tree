"""Post The Anatomy Unfolded's Shorts as Reels on Instagram + Facebook (2 a day: 12 PM and 9 PM India time).

Run a few minutes after each Short goes public on YouTube. Posts the newest Short that is due, public on YouTube
and not posted yet (explainer_queue/social_posted.json). Captions come from the queue item's "social_caption"
(keyword line + hook + hashtags, owner's tag rule). Reuses the tested Restore Remake Studio Meta code.

    python -m youtube_agent.explainer.social_post            # post the due Short
    python -m youtube_agent.explainer.social_post --check    # test the connection, posts nothing
"""
import datetime as dt
import json
import sys
from pathlib import Path

from .. import social as S

QDIR = Path(__file__).resolve().parents[2] / "explainer_queue"
QUEUE, POSTED = QDIR / "queue.json", QDIR / "social_posted.json"
AI_NOTE = "🤖 Narrated with an AI voice."
CHANNEL = "https://www.youtube.com/@theanatomyunfolded"


def due_short(queue, posted, now):
    shorts = [q for q in queue if q["kind"] == "short" and q.get("youtube_id")
              and (q["id"] not in posted or not posted[q["id"]].get("instagram"))   # retry Instagram-only failures
              and dt.datetime.fromisoformat(q["publish_at"].replace("Z", "+00:00")) <= now
              and now - dt.datetime.fromisoformat(q["publish_at"].replace("Z", "+00:00")) < dt.timedelta(hours=8)]
    return max(shorts, key=lambda q: q["publish_at"]) if shorts else None


def build_captions(item, queue, ig_name):
    base = item.get("social_caption") or item["title"].replace(" #Shorts", "")
    text, tags = S._split_hashtags(base) if not item.get("social_caption") else (base, "")
    lines = text.rstrip().split("\n")
    tag_line = lines[-1] if lines and lines[-1].startswith("#") else ""
    body = "\n".join(lines[:-1] if tag_line else lines).rstrip()
    eid = item["id"].split("_short")[0]
    long_ = next((q for q in queue if q["id"] == eid), None)
    fb_body = body.replace("Full video on YouTube: The Anatomy Unfolded (link in bio) 👆",
                           f"▶️ Full video on YouTube: {CHANNEL}")
    if long_ and long_.get("youtube_id") and long_["publish_at"] <= item["publish_at"]:
        fb_body = fb_body.replace(CHANNEL, f"https://youtu.be/{long_['youtube_id']}")
    ig_body = body
    if long_ and long_["publish_at"] > item["publish_at"] and long_["publish_at"] > dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"):   # owner: the full video comes at 3:30 PM - say so on the 12 PM Reel
        fb_body = fb_body.replace(f"▶️ Full video on YouTube: {CHANNEL}",
                                  f"▶️ Full video today at 3:30 PM (India time) on YouTube: {CHANNEL}")
        ig_body = ig_body.replace("Full video on YouTube: The Anatomy Unfolded (link in bio) 👆",
                                  "Full video today at 3:30 PM (India time) on YouTube: The Anatomy Unfolded (link in bio) 👆") + (f"\n👉 Follow @{ig_name} for a new body explainer every day." if ig_name and "Follow" not in body else "")
    if not item.get("social_caption"):   # owner 25 Dec: Reels stand on their own - no YouTube pointer, a question instead
        extra = (f"\n\n{item['_cap']}" if item.get("_cap") else "") + "\n\n👇 Did you know this? Tell us in the comments."
        follow = f"\n👉 Follow @{ig_name} for a new body explainer every day." if ig_name else ""
        fb_body = body + extra + "\n👉 Follow The Anatomy Unfolded for a new body explainer every day."
        ig_body = body + extra + follow
        tags = tags or "#anatomy #physiology #humanbody #medstudent #health"
    fb = f"{fb_body}\n{AI_NOTE}\n\n{tag_line or tags}".strip()
    ig = f"{ig_body}\n{AI_NOTE}\n\n{tag_line or tags}".strip()
    return fb, ig


def main():
    if "--check" in sys.argv:
        return S.check_connection()
    page_id, token, ig_user_id = S._env("META_PAGE_ID"), S._env("META_PAGE_TOKEN"), S._env("IG_USER_ID")
    if not (page_id and token):
        sys.exit("Facebook/Instagram secrets are missing - nothing posted.")
    queue = json.loads(QUEUE.read_text())
    posted = json.loads(POSTED.read_text()) if POSTED.exists() else {}
    run_file = QDIR / "social_run.txt"
    backfill = []
    if run_file.exists():   # a line "backfill: id1,id2" posts those (already public) Shorts that were missed
        for ln in run_file.read_text().splitlines():
            if ln.lower().startswith("backfill:"):
                backfill = [x.strip() for x in ln.split(":", 1)[1].split(",") if x.strip()]
    items = [q for q in queue if q["id"] in backfill and q.get("youtube_id")
             and not (posted.get(q["id"], {}).get("facebook") and posted.get(q["id"], {}).get("instagram"))]
    items.sort(key=lambda q: q["publish_at"])
    one = due_short(queue, posted, dt.datetime.now(dt.timezone.utc))
    if one and one["id"] not in [q["id"] for q in items]:
        items.append(one)
    if not items:
        print("No Short is due right now (or it was already posted).")
        return
    token, _ = S.page_token(page_id, token)
    ig_name = S._graph_field(ig_user_id, "username", token) if ig_user_id else ""
    failed = False
    for item in items:
        if not S.youtube_is_public(item["youtube_id"]):
            print(f"{item['id']}: YouTube Short {item['youtube_id']} is not public yet - not posting.")
            continue
        if not post_one(item, queue, posted, token, page_id, ig_user_id, ig_name):
            failed = True
    if failed:
        sys.exit(1)


IG_VARIANTS = [   # Instagram sometimes refuses a whiteboard video (error 2207076); each variant is a different safe re-encode
    ["-b:v", "3500k", "-minrate", "3500k", "-maxrate", "3500k", "-bufsize", "7000k", "-g", "60", "-profile:v", "main", "-level", "4.0"],
    ["-b:v", "6000k", "-minrate", "6000k", "-maxrate", "6000k", "-bufsize", "12000k", "-g", "30", "-profile:v", "high", "-level", "4.1",
     "-vf", "scale=1080:1920,setsar=1,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"],
    ["-crf", "20", "-maxrate", "8000k", "-bufsize", "16000k", "-g", "48", "-profile:v", "high", "-level", "4.1", "-vf", "fps=30,scale=1080:1920,setsar=1"],
]


def ig_copy(video, variant=0):
    """Instagram rejects some of our very low-bitrate whiteboard videos (error 2207076); a constant-bitrate copy
    (3.5 Mbps, stereo 44.1 kHz) is usually accepted (tested 11 Nov 2026). variant 1/2 are fallbacks tried when it is not."""
    import subprocess, tempfile
    out = Path(tempfile.gettempdir()) / f"ig{variant}_{video.name}"
    try:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30", "-bf", "0",
                        *IG_VARIANTS[variant], "-x264-params", "nal-hrd=cbr" if variant < 2 else "nal-hrd=none", "-c:a", "aac", "-b:a", "128k",
                        "-ar", "44100", "-ac", "2", "-movflags", "+faststart", str(out)], check=True)
        return out
    except Exception as e:
        print(f"  (could not make the Instagram copy, using the original: {e})")
        return video


def post_one(item, queue, posted, token, page_id, ig_user_id, ig_name):
    print(f"== {item['id']}")
    fb_cap, ig_cap = build_captions(item, queue, ig_name)
    video = QDIR / item["file"]
    fbv = QDIR / (Path(item["file"]).stem + "_fb.mp4")   # owner 16 Nov: FB/IG cut (captions, no YouTube-only ending) when it exists
    if fbv.exists():
        video = fbv
    rec = dict(posted.get(item["id"], {"youtube_id": item["youtube_id"]}))
    fb_id = rec.get("facebook")
    if fb_id:
        print(f"Facebook Reel already posted ({fb_id}) - retrying Instagram only")
    else:
        try:
            fb_id = S.post_facebook_reel(video, fb_cap, page_id, token)
            rec["facebook"] = fb_id
            print(f"Facebook Reel posted: {fb_id}")
        except Exception as e:
            print(f"Facebook FAILED: {e}")
    if ig_user_id:
        err = None
        import time
        for rnd in range(2):   # Meta often refuses the first try right after the Facebook post and accepts a retry a few minutes later
            if rnd:
                print("  (waiting 4 minutes, then trying Instagram again)")
                time.sleep(240)
            for variant in range(len(IG_VARIANTS)):
                try:
                    rec["instagram"] = S.post_instagram_reel(ig_copy(video, variant), ig_cap, ig_user_id, token)
                    err = None
                    break
                except Exception as e:
                    err = e
                    print(f"  (Instagram upload round {rnd} variant {variant} failed: {e})")
            if err is None:
                break
        if err is not None:
            print("  (trying the Facebook Reel's video)")
            try:
                if not fb_id:
                    raise RuntimeError("no Facebook Reel to take the video from")
                rec["instagram"] = S.post_instagram_reel_from_url(S.facebook_video_source(fb_id, token), ig_cap, ig_user_id, token)
            except Exception as e2:
                print(f"Instagram FAILED: {e2}")
        if rec.get("instagram"):
            print(f"Instagram Reel posted: {rec['instagram']}")
    if rec.get("facebook") or rec.get("instagram"):
        posted[item["id"]] = rec
        POSTED.write_text(json.dumps(posted, indent=1))
    return bool(rec.get("facebook") and (rec.get("instagram") or not ig_user_id))


VIEWS = QDIR / "social_views.json"


def _metric(url: str, metric: str, token: str):
    """One insights metric; returns a number, or None if Meta does not offer it for this post."""
    try:
        d = S._check(S.requests.get(url, params={"metric": metric, "access_token": token}, timeout=60))
        for row in d.get("data", []):
            vals = row.get("values") or [{}]
            v = vals[0].get("value", row.get("total_value", {}).get("value"))
            if isinstance(v, (int, float)):
                return int(v)
    except Exception:
        return None
    return None


def _first(url: str, metrics: list[str], token: str):
    for m in metrics:
        v = _metric(url, m, token)
        if v is not None:
            return v
    return None


def _fields(obj: str, fields: str, token: str) -> dict:
    try:
        return S._check(S.requests.get(f"{S.GRAPH}/{obj}", params={"fields": fields, "access_token": token}, timeout=60))
    except Exception:
        return {}


def report_views():
    """Read-only: views/reach for every posted Reel + follower counts. Posts nothing."""
    page_id, token, ig_user_id = S._env("META_PAGE_ID"), S._env("META_PAGE_TOKEN"), S._env("IG_USER_ID")
    if not (page_id and token):
        print("View report skipped: secrets missing.")
        return
    token, _ = S.page_token(page_id, token)
    posted = json.loads(POSTED.read_text()) if POSTED.exists() else {}
    page = _fields(page_id, "name,followers_count,fan_count", token)
    ig = _fields(ig_user_id, "username,followers_count,media_count", token) if ig_user_id else {}
    out = {"checked_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
           "facebook_followers": page.get("followers_count", page.get("fan_count")),
           "instagram_followers": ig.get("followers_count"), "reels": {}}
    print(f"\n## Reel views ({out['checked_at']})")
    print(f"Facebook '{page.get('name')}': {out['facebook_followers']} followers | "
          f"Instagram @{ig.get('username')}: {out['instagram_followers']} followers, {ig.get('media_count')} posts\n")
    print("| Reel | FB plays | FB reach | IG views | IG reach | IG likes |")
    print("|---|---|---|---|---|---|")
    for rid, rec in sorted(posted.items()):
        row = {}
        if rec.get("facebook"):
            u = f"{S.GRAPH}/{rec['facebook']}/video_insights"
            row["fb_plays"] = _first(u, ["fb_reels_total_plays", "blue_reels_play_count", "total_video_views"], token)
            row["fb_reach"] = _first(u, ["post_impressions_unique", "total_video_impressions_unique"], token)
        if rec.get("instagram"):
            u = f"{S.GRAPH}/{rec['instagram']}/insights"
            row["ig_views"] = _first(u, ["views", "plays", "ig_reels_aggregated_all_plays_count"], token)
            row["ig_reach"] = _first(u, ["reach"], token)
            row["ig_likes"] = _fields(rec["instagram"], "like_count", token).get("like_count")
        out["reels"][rid] = row
        f = lambda k: "-" if row.get(k) is None else row[k]
        print(f"| {rid} | {f('fb_plays')} | {f('fb_reach')} | {f('ig_views')} | {f('ig_reach')} | {f('ig_likes')} |")
    VIEWS.write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    if "--views" in sys.argv:
        report_views()
    else:
        main()
