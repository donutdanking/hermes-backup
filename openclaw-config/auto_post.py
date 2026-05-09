#!/usr/bin/env python3
"""auto_post.py — Publish scheduled articles to WordPress + RankMath SEO.
System crontab: 0 7,19 * * * /.../venv/bin/python /.../auto_post.py"""

import os, sys, re, json, subprocess, logging
from pathlib import Path
from datetime import datetime, date
from collections import defaultdict

BASE = Path(__file__).parent.parent
sys.path.insert(0, str(BASE))
os.chdir(BASE)

from dotenv import load_dotenv; load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s", filename=BASE/"logs"/"auto_post.log")
log = logging.getLogger("auto_post")

# --- creds ---
SHEET_ID = "16Nt9_ADzsdoq4VPaWiv9a2k1oFQQFzaZ0xlOzebrdko"
GOG_ACC = "openclaw-drive@pure-fold-493713-s2.iam.gserviceaccount.com"
WP_URL = "https://bawangmerahindo.com/wp-json/wp/v2"
WP_USER = "adminwebex01"
WP_PASS = "Opz4 J5Ub M6C1 2xeh uHEG NNYp"
CAT_NEWS = 64

# GitHub PAT from git remote URL
_GIT_REMOTE = "/home/Danking/.openclaw/workspace-copywriting/bawang-merah-articles/.git/config"
_GH_TOKEN = ""
if os.path.isfile(_GIT_REMOTE):
    cfg = open(_GIT_REMOTE).read()
    m = re.search(r'https://[^:]+:(github_pat_[^@]+)@', cfg)
    if m: _GH_TOKEN = m.group(1)

# Telegram
_TG_BOT = "8648196148:AAGTgKQjehujBegka9PjOeTil63Dw-mU3f8"
_TG_CHAT = "795087652"

GH_REPO = "donutdanking/bawang-merah-articles"

def sh(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30, **kw)
    if r.returncode != 0: log.warning(f"sh err: {cmd[0]} → {r.stderr[:200]}")
    return r.stdout.strip()

def gog(args):
    return sh(["gog", "--account", GOG_ACC] + args)

def gh_api(method, path, data=None):
    import requests
    url = f"https://api.github.com/repos/{GH_REPO}/{path}"
    h = {"Authorization": f"Bearer {_GH_TOKEN}", "Accept": "application/vnd.github.v3+json"}
    r = requests.request(method, url, headers=h, json=data, timeout=30)
    return r.json()

def wp_req(method, ep, data=None):
    import requests
    r = requests.request(method, f"{WP_URL}/{ep}", auth=(WP_USER, WP_PASS),
        headers={"User-Agent":"BMCP-AutoPost/1.0"}, json=data, timeout=30)
    return r.json()

def tg_notify(text):
    """Send Telegram notification."""
    import requests
    url = f"https://api.telegram.org/bot{_TG_BOT}/sendMessage"
    try:
        r = requests.post(url, json={"chat_id": _TG_CHAT, "text": text, "parse_mode": "HTML"}, timeout=10)
        log.info(f"Telegram: {r.status_code}")
    except Exception as e:
        log.warning(f"Telegram fail: {e}")

def main():
    today = str(date.today())
    hr = datetime.now().hour
    target_time = "07:00" if hr == 7 else "19:00"
    log.info(f"⏰ AutoPost {today} {target_time}")

    # 1. Baca Calendar sheet
    raw = gog(["sheet", "read", SHEET_ID, "Calendar!A:H", "--plain"])
    rows = [r for r in raw.strip().split("\n") if r.strip()]
    if not rows:
        log.info("No calendar data")
        return "no calendar data"

    # Parse headers
    hdr = rows[0].lower().split("\t")
    col = {hdr[i]: i for i in range(len(hdr))}
    req_cols = ["date", "title", "platform", "status", "assigned to", "language", "notes", "post time (wib)"]
    for c in req_cols:
        if c not in col:
            log.error(f"Missing column: {c} in {list(col.keys())}")
            return f"missing col {c}"

    posted = []
    for row in rows[1:]:
        cells = row.split("\t")
        if len(cells) <= max(col.values()): continue
        d = cells[col["date"]].strip()
        t = cells[col["post time (wib)"]].strip()
        st = cells[col["status"]].strip().lower()
        if d == today and t.lstrip("0") == target_time.lstrip("0") and st == "scheduled":
            title = cells[col["title"]].strip()
            lang = cells[col["language"]].strip().lower()
            notes = cells[col["notes"]].strip() if "notes" in col else ""
            posted.append({"title": title, "lang": lang, "notes": notes, "raw": row})

    if not posted:
        log.info(f"No posts scheduled for {today} {target_time}")
        return f"no posts at {target_time}"

    results = []
    for p in posted:
        log.info(f"Processing: {p['title']}")
        try:
            # 2. Find .md file on GitHub (match by article # + language)
            art_match = re.search(r'[Aa]rt(?:ikel|icle)\s*#?(\d+)', p.get("notes", ""))
            art_num = art_match.group(1) if art_match else None
            lang = p.get("lang", "id").lower()[:2]

            md_name = None
            if art_num:
                expected = f"artikel-{art_num}-{lang}"
                files = gh_api("GET", "git/trees/main?recursive=1")
                if "tree" in files:
                    for f in files["tree"]:
                        if f["path"].endswith(".md") and expected in f["path"].lower():
                            md_name = f["path"]
                            break

            if not md_name:
                log.error(f"Cannot find .md on GitHub for: {p['title']} (art#{art_num} lang={lang})")
                results.append({"title": p["title"], "status": "error", "error": "no md file"})
                continue

            # 3. Fetch .md content
            content = gh_api("GET", f"contents/{md_name}")
            if "content" not in content:
                log.error(f"Cannot fetch {md_name}")
                results.append({"title": p["title"], "status": "error", "error": "fetch failed"})
                continue

            import base64
            md_text = base64.b64decode(content["content"]).decode("utf-8")

            # 4. Convert MD to HTML
            import markdown
            html = markdown.markdown(md_text, extensions=["extra"])

            # 5. Extract excerpt (skip intro line)
            plain = re.sub(r'<[^>]+>', ' ', html)
            plain = re.sub(r'\s+', ' ', plain).strip()
            lines = [l.strip() for l in plain.split('.') if len(l.strip()) > 30]
            excerpt = ""
            for l in lines:
                if "bawang merah indo" not in l.lower()[:40] and "oleh:" not in l.lower()[:10] and "by:" not in l.lower()[:5]:
                    excerpt = l[:155]
                    if len(l) > 155: excerpt += "..."
                    break
            if not excerpt:
                excerpt = plain[:155] + ("..." if len(plain) > 155 else "")

            # 6. Post to WordPress
            slug = re.sub(r'[^a-z0-9-]', '', p["title"].lower().replace(" ", "-")[:60]) + f"-{p['lang']}"
            post_data = {
                "title": p["title"],
                "content": html,
                "excerpt": excerpt,
                "status": "publish",
                "categories": [CAT_NEWS],
                "slug": slug,
            }
            result = wp_req("POST", "posts", post_data)

            if "id" not in result:
                log.error(f"WP post failed: {result.get('message','?')}")
                results.append({"title": p["title"], "status": "error", "error": result.get("message","?")})
                continue

            post_id = result["id"]
            post_url = result.get("link", "?")
            log.info(f"✅ Posted: {p['title']} → {post_url} (ID {post_id})")

            # 7. Set RankMath SEO
            seo_title = p["title"][:55]
            seo_title += (" | Bawang Merah Indonesia" if p["lang"] == "id" else " | Indonesian Shallot Supplier")
            rm_data = {"objectType": "post", "objectID": str(post_id), "meta": {"title": seo_title[:60], "description": excerpt[:160], "robots": "index"}}
            import requests as req
            rm_resp = req.post(f"https://bawangmerahindo.com/wp-json/rankmath/v1/updateMeta",
                auth=(WP_USER, WP_PASS), json=rm_data,
                headers={"User-Agent": "BMCP-AutoPost/1.0"}, timeout=15)
            log.info(f"   RankMath: {rm_resp.status_code}")

            # 8. Update Calendar → Published
            idx = rows.index(p["raw"])
            gog(["sheet", "update", SHEET_ID, f"Calendar!D{idx+1}", "Published"])

            # 9. Update Published sheet
            row_data = f"{p['title']}|Blog|{post_url}|{today}|{p['lang'].upper()}|Auto-published"
            gog(["sheet", "append", SHEET_ID, "Published!A:F", row_data])

            # 10. Notify Telegram
            emoji = "🇮🇩" if p["lang"] == "id" else "🇬🇧"
            tg_notify(
                f"<b>✅ Artikel Terposting</b>\n"
                f"{emoji} {p['title']}\n"
                f"🔗 <a href='{post_url}'>{post_url}</a>\n"
                f"🕐 {target_time} WIB"
            )

            results.append({"title": p["title"], "url": post_url, "status": "ok"})

        except Exception as e:
            log.error(f"Error posting {p['title']}: {e}")
            results.append({"title": p["title"], "status": "error", "error": str(e)[:100]})

    # Summary
    ok = sum(1 for r in results if r["status"] == "ok")
    fail = sum(1 for r in results if r["status"] == "error")
    msg = f"AutoPost {today} {target_time}: {ok} ok, {fail} fail"
    log.info(msg)
    print(msg)
    for r in results:
        print(f"  {r['status']}: {r['title']}")
    return msg

if __name__ == "__main__":
    main()
