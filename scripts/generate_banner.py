#!/usr/bin/env python3
"""Generate an animated profile banner (assets/profile-banner.svg) from live GitHub data.

Run by .github/workflows/update-banner.yml every few hours. Standard library only.
Env: GITHUB_TOKEN (required), GH_USER (optional, defaults to repo owner).
Local preview without network: python scripts/generate_banner.py --mock
"""
import base64, datetime as dt, json, os, sys, urllib.request
from collections import Counter
from xml.sax.saxutils import escape as E

TAGLINE = "AI & ML  |  Data Science  |  Frontend Development"   # edit freely
FOCUS = ["AI/ML", "Frontend Development", "Data Analytics", "Security"]   # pills, edit freely
OUT = "assets/profile-banner.svg"

QUERY = """
query($login:String!){
  user(login:$login){
    login name avatarUrl(size:200)
    followers{totalCount}
    allRepos: repositories(privacy:PUBLIC, ownerAffiliations:OWNER){totalCount}
    repositories(privacy:PUBLIC, ownerAffiliations:OWNER, isFork:false, first:100){
      nodes{stargazerCount primaryLanguage{name}}
    }
    contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
  }
}"""

def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-banner"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data or not data.get("data", {}).get("user"):
        raise SystemExit(f"GraphQL error: {data.get('errors')}")
    u = data["data"]["user"]
    days = [d for w in u["contributionsCollection"]["contributionCalendar"]["weeks"]
            for d in w["contributionDays"]]
    nodes = u["repositories"]["nodes"]
    langs = [n["primaryLanguage"]["name"] for n in nodes if n["primaryLanguage"]]
    avatar = None
    try:
        with urllib.request.urlopen(u["avatarUrl"], timeout=30) as r:
            mime = r.headers.get_content_type()
            avatar = f"data:{mime};base64," + base64.b64encode(r.read()).decode()
    except Exception as e:
        print("avatar fetch failed:", e, file=sys.stderr)
    return dict(login=u["login"], name=u["name"] or u["login"], avatar=avatar,
                followers=u["followers"]["totalCount"], repos=u["allRepos"]["totalCount"],
                stars=sum(n["stargazerCount"] for n in nodes),
                streak=current_streak(days),
                langs=[l for l, _ in Counter(langs).most_common(4)])

def current_streak(days):
    counts = {d["date"]: d["contributionCount"] for d in days}
    day = dt.datetime.now(dt.timezone.utc).date()
    if counts.get(day.isoformat(), 0) == 0:      # today not over yet: don't break the streak
        day -= dt.timedelta(days=1)
    n = 0
    while counts.get(day.isoformat(), 0) > 0:
        n += 1; day -= dt.timedelta(days=1)
    return n

def render(d):
    W, H = 1000, 300
    MONO = "ui-monospace,SFMono-Regular,Consolas,Menlo,'Liberation Mono',monospace"
    SANS = "'Segoe UI',Helvetica,Arial,sans-serif"
    CY, BL, VI, TX, MU = "#22d3ee", "#3b82f6", "#8b5cf6", "#c9d4f0", "#6b7a9f"
    name = E(d["name"]); fs = 62 if len(d["name"]) <= 10 else 48 if len(d["name"]) <= 16 else 38
    tw = int(len(TAGLINE) * 9.6)
    parts = []
    a = parts.append
    a(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{name} — {E(TAGLINE)}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1020"/><stop offset=".55" stop-color="#101a38"/><stop offset="1" stop-color="#241552"/></linearGradient>
<linearGradient id="ac" x1="0" x2="1"><stop offset="0" stop-color="{CY}"/><stop offset=".55" stop-color="{BL}"/><stop offset="1" stop-color="{VI}"/></linearGradient>
<linearGradient id="sw" x1="0" x2="1"><stop offset="0" stop-color="{CY}" stop-opacity="0"/><stop offset=".5" stop-color="{CY}"/><stop offset="1" stop-color="{VI}" stop-opacity="0"/></linearGradient>
<pattern id="gr" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#18224a" stroke-width="1"/></pattern>
<radialGradient id="glow" cx="20%" cy="45%" r="45%"><stop offset="0" stop-color="{CY}" stop-opacity=".16"/><stop offset="1" stop-color="{CY}" stop-opacity="0"/></radialGradient>
<clipPath id="av"><circle cx="112" cy="150" r="60"/></clipPath>
<clipPath id="card"><rect width="{W}" height="{H}" rx="20"/></clipPath>
<clipPath id="type"><rect x="214" y="150" width="{tw}" height="40"><animate attributeName="width" values="0;0;{tw}" keyTimes="0;.12;.45" dur="9s" begin="0s" fill="freeze"/></rect></clipPath>
</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#gr)"/><rect width="{W}" height="{H}" fill="url(#glow)"/>''')
    # floating particles
    for i, (x, y, r, t) in enumerate([(300,250,2,7),(480,40,1.6,9),(620,230,2.2,8),(760,60,1.8,10),(880,250,1.6,7),(180,40,1.4,11),(560,140,1.2,12),(940,130,2,9)]):
        a(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{CY}" opacity=".5"><animate attributeName="cy" values="{y};{y-40};{y}" dur="{t}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".15;.7;.15" dur="{t}s" repeatCount="indefinite"/></circle>')
    # sweeping light along the bottom edge
    a(f'<rect x="-300" y="{H-3}" width="300" height="3" fill="url(#sw)"><animate attributeName="x" values="-300;{W}" dur="5s" repeatCount="indefinite"/></rect>')
    # avatar with rotating rings
    a(f'<g transform="translate(112 150)"><circle r="78" fill="none" stroke="{CY}" stroke-opacity=".55" stroke-dasharray="5 9"><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="24s" repeatCount="indefinite"/></circle>'
      f'<circle r="90" fill="none" stroke="{VI}" stroke-opacity=".45" stroke-dasharray="2 10"><animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="36s" repeatCount="indefinite"/></circle></g>')
    a(f'<circle cx="112" cy="150" r="63" fill="#0b1020" stroke="url(#ac)" stroke-width="3"/>')
    if d["avatar"]:
        a(f'<image href="{d["avatar"]}" x="52" y="90" width="120" height="120" preserveAspectRatio="xMidYMid slice" clip-path="url(#av)"/>')
    else:
        a(f'<text x="112" y="168" text-anchor="middle" font-family="{SANS}" font-size="52" font-weight="700" fill="{CY}">{E(d["name"][:1].upper())}</text>')
    a(f'<g clip-path="url(#av)"><rect x="52" y="90" width="120" height="3" fill="{CY}" opacity=".55"><animate attributeName="y" values="90;208;90" dur="4.5s" repeatCount="indefinite"/></rect></g>')
    # corner brackets
    a(f'<g stroke="{CY}" stroke-width="2" fill="none" opacity=".8"><path d="M20 46V20H46"/><path d="M{W-46} {H-20}H{W-20}V{H-46}"/></g>')
    # text
    a(f'<text x="216" y="86" font-family="{MONO}" font-size="15" fill="{CY}" letter-spacing="1.5">@{E(d["login"])}</text>')
    a(f'<text x="214" y="146" font-family="{SANS}" font-size="{fs}" font-weight="800" fill="#fff">{name}</text>')
    a(f'<text clip-path="url(#type)" x="216" y="180" font-family="{MONO}" font-size="16" fill="{TX}">{E(TAGLINE)}</text>')
    a(f'<rect x="216" y="166" width="9" height="18" fill="{CY}"><animate attributeName="x" values="216;216;{216+tw-8}" keyTimes="0;.12;.45" dur="9s" begin="0s" fill="freeze"/><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>')
    # focus-area pills (2 rows of 2)
    pos = {0: (216, 204), 1: (216 + len(FOCUS[0]) * 8.4 + 30 + 10, 204)} if len(FOCUS) > 1 else {0: (216, 204)}
    row2 = 216
    for i, label in enumerate(FOCUS):
        w = len(label) * 8.4 + 30
        if i < 2:
            x, y = (216, 204) if i == 0 else (216 + len(FOCUS[0]) * 8.4 + 30 + 10, 204)
        else:
            x, y = (row2, 244); row2 += w + 10
        a(f'<g><rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="30" rx="15" fill="{VI}" fill-opacity=".10" stroke="{CY}" stroke-opacity=".55"/>'
          f'<text x="{x+w/2:.0f}" y="{y+20}" text-anchor="middle" font-family="{MONO}" font-size="12.5" font-weight="600" fill="{TX}">{E(label)}</text>'
          f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{.3+i*.06:.2f};{.38+i*.06:.2f}" dur="9s" begin="0s" fill="freeze"/></g>')
    # stats
    a(f'<line x1="690" y1="70" x2="690" y2="236" stroke="#24325c"/>')
    stats = [("REPOS", d["repos"], 730, 118), ("FOLLOWERS", d["followers"], 860, 118),
             ("STARS", d["stars"], 730, 214), ("DAY STREAK", d["streak"], 860, 214)]
    for i, (label, val, sx, sy) in enumerate(stats):
        a(f'<g><text x="{sx}" y="{sy}" font-family="{SANS}" font-size="46" font-weight="800" fill="url(#ac)">{val}</text>'
          f'<text x="{sx+2}" y="{sy+22}" font-family="{MONO}" font-size="11" letter-spacing="2.5" fill="{MU}">{label}</text>'
          f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{.2+i*.07:.2f};{.3+i*.07:.2f}" dur="9s" begin="0s" fill="freeze"/></g>')
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    a(f'<text x="{W-34}" y="{H-14}" text-anchor="end" font-family="{MONO}" font-size="10" fill="{MU}">synced {now} · auto-updated</text>')
    a(f'</g><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20" fill="none" stroke="url(#ac)" stroke-opacity=".55" stroke-width="2"/></svg>')
    return "\n".join(parts)

def main():
    if "--mock" in sys.argv:
        d = dict(login="example-user", name="Example", avatar=None, followers=12, repos=18, stars=3, streak=6, langs=["Python", "TypeScript", "HTML", "Shell"])
    else:
        token = os.environ.get("GITHUB_TOKEN")
        login = os.environ.get("GH_USER") or os.environ.get("GITHUB_REPOSITORY_OWNER")
        if not token or not login:
            raise SystemExit("Set GITHUB_TOKEN and GH_USER")
        d = fetch(login, token)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(render(d))
    print("wrote", OUT, {k: v for k, v in d.items() if k != "avatar"})

if __name__ == "__main__":
    main()
