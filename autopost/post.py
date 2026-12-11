"""IQuicker auto-poster: publishes due Reels and Stories from schedule.json through the official Instagram API.

Runs in GitHub Actions. Needs one repository secret:
  IG_TOKEN  - access token for @iquicker.app. Works with both Meta setups:
              * new apps, "API setup with Unified login" (graph.facebook.com), and
              * older apps, "API setup with Instagram login" (graph.instagram.com).
Optional repository variables:
  STORIES   - "0" to skip Story posts (Stories need an Instagram *Business* account).
  DRY_RUN   - "1" to only print what would be posted.
  IG_API    - API version, default v25.0.
"""
import datetime as dt
import json, os, sys, time, urllib.error, urllib.parse, urllib.request

API = os.environ.get("IG_API", "v26.0")
FB_HOST = f"https://graph.facebook.com/{API}"
IG_HOST = f"https://graph.instagram.com/{API}"
HOST = FB_HOST
TOKEN = os.environ.get("IG_TOKEN", "").strip()
REPO = os.environ.get("GITHUB_REPOSITORY", "jagses/iquicker-autopost")
BRANCH = os.environ.get("GITHUB_REF_NAME", "main")
RAW = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/"
DRY = os.environ.get("DRY_RUN") == "1" or not TOKEN
STORIES = os.environ.get("STORIES", "1") != "0"
CATCH_UP = dt.timedelta(hours=int(os.environ.get("CATCH_UP_HOURS", "20")))  # skip anything older than this
MAX_PER_RUN = 2
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "posted.json")


def call(method, path, params=None):
    params = dict(params or {}, access_token=TOKEN)
    url = f"{HOST}/{path}"
    data = None
    if method == "GET":
        url += "?" + urllib.parse.urlencode(params)
    else:
        data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        raise RuntimeError(f"{method} {path} -> HTTP {e.code}: {body}") from None


def account():
    """Find the Instagram account the token is for, and which Meta host to use."""
    global HOST
    try:
        HOST = FB_HOST  # Unified login (new apps)
        data = call("GET", "me/assigned_instagram_accounts").get("data") or []
        if data:
            ig_id = data[0]["id"]; name = data[0].get("username", "")
            if not name:
                try: name = call("GET", ig_id, {"fields": "username"}).get("username", "")
                except RuntimeError: pass
            return ig_id, name
    except RuntimeError as e:
        print(f"(Unified login lookup did not work, trying Instagram login: {str(e)[:160]})")
    HOST = IG_HOST  # Instagram login (older apps)
    me = call("GET", "me", {"fields": "user_id,username"})
    return me.get("user_id") or me.get("id"), me.get("username", "")


def publish(item, ig_id):
    video_url = RAW + urllib.parse.quote(item["video"])
    params = {"media_type": item["type"], "video_url": video_url}
    if item["type"] == "REELS":
        params.update(caption=item.get("caption", ""), share_to_feed="true")
    container = call("POST", f"{ig_id}/media", params)["id"]
    for _ in range(40):  # wait up to ~10 min for Instagram to process the video
        st = call("GET", container, {"fields": "status_code,status"})
        code = st.get("status_code")
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"container {container} {code}: {st.get('status')}")
        time.sleep(15)
    else:
        raise RuntimeError(f"container {container} still processing after 10 minutes")
    media_id = call("POST", f"{ig_id}/media_publish", {"creation_id": container})["id"]
    link = ""
    try:
        link = call("GET", media_id, {"fields": "permalink"}).get("permalink", "")
    except RuntimeError:
        pass
    return media_id, link


def main():
    sched = json.load(open(os.path.join(ROOT, "schedule.json"), encoding="utf-8"))
    log = json.load(open(LOG, encoding="utf-8")) if os.path.exists(LOG) else {}
    now = dt.datetime.now(dt.timezone.utc)
    due = []
    for it in sched:
        if it["id"] in log and it["id"] != "_attempts":
            continue
        if it["type"] == "STORIES" and not STORIES:
            continue
        at = dt.datetime.fromisoformat(it["publish_at"])
        if at > now:
            continue
        if now - at > CATCH_UP:
            log[it["id"]] = {"status": "missed", "checked": now.isoformat()}
            continue
        due.append(it)
    summary = []
    if not due:
        print("Nothing due right now.")
    ig_id = None
    if due and not DRY:
        ig_id, name = account()
        print(f"Posting as @{name} ({ig_id}) via {HOST}")
    for it in due[:MAX_PER_RUN]:
        if DRY:
            print(f"[dry run] would post {it['type']}: {it['title']} ({it['video']})")
            summary.append(f"- dry run: {it['type']} {it['title']}")
            continue
        try:
            media_id, link = publish(it, ig_id)
            log[it["id"]] = {"status": "posted", "media_id": media_id, "permalink": link, "at": dt.datetime.now(dt.timezone.utc).isoformat()}
            print(f"Posted {it['type']}: {it['title']} {link}")
            summary.append(f"- ✅ {it['type']} **{it['title']}** {link}")
        except Exception as e:  # keep going; log the failure so it is visible and not retried forever
            att = log.setdefault("_attempts", {}); att[it["id"]] = fails = att.get(it["id"], 0) + 1
            print(f"FAILED {it['title']}: {e}", file=sys.stderr)
            summary.append(f"- ❌ {it['type']} **{it['title']}**: {e}")
            if fails >= 3 or it["type"] == "STORIES":
                log[it["id"]] = {"status": "failed", "error": str(e)[:500], "fails": fails}
    json.dump(log, open(LOG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    step = os.environ.get("GITHUB_STEP_SUMMARY")
    if step and summary:
        with open(step, "a", encoding="utf-8") as f:
            f.write("### IQuicker auto-poster\n" + "\n".join(summary) + "\n")


if __name__ == "__main__":
    main()
