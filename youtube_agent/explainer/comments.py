"""The Anatomy Unfolded: comments as the channel, same way as Health Support Studio (owner, 3 Nov 2026).

    python -m youtube_agent.explainer.comments comment   # ONE comment on every public video + Short (pin it in Studio)
    python -m youtube_agent.explainer.comments inbox     # new viewer comments -> explainer_queue/comment_inbox.json
    python -m youtube_agent.explainer.comments reply     # posts explainer_queue/reply_jobs.json

Full videos: the day's question first, then the series playlist, the previous part and the subscribe link.
Shorts: the full-video link first (only once the full video is public), then the question.
Replies are written in the daily check (never personal medical advice; emergencies -> local emergency number;
spam/insults skipped) and posted by the 'reply' mode. The YouTube API cannot pin comments: pin them in Studio."""
import datetime as dt
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from googleapiclient.discovery import build

from .. import comment_replies as CR
from ..uploader import _credentials

QDIR = Path(__file__).resolve().parents[2] / "explainer_queue"
QUEUE, DONE = QDIR / "queue.json", QDIR / "comments_posted.json"
MAX_PER_DAY = 20
QUESTIONS = {
    "heart_anatomy_v2": "Your heart has 4 chambers and 4 valves. Which part surprised you most?",
    "heart_physiology": "Put your hand on your chest: that lub-dub is your valves snapping shut. Did you know that before?",
    "heart_electrical": "Did you know your heart has its own pacemaker? Which part of the ECG do you find hardest?",
    "heart_attack": "Do you know all the heart attack warning signs? Share this with someone who should.",
    "blood_vessels": "Arteries vs veins: which difference surprised you most?",
    "blood_pressure": "Do you know your own blood pressure numbers? When did you last check them?",
    "high_blood_pressure": "Why do you think so many people with high blood pressure don't know they have it?",
    "heart_failure": "Did you know heart failure doesn't mean the heart has stopped? What else would you like explained?",
    "arrhythmia": "Have you ever felt your heart skip a beat? Tell us below.",
    "heart_valves": "Have you ever been told you have a heart murmur? Ask us anything about heart valves.",
    "lung_anatomy": "Did you know your right lung has 3 lobes but your left has only 2? What surprised you most?",
    "asthma": "Do you or someone you know have asthma? What's your biggest trigger? (Educational only: always follow your doctor's asthma plan.)",
    "pneumonia": "Did you know pneumonia makes your air sacs fill with fluid, like a wet sponge? Have you had your flu or pneumonia vaccine? (Educational only, not medical advice.)",
    "copd": "Did you know smoke from indoor cooking fires is a major cause of COPD in many countries? Share this with someone who smokes. (Educational only, not medical advice.)",
    "how_breathing_works": "Put a hand on your belly and breathe in slowly. Feel it move out? That's your diaphragm moving down. What else should we explain?",
}
SERIES = {"Cardiovascular System": ["heart_anatomy_v2", "heart_physiology", "heart_electrical", "heart_attack", "blood_vessels",
                                    "blood_pressure", "high_blood_pressure", "heart_failure", "arrhythmia", "heart_valves"],
          "Respiratory System": ["lung_anatomy", "how_breathing_works", "asthma", "pneumonia", "copd"]}


def _q(eid):
    return f"💬 {QUESTIONS.get(eid, 'What would you like us to explain next?')} Tell us below 👇"


def texts(queue, sub, playlists):
    ids = {q["id"]: q.get("youtube_id") for q in queue}
    out = {}
    for q in queue:
        vid = q.get("youtube_id")
        if not vid:
            continue
        eid = q["id"].split("_short")[0]
        if q["kind"] == "video":
            lines = [_q(eid), ""]
            for name, eps in SERIES.items():
                if eid in eps:
                    n = eps.index(eid) + 1
                    lines.append(f"This is part {n} of our {name} series.")
                    if playlists.get(name.lower()):
                        lines.append(f"▶ Watch the whole series in order: https://www.youtube.com/playlist?list={playlists[name.lower()]}")
                    if n > 1 and ids.get(eps[n - 2]):
                        lines.append(f"⏮ Previous part: https://youtu.be/{ids[eps[n - 2]]}")
            lines += [f"🔔 Subscribe for a new body explainer every day: {sub}", "Educational only, not medical advice."]
            out[vid] = "\n".join(lines)
        elif ids.get(eid):
            out[vid] = (f"▶ Watch the full video here: https://youtu.be/{ids[eid]}\n\n{_q(eid)}\n\n"
                        f"🔔 Subscribe for a new body explainer every day: {sub}")
    return out


def comment():
    yt = build("youtube", "v3", credentials=_credentials(), cache_discovery=False)
    channel = yt.channels().list(part="id", mine=True).execute()["items"][0]["id"]
    sub = f"https://www.youtube.com/channel/{channel}?sub_confirmation=1"
    queue = json.loads(QUEUE.read_text())
    done = json.loads(DONE.read_text()) if DONE.exists() else {}
    today = dt.datetime.now(ZoneInfo("America/Los_Angeles")).date().isoformat()
    budget = done.pop("_budget", {})
    used = budget.get("used", 0) if budget.get("day") == today else 0
    todo = {v: t for v, t in texts(queue, sub, CR_playlists(yt)).items() if v not in done}
    # a Short's comment waits until its full video is public, so the link works
    public = CR_public(yt, list(todo) + [q["youtube_id"] for q in queue if q["kind"] == "video" and q.get("youtube_id")])
    long_of = {q["youtube_id"]: next((x["youtube_id"] for x in queue if x["id"] == q["id"].split("_short")[0]), None)
               for q in queue if q["kind"] == "short" and q.get("youtube_id")}
    posted = 0
    for vid, text in todo.items():
        if vid not in public or (vid in long_of and long_of[vid] not in public):
            continue
        if used + posted >= MAX_PER_DAY:
            print("  (Today's comment budget is used; the rest go next run.)")
            break
        try:
            cid = yt.commentThreads().insert(part="snippet", body={"snippet": {
                "videoId": vid, "topLevelComment": {"snippet": {"textOriginal": text}}}}).execute()["id"]
            done[vid] = {"id": cid}
            posted += 1
            print(f"  Commented on https://youtu.be/{vid}")
        except Exception as e:
            print(f"  (Could not comment on {vid}: {e})")
    done["_budget"] = {"day": today, "used": used + posted}
    DONE.write_text(json.dumps(done, indent=2) + "\n")
    print(f"Posted {posted} comment(s); {len(todo) - posted} waiting (not public yet).")


def CR_public(yt, ids):
    from ..yt_comments import _public
    return _public(yt, ids)


def CR_playlists(yt):
    from ..yt_comments import _playlists
    return _playlists(yt)


def _setup_replies():
    CR.INBOX, CR.JOBS, CR.DONE = QDIR / "comment_inbox.json", QDIR / "reply_jobs.json", QDIR / "comments_replied.json"
    queue = json.loads(QUEUE.read_text())
    CR._titles = lambda: {q["youtube_id"]: q["title"] for q in queue if q.get("youtube_id")}


def scopes():
    """Show which permissions the saved YouTube login (RRS_YOUTUBE_REFRESH_TOKEN) has - no secret is printed."""
    import urllib.request
    creds = _credentials()
    with urllib.request.urlopen(f"https://oauth2.googleapis.com/tokeninfo?access_token={creds.token}") as r:
        info = json.loads(r.read())
    have = info.get("scope", "").split()
    print("Permissions on the saved YouTube login:")
    for sc_ in have:
        print("  -", sc_)
    ok = "https://www.googleapis.com/auth/youtube.force-ssl" in have
    print("COMMENTS ALLOWED" if ok else "COMMENTS NOT ALLOWED: the token lacks youtube.force-ssl (make a new one with all 3 scopes)")


def stats():
    """Read-only: subscribers, total views and every upload's views/likes/comments, plus Analytics if the login allows it."""
    import re
    yt = build("youtube", "v3", credentials=_credentials(), cache_discovery=False)
    ch = yt.channels().list(part="statistics,contentDetails,snippet", mine=True).execute()["items"][0]
    st = ch["statistics"]
    print(f"CHANNEL {ch['snippet']['title']}: {st.get('subscriberCount')} subscribers, {st.get('viewCount')} views, {st.get('videoCount')} videos")
    up, ids, tok = ch["contentDetails"]["relatedPlaylists"]["uploads"], [], None
    while True:
        r = yt.playlistItems().list(part="contentDetails", playlistId=up, maxResults=50, pageToken=tok).execute()
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        tok = r.get("nextPageToken")
        if not tok:
            break
    rows = []
    for k in range(0, len(ids), 50):
        for v in yt.videos().list(part="snippet,statistics,contentDetails,status", id=",".join(ids[k:k + 50])).execute()["items"]:
            d = v["contentDetails"]["duration"]
            sec = sum(int(n or 0) * m for n, m in zip(re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d).groups(), (3600, 60, 1)))
            s_ = v["statistics"]
            rows.append((v["snippet"]["publishedAt"][:10], v["status"]["privacyStatus"], sec, int(s_.get("viewCount", 0)),
                         int(s_.get("likeCount", 0)), int(s_.get("commentCount", 0)), v["id"], v["snippet"]["title"][:70]))
    rows.sort()
    print("date       status   len  views likes comm id          title")
    for r_ in rows:
        print(f"{r_[0]} {r_[1][:7]:7} {r_[2]:4} {r_[3]:6} {r_[4]:5} {r_[5]:4} {r_[6]} {r_[7]}")
    try:
        ya = build("youtubeAnalytics", "v2", credentials=_credentials(), cache_discovery=False)
        end, start = dt.date.today().isoformat(), (dt.date.today() - dt.timedelta(days=90)).isoformat()
        q = lambda **kw: ya.reports().query(ids="channel==MINE", startDate=start, endDate=end, **kw).execute()
        r = q(metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,subscribersLost")
        print("ANALYTICS 90d", r["columnHeaders"] and [c["name"] for c in r["columnHeaders"]], r.get("rows"))
        r = q(metrics="views,averageViewPercentage,subscribersGained", dimensions="video", sort="-views", maxResults=30)
        print("TOP VIDEOS (video, views, avg%, subs):"); [print("  ", x) for x in r.get("rows", [])]
        r = q(metrics="views", dimensions="insightTrafficSourceType", sort="-views")
        print("TRAFFIC SOURCES:", r.get("rows"))
        r = q(metrics="views", dimensions="country", sort="-views", maxResults=8)
        print("COUNTRIES:", r.get("rows"))
    except Exception as e:
        print("ANALYTICS NOT AVAILABLE on this login:", str(e)[:200])


def retitle():
    """Owner (19 Dec 2026): rename weak titles from explainer_queue/retitle_jobs.json {youtube_id: new title}.
    Old titles are saved in retitle_done.json so any change can be undone; description, tags and category are kept."""
    jobs_f, done_f = QDIR / "retitle_jobs.json", QDIR / "retitle_done.json"
    jobs = json.loads(jobs_f.read_text()) if jobs_f.exists() else {}
    done = json.loads(done_f.read_text()) if done_f.exists() else {}
    yt = build("youtube", "v3", credentials=_credentials(), cache_discovery=False)
    for vid, title in jobs.items():
        if done.get(vid, {}).get("new") == title:
            continue
        items = yt.videos().list(part="snippet", id=vid).execute().get("items", [])
        if not items:
            print("not found", vid); continue
        sn = items[0]["snippet"]
        old = sn["title"]
        body = {"id": vid, "snippet": {"title": title, "description": sn.get("description", ""), "categoryId": sn["categoryId"],
                                       "tags": sn.get("tags", []), "defaultLanguage": sn.get("defaultLanguage", "en")}}
        if not sn.get("defaultLanguage"):
            body["snippet"].pop("defaultLanguage")
        yt.videos().update(part="snippet", body=body).execute()
        done[vid] = {"old": done.get(vid, {}).get("old", old), "new": title}
        print(f"{vid}: {old}  ->  {title}")
        done_f.write_text(json.dumps(done, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "scopes":
        scopes()
    elif mode == "retitle":
        retitle()
    elif mode == "stats":
        stats()
    elif mode == "comment":
        comment()
    else:
        _setup_replies()
        {"inbox": CR.inbox, "reply": CR.reply}[mode]()
