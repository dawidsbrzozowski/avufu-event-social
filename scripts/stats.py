"""Statystyki rolek IG (tylko odczyt). Uzycie: python scripts/stats.py
Env: IG_TOKEN, IG_USER_ID."""
import json, os, urllib.request, urllib.parse
G = "https://graph.facebook.com/v23.0"
T, U = os.environ["IG_TOKEN"], os.environ["IG_USER_ID"]
def get(path, **p):
    p["access_token"] = T
    try:
        return json.load(urllib.request.urlopen(f"{G}/{path}?{urllib.parse.urlencode(p)}"))
    except urllib.error.HTTPError as e:
        return {"error": e.read().decode()[:200]}
media = get(f"{U}/media", fields="id,caption,media_product_type,permalink,timestamp,like_count,comments_count", limit=100).get("data", [])
rows = []
for m in media:
    if m.get("media_product_type") != "REELS":
        continue
    ins = get(f"{m['id']}/insights", metric="views,reach,shares,saved,total_interactions")
    v = {d["name"]: d["values"][0]["value"] for d in ins.get("data", [])}
    rows.append((v.get("views", -1), m["timestamp"][:10], v.get("reach"), m.get("like_count"),
                 m.get("comments_count"), v.get("shares"), v.get("saved"),
                 (m.get("caption") or "").split("\n")[0][:60], m["permalink"], ins.get("error", "")))
rows.sort(reverse=True)
print("WYSWIETLENIA | data | zasieg | lajki | kom | udost | zapis | caption | link")
for r in rows:
    print(" | ".join(str(x) for x in r))
