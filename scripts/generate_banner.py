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
STREAK_OUT = "assets/streak-card.svg"

QUERY = """
query($login:String!){
  user(login:$login){
    login name avatarUrl(size:200) createdAt
    followers{totalCount}
    pullRequests{totalCount} issues{totalCount}
    repositoriesContributedTo(first:1, contributionTypes:[COMMIT,ISSUE,PULL_REQUEST,REPOSITORY]){totalCount}
    allRepos: repositories(privacy:PUBLIC, ownerAffiliations:OWNER){totalCount}
    repositories(privacy:PUBLIC, ownerAffiliations:OWNER, isFork:false, first:100){
      nodes{stargazerCount languages(first:10, orderBy:{field:SIZE, direction:DESC}){edges{size node{name color}}}}
    }
    contributionsCollection{contributionYears}
  }
}"""

YEAR_QUERY = """
query($login:String!,$from:DateTime!,$to:DateTime!){
  user(login:$login){
    contributionsCollection(from:$from, to:$to){
      totalCommitContributions
      contributionCalendar{weeks{contributionDays{date contributionCount}}}
    }
  }
}"""

def gql(query, variables, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-banner"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data or not data.get("data", {}).get("user"):
        raise SystemExit(f"GraphQL error: {data.get('errors')}")
    return data["data"]["user"]

def fetch(login, token):
    u = gql(QUERY, {"login": login}, token)
    days = []; commits = 0
    for y in u["contributionsCollection"]["contributionYears"]:
        yu = gql(YEAR_QUERY, {"login": login, "from": f"{y}-01-01T00:00:00Z", "to": f"{y}-12-31T23:59:59Z"}, token)
        commits += yu["contributionsCollection"]["totalCommitContributions"]
        days += [d for w in yu["contributionsCollection"]["contributionCalendar"]["weeks"]
                 for d in w["contributionDays"]]
    nodes = u["repositories"]["nodes"]
    avatar = None
    try:
        with urllib.request.urlopen(u["avatarUrl"], timeout=30) as r:
            mime = r.headers.get_content_type()
            avatar = f"data:{mime};base64," + base64.b64encode(r.read()).decode()
    except Exception as e:
        print("avatar fetch failed:", e, file=sys.stderr)
    agg = {}
    for n in nodes:
        for e in n["languages"]["edges"]:
            nm = e["node"]["name"]; c0, s0 = agg.get(nm, (e["node"]["color"], 0)); agg[nm] = (c0, s0 + e["size"])
    langs = sorted(((k, v[0], v[1]) for k, v in agg.items()), key=lambda t: -t[2])[:6]
    extra = dict(stars=sum(n["stargazerCount"] for n in nodes), commits=commits, prs=u["pullRequests"]["totalCount"],
                 issues=u["issues"]["totalCount"], contributed=u["repositoriesContributedTo"]["totalCount"], langs=langs)
    st = streaks(days)
    st["since"] = dt.datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00")).date()
    return dict(login=u["login"], name=u["name"] or u["login"], avatar=avatar,
                followers=u["followers"]["totalCount"], repos=u["allRepos"]["totalCount"],
                stars=sum(n["stargazerCount"] for n in nodes),
                streak=st["current"], st=st, extra=extra)

def streaks(days):
    """Current and longest streak (UTC days with at least one contribution), plus total."""
    today = dt.datetime.now(dt.timezone.utc).date()
    ds = sorted({dt.date.fromisoformat(d["date"]): d["contributionCount"] for d in days}.items())
    ds = [(d, c) for d, c in ds if d <= today]
    total = sum(c for _, c in ds)
    longest = (0, None, None); run = 0; start = None
    for d, c in ds:
        if c > 0:
            if run == 0: start = d
            run += 1
            if run > longest[0]: longest = (run, start, d)
        else:
            run = 0
    counts = dict(ds)
    end = today if counts.get(today, 0) > 0 else today - dt.timedelta(days=1)   # today may still be in progress
    cur = 0; d = end
    while counts.get(d, 0) > 0:
        cur += 1; d -= dt.timedelta(days=1)
    cur_start = end - dt.timedelta(days=cur - 1) if cur else None
    return dict(total=total, current=cur, cur_range=(cur_start, end if cur else None), longest=longest[0], long_range=(longest[1], longest[2]))

def fmt(d): return f"{d:%b} {d.day}" if d else ""
def rng(a, b): return f"{fmt(a)} - {fmt(b)}" if a and b else "no streak yet"

def render_streak(d):
    st = d["st"]; W, H = 900, 200
    MONO = "ui-monospace,SFMono-Regular,Consolas,Menlo,'Liberation Mono',monospace"
    SANS = "'Segoe UI',Helvetica,Arial,sans-serif"
    CY, BL, VI, TX, MU = "#22d3ee", "#3b82f6", "#8b5cf6", "#c9d4f0", "#6b7a9f"
    ring = 2 * 3.14159 * 46
    since = f"{st['since']:%b} {st['since'].day}, {st['since'].year} - Present"
    def col(x, big, label, sub, delay):
        return (f'<g><text x="{x}" y="96" text-anchor="middle" font-family="{SANS}" font-size="44" font-weight="800" fill="{TX}">{big}</text>'
                f'<text x="{x}" y="128" text-anchor="middle" font-family="{SANS}" font-size="16" fill="{TX}">{label}</text>'
                f'<text x="{x}" y="152" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{MU}">{E(sub)}</text>'
                f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{delay};{delay+.1}" dur="3s" begin="0s" fill="freeze"/></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Contributions {st['total']}, current streak {st['current']} days, longest streak {st['longest']} days">
<defs><linearGradient id="ac" x1="0" x2="1"><stop offset="0" stop-color="{CY}"/><stop offset="1" stop-color="{VI}"/></linearGradient>
<pattern id="gr" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="#141d3b" stroke-width="1"/></pattern></defs>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="#0b1020" stroke="#1e2a4a"/><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="url(#gr)"/>
<line x1="300" y1="30" x2="300" y2="170" stroke="#1e2a4a"/><line x1="600" y1="30" x2="600" y2="170" stroke="#1e2a4a"/>
{col(150, st['total'], 'Total Contributions', since, .05)}
<g><circle cx="450" cy="86" r="46" fill="none" stroke="#1b2a4f" stroke-width="7"/>
<circle cx="450" cy="86" r="46" fill="none" stroke="url(#ac)" stroke-width="7" stroke-linecap="round" stroke-dasharray="{ring:.1f}" stroke-dashoffset="0" transform="rotate(-90 450 86)"><animate attributeName="stroke-dashoffset" values="{ring:.1f};0" dur="1.6s" begin="0s" fill="freeze"/></circle>
<path d="M450 28c6 8 10 12 10 19a10 10 0 0 1-20 0c0-4 2-6 4-9 1 3 3 4 4 4-1-6 0-10 2-14z" fill="{VI}"/>
<text x="450" y="98" text-anchor="middle" font-family="{SANS}" font-size="38" font-weight="800" fill="{TX}">{st['current']}</text></g>
<text x="450" y="158" text-anchor="middle" font-family="{SANS}" font-size="17" font-weight="700" fill="{CY}">Current Streak</text>
<text x="450" y="180" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{MU}">{E(rng(*st['cur_range']))}</text>
{col(750, st['longest'], 'Longest Streak', rng(*st['long_range']), .15)}
</svg>'''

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

def render_stats(d):
    x = d["extra"]; W, H = 900, 250
    MONO = "ui-monospace,SFMono-Regular,Consolas,Menlo,'Liberation Mono',monospace"
    SANS = "'Segoe UI',Helvetica,Arial,sans-serif"
    CY, VI, TX, MU = "#22d3ee", "#8b5cf6", "#c9d4f0", "#6b7a9f"
    rows = [("Total Stars Earned", x["stars"]), ("Total Commits", x["commits"]), ("Total PRs", x["prs"]),
            ("Total Issues", x["issues"]), ("Contributed to (last year)", x["contributed"])]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="GitHub stats and most used languages">',
         f'<defs><pattern id="gr" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="#141d3b"/></pattern>'
         f'<clipPath id="bar"><rect x="474" y="86" width="396" height="12" rx="6"/></clipPath>'
         f'<clipPath id="reveal"><rect x="474" y="80" width="396" height="24"><animate attributeName="width" values="0;396" dur="1.4s" begin="0s" fill="freeze"/></rect></clipPath></defs>']
    for px, pw in ((0, 440), (460, 440)):
        o.append(f'<rect x="{px+.5}" y=".5" width="{pw-1}" height="{H-1}" rx="12" fill="#0b1020" stroke="#1e2a4a"/><rect x="{px+1}" y="1" width="{pw-2}" height="{H-2}" rx="12" fill="url(#gr)"/>')
    o.append(f'<text x="26" y="40" font-family="{SANS}" font-size="19" font-weight="700" fill="{CY}">{E(d["name"])}\'s GitHub Stats</text>')
    for i, (label, val) in enumerate(rows):
        y = 78 + i * 34
        o.append(f'<g><text x="26" y="{y}" font-family="{MONO}" font-size="13.5" fill="{TX}">{E(label)}</text>'
                 f'<text x="414" y="{y}" text-anchor="end" font-family="{SANS}" font-size="16" font-weight="700" fill="{CY}">{val}</text>'
                 f'<line x1="26" y1="{y+11}" x2="414" y2="{y+11}" stroke="#1b2748"/>'
                 f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{i*.08:.2f};{i*.08+.15:.2f}" dur="2s" begin="0s" fill="freeze"/></g>')
    o.append(f'<text x="486" y="40" font-family="{SANS}" font-size="19" font-weight="700" fill="{CY}">Most Used Languages</text>')
    langs = x["langs"]
    tot = sum(s for _, _, s in langs) or 1
    cx = 474; segs = ""; leg = ""
    PAL = ["#3572A5", "#3178c6", "#e34c26", "#89e051", "#b07219", "#8b5cf6", "#22d3ee", "#f59e0b"]
    for i, (name, color, size) in enumerate(langs):
        pct = size / tot * 100; w = 396 * size / tot; c = color or PAL[i % len(PAL)]
        segs += f'<rect x="{cx:.1f}" y="86" width="{w+.5:.1f}" height="12" fill="{c}"/>'; cx += w
        lx = 486 if i % 2 == 0 else 676; ly = 134 + (i // 2) * 32
        leg += (f'<circle cx="{lx}" cy="{ly-5}" r="5" fill="{c}"/>'
                f'<text x="{lx+14}" y="{ly}" font-family="{MONO}" font-size="13" fill="{TX}">{E(name)} <tspan fill="{MU}">{pct:.1f}%</tspan></text>')
    o.append(f'<rect x="474" y="86" width="396" height="12" rx="6" fill="#1b2a4f"/><g clip-path="url(#bar)"><g clip-path="url(#reveal)">{segs}</g></g>{leg}</svg>')
    return "".join(o)

def render_ticker(d):
    W, H = 1000, 44
    MONO = "ui-monospace,SFMono-Regular,Consolas,Menlo,'Liberation Mono',monospace"
    seg = [("OPEN TO COLLABORATIONS", "#4ade80"), ("AI / ML", "#22d3ee"), ("DATA ANALYTICS", "#c9d4f0"),
           ("FRONTEND DEVELOPMENT", "#22d3ee"), ("SECURITY", "#c9d4f0")]
    sep = "   •   "
    text_len = sum(len(t) for t, _ in seg) + len(sep) * len(seg)
    segw = text_len * 10
    def line(x):
        spans = "".join(f'<tspan fill="{c}">{E(t)}</tspan><tspan fill="#6b7a9f">{sep}</tspan>' for t, c in seg)
        return f'<text x="{x}" y="27" xml:space="preserve" textLength="{segw}" lengthAdjust="spacing" font-family="{MONO}" font-size="14" font-weight="700" letter-spacing="1">{spans}</text>'
    dur = segw / 70
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Open to collaborations: AI/ML, data analytics, frontend development, security">'
            f'<defs><clipPath id="c"><rect x="170" y="0" width="{W-170-12}" height="{H}"/></clipPath></defs>'
            f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="10" fill="#0b1020" stroke="#1e2a4a"/>'
            f'<circle cx="26" cy="22" r="5" fill="#4ade80"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>'
            f'<circle cx="26" cy="22" r="5" fill="none" stroke="#4ade80"><animate attributeName="r" values="5;12" dur="1.6s" repeatCount="indefinite"/><animate attributeName="opacity" values=".7;0" dur="1.6s" repeatCount="indefinite"/></circle>'
            f'<text x="44" y="27" font-family="{MONO}" font-size="13" font-weight="700" letter-spacing="2" fill="#4ade80">AVAILABLE</text>'
            f'<line x1="158" y1="10" x2="158" y2="34" stroke="#24325c"/>'
            f'<g clip-path="url(#c)"><g>{line(170)}{line(170 + segw)}'
            f'<animateTransform attributeName="transform" type="translate" from="0 0" to="-{segw} 0" dur="{dur:.1f}s" repeatCount="indefinite"/></g></g></svg>')

def main():
    if "--mock" in sys.argv:
        d = dict(login="example-user", name="Example", avatar=None, followers=12, repos=18, stars=3, streak=6, st=streaks([{"date": (dt.datetime.now(dt.timezone.utc).date()-dt.timedelta(days=i)).isoformat(), "contributionCount": 0 if i in (7,40) else 1} for i in range(120)]) | {"since": dt.date(2025,6,16)}, extra=dict(stars=0, commits=98, prs=0, issues=0, contributed=0, langs=[("Python","#3572A5",5579),("TypeScript","#3178c6",3867),("Java","#b07219",380),("HTML","#e34c26",102),("Shell","#89e051",39),("Dockerfile","#384d54",32)]))
    else:
        token = os.environ.get("GITHUB_TOKEN")
        login = os.environ.get("GH_USER") or os.environ.get("GITHUB_REPOSITORY_OWNER")
        if not token or not login:
            raise SystemExit("Set GITHUB_TOKEN and GH_USER")
        d = fetch(login, token)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(render(d))
    open(STREAK_OUT, "w", encoding="utf-8").write(render_streak(d))
    open("assets/stats-card.svg", "w", encoding="utf-8").write(render_stats(d))
    open("assets/collab-ticker.svg", "w", encoding="utf-8").write(render_ticker(d))
    print("wrote", OUT, {k: v for k, v in d.items() if k not in ("avatar", "st", "extra")})

if __name__ == "__main__":
    main()
