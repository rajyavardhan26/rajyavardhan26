# Draws every card of the profile README into src/:
# - Themed cards: hero (with RV monogram), link buttons, terminal, banner, skill radar
# - Live GitHub data: stats (with streaks), langs, heatmap, months, follow-gh, follow-li, now, featured projects
# Supports both dark (default, orange & black) and light (@media prefers-color-scheme: light) themes.
# Run: GH_TOKEN=... python draw.py && python build.py
import datetime as dt
import html
import json
import os
import subprocess
import urllib.request
from collections import defaultdict

os.makedirs('src', exist_ok=True)
esc = lambda s: html.escape(str(s), quote=True)

CFG = {'linkedin_followers': 0, 'linkedin_goal': 500, 'github_goal': 50}
if os.path.exists('config.json'):
    with open('config.json', 'r', encoding='utf-8') as fh:
        CFG.update(json.load(fh))

THEME_CSS = '''
:root{
  --bg:#0b0b0e;--dot:#1b1b22;--bd:#26262f;--bd2:#32323d;--tile:#131318;--term:#0f0f14;
  --fg:#f5f5f2;--sub:#c4c4cc;--mut:#9c9ca6;--dim:#7a7a85;
  --acc:#ff6b00;--acc-fg:#0b0b0e;--acc-sub:#3a1d06;
  --bar:#2c2c35;--track:#1c1c23;
  --c0:#16161c;--c0t:#3a3a44;--c1:#4a2206;--c1t:#f8be94;--c2:#8c3d04;--c2t:#f5f5f2;--c3:#cc5600;--c3t:#0b0b0e;--c4:#ff6b00;--c4t:#0b0b0e;
}
@media (prefers-color-scheme:light){
  :root{
    --bg:#faf9f7;--dot:#e7e4df;--bd:#dad6cf;--bd2:#cac4bc;--tile:#f1efeb;--term:#ffffff;
    --fg:#111114;--sub:#45454d;--mut:#5e5e68;--dim:#787882;
    --acc:#ff6b00;--acc-fg:#0b0b0e;--acc-sub:#3a1d06;
    --bar:#d6d2ca;--track:#e5e2dc;
    --c0:#eceae4;--c0t:#9a9aa2;--c1:#ffd8ba;--c1t:#5c2800;--c2:#ffb074;--c2t:#3b1800;--c3:#ff8733;--c3t:#0b0b0e;--c4:#ff6b00;--c4t:#0b0b0e;
  }
}
'''

HEAD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{a}">
<style>
/*FONTS*/
/*THEME*/
.s{{font-family:'SG',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}
.m{{font-family:'JB',ui-monospace,SFMono-Regular,Menlo,monospace}}
.up{{animation:up .7s cubic-bezier(.2,.8,.2,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(12px)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
'''

DOTS = '<defs><pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="var(--dot)"/></pattern></defs>'


def card(w, h):
    return (
        f'<rect width="{w}" height="{h}" rx="22" fill="var(--bg)"/>'
        f'<rect width="{w}" height="{h}" rx="22" fill="url(#g)"/>'
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="21.5" fill="none" stroke="var(--bd)"/>'
    )


def w(name, s):
    with open(f'src/{name}.svg', 'w', encoding='utf-8') as fh:
        fh.write(s.replace('/*THEME*/', THEME_CSS.strip()))


def trunc(s, n):
    s = ' '.join(str(s).split())
    return s if len(s) <= n else s[: n - 1].rstrip() + '…'


# ---- hero ----
chips = [
    ('AI & ML · LLMs', 1),
    ('Python · scikit-learn · MLflow', 0),
    ('Cloud · Hackathons', 0),
]
x, cs = 208, []
for i, (t, hot) in enumerate(chips):
    cw = len(t) * 8.4 + 30
    cs.append(
        f'<g class="up" style="animation-delay:{.45 + i*.08:.2f}s">'
        f'<rect x="{x:.0f}" y="214" width="{cw:.0f}" height="36" rx="18" fill="var(--tile)" stroke="{"var(--acc)" if hot else "var(--bd2)"}"/>'
        f'<text x="{x + 15:.0f}" y="237" class="m" font-size="14" fill="var(--fg)">{esc(t)}</text></g>'
    )
    x += cw + 12

HERO_WIRE = '''<g transform="translate(108,150)" opacity=".7">
  <g class="spin">
    <polygon points="0,-92 80,-46 80,46 0,92 -80,46 -80,-46" fill="none" stroke="var(--bd2)" stroke-width="1.4"/>
    <polygon points="0,-64 55,-32 55,32 0,64 -55,32 -55,-32" fill="none" stroke="var(--bd)" stroke-width="1" stroke-dasharray="4 4"/>
    <line x1="0" y1="-92" x2="0" y2="92" stroke="var(--bd)" stroke-width="1"/>
    <line x1="-80" y1="-46" x2="80" y2="46" stroke="var(--bd)" stroke-width="1"/>
    <line x1="80" y1="-46" x2="-80" y2="46" stroke="var(--bd)" stroke-width="1"/>
    <circle cx="0" cy="-92" r="3.5" fill="var(--acc)" class="pulse"/>
    <circle cx="80" cy="46" r="3.5" fill="var(--acc)" class="pulse" style="animation-delay:.8s"/>
    <circle cx="-80" cy="46" r="3.5" fill="var(--bd2)"/>
  </g>
</g>
<g class="up" transform="translate(108,150)">
  <rect x="-36" y="-36" width="72" height="72" rx="18" fill="var(--tile)" stroke="var(--acc)" stroke-width="2"/>
  <text x="0" y="10" class="s" font-size="30" font-weight="800" letter-spacing="-1" fill="var(--fg)" text-anchor="middle">R<tspan fill="var(--acc)">V</tspan></text>
</g>'''

w(
    'hero',
    HEAD.format(
        w=1200,
        h=300,
        a=esc("Hi, I'm Rajya Vardhan. Student Developer building AI/ML, Python & Cloud projects."),
        css='.st{transform-box:fill-box;transform-origin:center;animation:st .6s cubic-bezier(.34,1.56,.64,1) .7s both}@keyframes st{from{opacity:0;transform:rotate(-14deg) scale(.6)}}.spin{transform-box:fill-box;transform-origin:center;animation:sp 48s linear infinite}@keyframes sp{to{transform:rotate(360deg)}}.pulse{animation:pu 2.4s ease-in-out infinite}@keyframes pu{0%,100%{opacity:.4}50%{opacity:1}}',
    )
    + DOTS
    + card(1200, 300)
    + f'''
{HERO_WIRE}
<text x="206" y="118" class="s up" font-size="68" font-weight="800" letter-spacing="-2.4" fill="var(--fg)" style="animation-delay:.1s">Hi, I&apos;m</text>
<rect x="410" y="60" width="210" height="76" rx="12" fill="var(--acc)" class="up" style="animation-delay:.2s"/>
<text x="515" y="118" class="s up" font-size="68" font-weight="800" letter-spacing="-2.4" fill="var(--acc-fg)" text-anchor="middle" style="animation-delay:.2s">Rajya</text>
<text x="208" y="176" class="s up" font-size="22" fill="var(--sub)" style="animation-delay:.3s">{esc("Student Developer exploring AI & ML, LLMs, Python, and Cloud Computing.")}</text>
{''.join(cs)}
<g class="st"><g transform="rotate(-4 1032 70)"><rect x="920" y="44" width="224" height="50" rx="10" fill="var(--acc)"/><text x="1032" y="76" class="m" font-size="18" font-weight="700" fill="var(--acc-fg)" text-anchor="middle">@rajyavardhan26</text></g></g>
</svg>''',
)

# ---- link buttons ----
buttons = [
    ('btn-github', 'GitHub', '@rajyavardhan26', 1),
    ('btn-linkedin', 'LinkedIn', '@rajya-vardhan', 0),
    ('btn-instagram', 'Instagram', '@rajyavardhan_26', 0),
    ('btn-email', 'Email', 'rajyavardhan200@gmail.com', 0),
]
for name, label, sub, hot in buttons:
    bw = int(len(label) * 10.4 + (len(sub) * 8.5 + 16 if sub else 0) + 44)
    fg, bg, bd = ('var(--acc-fg)', 'var(--acc)', 'var(--acc)') if hot else ('var(--fg)', 'var(--tile)', 'var(--bd2)')
    sub_col = 'var(--acc-sub)' if hot else 'var(--mut)'
    sub_el = f'<tspan font-weight="400" fill="{sub_col}" font-size="14" dx="14">{esc(sub)}</tspan>' if sub else ''
    w(
        name,
        HEAD.format(w=bw, h=46, a=esc(label), css='')
        + f'''<rect x="1" y="1" width="{bw-2}" height="44" rx="12" fill="{bg}" stroke="{bd}"/>
<text x="22" y="29" class="m" font-size="17" font-weight="700" fill="{fg}">{esc(label)}{sub_el}</text>
</svg>''',
    )

# ---- terminal ----
lines = [
    ('$', 'whoami', 'p'),
    ('', 'rajya vardhan mangali  ·  student developer  ·  ai/ml & cloud', 'b'),
    ('', 'Learning by doing — turning ideas into real-world Python & ML tools.', 'o'),
    ('$', 'cat stack.txt', 'p'),
    ('→', 'ai / ml:   Python · scikit-learn · Pandas · NumPy · MLflow', 'n'),
    ('→', 'data/viz:  Plotly · MySQL · SQLite · CSV pipelines', 'n'),
    ('→', 'dev/ops:   JavaScript · Kotlin · Git · GitHub · Cloud', 'n'),
    ('$', 'cat focus.txt', 'p'),
    ('→', 'exploring: LLMs, multi-agent systems & cloud architectures', 'n'),
    ('→', 'building:  hackathons, open source & practical automation tools', 'n'),
]
y, out = 112, []
for i, (p, t, k) in enumerate(lines):
    if k == 'p' and i:
        y += 12
    d = 0.4 + i * 0.25
    pc = 'var(--acc)' if p == '$' else 'var(--dim)'
    tc = {'p': 'var(--fg)', 'b': 'var(--fg)', 'o': 'var(--sub)', 'n': 'var(--sub)'}[k]
    fw = '700' if k in 'pb' else '400'
    out.append(
        f'<g class="ty" style="animation-delay:{d:.2f}s">'
        + (f'<text x="64" y="{y}" class="m" font-size="18" font-weight="700" fill="{pc}">{esc(p)}</text>' if p else '')
        + f'<text x="{90 if p else 64}" y="{y}" class="m" font-size="18" font-weight="{fw}" fill="{tc}">{esc(t)}</text></g>'
    )
    y += 34
H = y + 52
out.append(
    f'<g class="ty" style="animation-delay:{.4 + len(lines)*.25:.2f}s">'
    f'<text x="64" y="{y + 12}" class="m" font-size="18" font-weight="700" fill="var(--acc)">$</text>'
    f'<rect x="90" y="{y - 3}" width="11" height="20" fill="var(--acc)" class="bl"/></g>'
)
w(
    'terminal',
    HEAD.format(
        w=1200,
        h=H + 20,
        a=esc('whoami: Rajya Vardhan Mangali, Student Developer focused on AI/ML, Python, and Cloud.'),
        css='.ty{animation:ty .5s steps(18) both}@keyframes ty{from{clip-path:inset(0 100% 0 0)}}.bl{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}',
    )
    + DOTS
    + card(1200, H + 20)
    + f'''
<rect x="24" y="24" width="1152" height="{H - 28}" rx="14" fill="var(--term)" stroke="var(--bd)"/>
<circle cx="50" cy="52" r="6" fill="#ff5f56"/><circle cx="70" cy="52" r="6" fill="var(--bd2)"/><circle cx="90" cy="52" r="6" fill="var(--acc)"/>
<text x="600" y="57" class="m" font-size="14" fill="var(--dim)" text-anchor="middle">rajya@rajyavardhan26: ~</text>
<line x1="24" y1="76" x2="1176" y2="76" stroke="var(--bd)"/>
{''.join(out)}
</svg>''',
)

# ---- bottom banner ----
w(
    'banner',
    HEAD.format(
        w=1200,
        h=140,
        a=esc('Open to AI/ML, Python, Cloud, and Hackathon collaborations. Email rajyavardhan200@gmail.com.'),
        css='',
    )
    + DOTS
    + card(1200, 140)
    + f'''
<text x="48" y="54" class="m up" font-size="14" font-weight="600" fill="var(--mut)" letter-spacing=".5">LEARNING · BUILDING · IMPROVING</text>
<text x="48" y="96" class="s up" font-size="28" font-weight="800" letter-spacing="-0.6" fill="var(--fg)" style="animation-delay:.1s">{esc("Open to AI/ML, Python, Cloud & hackathon collaborations")}</text>
<g class="up" style="animation-delay:.2s"><rect x="880" y="45" width="272" height="50" rx="12" fill="var(--acc)"/><text x="1016" y="76" class="m" font-size="15" font-weight="700" fill="var(--acc-fg)" text-anchor="middle">rajyavardhan200@gmail.com →</text></g>
</svg>''',
)

# ---- live GitHub numbers + languages ----
LOGIN = 'rajyavardhan26'
token = os.environ.get('GH_TOKEN') or subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True).stdout.strip()
q = '''{
  user(login:"%s"){
    followers{ totalCount }
    contributionsCollection{
      contributionCalendar{
        totalContributions
        weeks{ contributionDays{ date contributionCount } }
      }
    }
    pinnedItems(first:4, types:REPOSITORY){
      nodes{
        ... on Repository{
          name
          description
          stargazerCount
          primaryLanguage{ name color }
        }
      }
    }
    repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC, orderBy:{field:PUSHED_AT, direction:DESC}){
      nodes{
        name
        description
        stargazerCount
        pushedAt
        primaryLanguage{ name color }
        defaultBranchRef{
          target{
            ... on Commit{
              messageHeadline
              committedDate
              oid
            }
          }
        }
        languages(first:10, orderBy:{field:SIZE, direction:DESC}){
          edges{ size node{ name color } }
        }
      }
    }
  }
}''' % LOGIN
req = urllib.request.Request(
    'https://api.github.com/graphql',
    json.dumps({'query': q}).encode(),
    {'Authorization': f'bearer {token}', 'User-Agent': 'profile-readme'},
)
user_data = json.load(urllib.request.urlopen(req))['data']['user']
cal = user_data['contributionsCollection']['contributionCalendar']
gh_followers = user_data['followers']['totalCount']
weeks = [[(dt.date.fromisoformat(d['date']), d['contributionCount']) for d in w_['contributionDays']] for w_ in cal['weeks']]
days = [d for w_ in weeks for d in w_]
today = days[-1][0]
fmt = lambda n: f'{n:,}'
mon = lambda d: d.strftime('%b')

months = defaultdict(int)
for d, n in days:
    months[(d.year, d.month)] += n
full = {k: v for k, v in months.items() if k != (today.year, today.month)} or months
bk = max(full, key=full.get)
stamp = f'redrawn every night · {today.day} {today.strftime("%b %Y")}'

# Streaks
cur_streak = 0
idx = len(days) - 1
if idx >= 0 and days[idx][1] == 0:
    idx -= 1
while idx >= 0 and days[idx][1] > 0:
    cur_streak += 1
    idx -= 1

best_streak = 0
run = 0
for _, n in days:
    if n > 0:
        run += 1
        if run > best_streak:
            best_streak = run
    else:
        run = 0

# stats: 4 tiles
yr = [(d, n) for d, n in days if d > today - dt.timedelta(days=365)]
bd_day, bd_n = max(yr, key=lambda x: x[1])
tiles = [
    (fmt(cal['totalContributions']), ['contributions in', 'the last year'], 1),
    (fmt(full[bk]), ['top month,', dt.date(bk[0], bk[1], 1).strftime('%b %Y')], 0),
    (fmt(bd_n), ['best single day,', f'{bd_day.day} {bd_day.strftime("%b %Y")}'], 0),
    (f'{cur_streak}d', ['current streak,', f'best {best_streak}d'], 0),
]
ts = []
for i, (big, small, hot) in enumerate(tiles):
    x = 48 + i * 280
    fg, sub, bg = ('var(--acc-fg)', 'var(--acc-sub)', 'var(--acc)') if hot else ('var(--fg)', 'var(--mut)', 'var(--tile)')
    ts.append(
        f'''<g class="up" style="animation-delay:{.15 + i*.1:.2f}s"><rect x="{x}" y="108" width="264" height="168" rx="16" fill="{bg}" stroke="{'var(--acc)' if hot else 'var(--bd)'}"/>
<text x="{x+22}" y="180" class="s" font-size="60" font-weight="800" letter-spacing="-2.2" fill="{fg}">{esc(big)}</text>
<text x="{x+22}" y="218" class="m" font-size="14" fill="{sub}">{esc(small[0])}</text><text x="{x+22}" y="240" class="m" font-size="14" fill="{sub}">{esc(small[1])}</text></g>'''
    )
w(
    'stats',
    HEAD.format(
        w=1200,
        h=316,
        a=esc(f"On GitHub: {tiles[0][0]} contributions in the last year, {tiles[1][0]} in top month, {tiles[2][0]} single-day record, {cur_streak}d current streak (best {best_streak}d)."),
        css='',
    )
    + DOTS
    + card(1200, 316)
    + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="var(--fg)">On GitHub</text>
<text x="1152" y="70" class="m up" font-size="14" fill="var(--dim)" text-anchor="end">{esc(stamp)}</text>
{''.join(ts)}
</svg>''',
)

# ---- followers: LinkedIn + GitHub (side-by-side) ----
li_env = os.environ.get('LINKEDIN_FOLLOWERS', '').strip()
li_n = int(li_env) if li_env.isdigit() else int(CFG.get('linkedin_followers') or 0)
li_goal = int(CFG.get('linkedin_goal') or 500)
gh_goal = int(CFG.get('github_goal') or 50)

gh_pct = gh_followers / gh_goal
gh_bw = max(8, 484 * min(gh_pct, 1))
w(
    'follow-gh',
    HEAD.format(
        w=580,
        h=230,
        a=esc(f'{gh_followers} followers on GitHub, goal {gh_goal:,}. Follow.'),
        css='.bar{transform-box:fill-box;transform-origin:left;animation:gr 1.2s cubic-bezier(.2,.8,.2,1) .4s both}@keyframes gr{from{transform:scaleX(0)}}',
    )
    + DOTS
    + card(580, 230)
    + f'''
<text x="48" y="60" class="m up" font-size="14" font-weight="600" fill="var(--mut)" letter-spacing=".5">GITHUB  @RAJYAVARDHAN26</text>
<text x="46" y="128" class="s up" font-size="64" font-weight="800" letter-spacing="-2.4" fill="var(--fg)" style="animation-delay:.1s">{fmt(gh_followers)}<tspan class="m" font-size="18" font-weight="400" letter-spacing="0" fill="var(--mut)" dx="14">followers</tspan></text>
<rect x="48" y="152" width="484" height="10" rx="5" fill="var(--track)"/><rect x="48" y="152" width="{gh_bw:.1f}" height="10" rx="5" fill="var(--acc)" class="bar"/>
<text x="48" y="194" class="m" font-size="14" fill="var(--dim)">{gh_pct:.0%} of {gh_goal:,} goal</text>
<g class="up" style="animation-delay:.5s"><rect x="420" y="40" width="112" height="36" rx="10" fill="var(--acc)"/><text x="476" y="64" class="m" font-size="15" font-weight="700" fill="var(--acc-fg)" text-anchor="middle">follow →</text></g>
</svg>''',
)

if li_n > 0:
    li_pct = li_n / li_goal
    li_bw = max(8, 484 * min(li_pct, 1))
    li_main = f'<text x="46" y="128" class="s up" font-size="64" font-weight="800" letter-spacing="-2.4" fill="var(--fg)" style="animation-delay:.1s">{fmt(li_n)}<tspan class="m" font-size="18" font-weight="400" letter-spacing="0" fill="var(--mut)" dx="14">followers</tspan></text>'
    li_bar = f'<rect x="48" y="152" width="484" height="10" rx="5" fill="var(--track)"/><rect x="48" y="152" width="{li_bw:.1f}" height="10" rx="5" fill="var(--acc)" class="bar"/>'
    li_sub = f'<text x="48" y="194" class="m" font-size="14" fill="var(--dim)">{li_pct:.0%} of {li_goal:,} goal</text>'
    li_a = f'{li_n} followers on LinkedIn, goal {li_goal:,}. Connect.'
else:
    li_main = '<text x="46" y="124" class="s up" font-size="42" font-weight="800" letter-spacing="-1.4" fill="var(--fg)" style="animation-delay:.1s">Rajya Vardhan</text>'
    li_bar = '<rect x="48" y="152" width="484" height="10" rx="5" fill="var(--track)"/><rect x="48" y="152" width="160" height="10" rx="5" fill="var(--acc)" class="bar"/>'
    li_sub = '<text x="48" y="194" class="m" font-size="14" fill="var(--dim)">connect on linkedin · AI/ML &amp; Cloud</text>'
    li_a = 'LinkedIn @rajya-vardhan — connect.'

w(
    'follow-li',
    HEAD.format(
        w=580,
        h=230,
        a=esc(li_a),
        css='.bar{transform-box:fill-box;transform-origin:left;animation:gr 1.2s cubic-bezier(.2,.8,.2,1) .4s both}@keyframes gr{from{transform:scaleX(0)}}',
    )
    + DOTS
    + card(580, 230)
    + f'''
<text x="48" y="60" class="m up" font-size="14" font-weight="600" fill="var(--mut)" letter-spacing=".5">LINKEDIN</text>
{li_main}
{li_bar}
{li_sub}
<g class="up" style="animation-delay:.5s"><rect x="412" y="40" width="120" height="36" rx="10" fill="var(--acc)"/><text x="472" y="64" class="m" font-size="15" font-weight="700" fill="var(--acc-fg)" text-anchor="middle">connect →</text></g>
</svg>''',
)

# ---- languages & stack breakdown (langs.svg) ----
lang_bytes = defaultdict(int)
lang_colors = {}
for repo in user_data['repositories']['nodes']:
    for edge in repo['languages']['edges']:
        lname = edge['node']['name']
        lang_bytes[lname] += edge['size']
        if edge['node'].get('color'):
            lang_colors[lname] = edge['node']['color']

total_bytes = sum(lang_bytes.values()) or 1
top_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:6]
top_sum = sum(sz for _, sz in top_langs) or 1

seg_x = 48.0
bar_w = 1104.0
segs = []
pills = []
for i, (lname, sz) in enumerate(top_langs):
    pct = sz / total_bytes
    w_seg = bar_w * (sz / top_sum)
    col = lang_colors.get(lname, '#ff6b00')
    rx_attr = ' rx="6"' if i == 0 or i == len(top_langs) - 1 else ''
    segs.append(f'<rect x="{seg_x:.1f}" y="110" width="{max(w_seg - 3, 4):.1f}" height="18"{rx_attr} fill="{col}" class="up" style="animation-delay:{.15 + i*.06:.2f}s"/>')
    seg_x += w_seg

    px = 48 + (i % 3) * 372
    py = 158 + (i // 3) * 52
    pills.append(
        f'<g class="up" style="animation-delay:{.25 + i*.06:.2f}s">'
        f'<rect x="{px}" y="{py}" width="356" height="40" rx="12" fill="var(--tile)" stroke="var(--bd)"/>'
        f'<circle cx="{px + 20}" cy="{py + 20}" r="6" fill="{col}"/>'
        f'<text x="{px + 36}" y="{py + 25}" class="m" font-size="15" font-weight="700" fill="var(--fg)">{esc(lname)}</text>'
        f'<text x="{px + 338}" y="{py + 25}" class="m" font-size="14" fill="var(--mut)" text-anchor="end">{pct:.1%}</text>'
        f'</g>'
    )

w(
    'langs',
    HEAD.format(
        w=1200,
        h=280,
        a=esc('Top languages across public repositories: ' + ', '.join(f'{k} {v/total_bytes:.0%}' for k, v in top_langs)),
        css='',
    )
    + DOTS
    + card(1200, 280)
    + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="var(--fg)">Languages</text>
<text x="1152" y="70" class="m up" font-size="14" fill="var(--dim)" text-anchor="end">across {len(user_data["repositories"]["nodes"])} public repos</text>
{''.join(segs)}
{''.join(pills)}
</svg>''',
)

# ---- featured GitHub projects (projects.svg) ----
pinned = (user_data.get('pinnedItems') or {}).get('nodes') or []
if pinned:
    projects = [
        (
            r['name'],
            r.get('description') or 'GitHub repository',
            (r.get('primaryLanguage') or {}).get('name') or 'Code',
            (r.get('primaryLanguage') or {}).get('color') or '#ff6b00',
        )
        for r in pinned[:4]
    ]
else:
    described = [r for r in user_data['repositories']['nodes'] if r['name'] != LOGIN and r.get('description')]
    others = [r for r in user_data['repositories']['nodes'] if r['name'] != LOGIN and not r.get('description')]
    chosen = (described + others)[:4]
    projects = [
        (
            r['name'],
            r.get('description') or 'Public GitHub project',
            (r.get('primaryLanguage') or {}).get('name') or 'Code',
            (r.get('primaryLanguage') or {}).get('color') or '#ff6b00',
        )
        for r in chosen
    ]

ptiles = []
for i, (pname, pdesc, plang, pcol) in enumerate(projects[:4]):
    px = 48 + (i % 2) * 560
    py = 108 + (i // 2) * 116
    lang_x = px + 522
    dot_x = lang_x - len(plang) * 7.5 - 10
    ptiles.append(
        f'<g class="up" style="animation-delay:{.15 + i*.08:.2f}s">'
        f'<rect x="{px}" y="{py}" width="544" height="100" rx="16" fill="var(--tile)" stroke="var(--bd)"/>'
        f'<circle cx="{px + 24}" cy="{py + 34}" r="5" fill="var(--acc)"/>'
        f'<text x="{px + 38}" y="{py + 40}" class="s" font-size="21" font-weight="800" fill="var(--fg)">{esc(trunc(pname, 24))}</text>'
        f'<circle cx="{dot_x:.1f}" cy="{py + 34}" r="4" fill="{esc(pcol)}"/>'
        f'<text x="{lang_x}" y="{py + 39}" class="m" font-size="12" fill="var(--mut)" text-anchor="end">{esc(plang)}</text>'
        f'<text x="{px + 24}" y="{py + 70}" class="m" font-size="13" fill="var(--mut)">{esc(trunc(pdesc, 60))}</text>'
        f'</g>'
    )

w(
    'projects',
    HEAD.format(
        w=1200,
        h=356,
        a=esc('Featured GitHub projects: ' + ', '.join(p[0] for p in projects[:4])),
        css='',
    )
    + DOTS
    + card(1200, 356)
    + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="var(--fg)">Featured <tspan fill="var(--acc)">Projects</tspan></text>
<text x="1152" y="70" class="m up" font-size="14" fill="var(--dim)" text-anchor="end">synced from github</text>
{''.join(ptiles)}
</svg>''',
)

# ---- heatmap: last 26 weeks ----
last = weeks[-26:]
vals = sorted(n for w_ in last for _, n in w_ if n)
cut = [vals[int(len(vals) * f)] for f in (.25, .5, .75)] if vals else [1, 2, 3]


def shade_cls(n):
    if not n:
        return 'c0'
    lv = sum(n > c for c in cut)
    return ['c1', 'c2', 'c3', 'c4'][lv]


cells, labels, seen = [], [], set()
for ci, w_ in enumerate(last):
    x = 48 + ci * 42.4
    for d, n in w_:
        if d.month not in seen and (d.day <= 7 or ci == 0):
            seen.add(d.month)
            labels.append(f'<text x="{x:.1f}" y="112" class="m" font-size="14" fill="var(--mut)">{mon(d)}</text>')
        y = 128 + ((d.weekday() + 1) % 7) * 42.4
        cls = shade_cls(n)
        cells.append(
            f'<g class="pop" style="animation-delay:{ci*.025:.3f}s"><rect x="{x:.1f}" y="{y:.1f}" width="38" height="38" rx="7" fill="var(--{cls})"/>'
            + (f'<text x="{x+19:.1f}" y="{y+24:.1f}" class="m" font-size="{12 if n < 100 else 11}" font-weight="600" fill="var(--{cls}t)" text-anchor="middle">{n}</text>' if n else '')
            + '</g>'
        )
six = sum(n for w_ in last for _, n in w_)
legend = ''.join(f'<rect x="{1000 + k*22}" y="453" width="16" height="16" rx="4" fill="var(--c{k})"/>' for k in range(5))
w(
    'heatmap',
    HEAD.format(
        w=1200,
        h=490,
        a=esc(f'{fmt(six)} contributions in the last 6 months, shown per day.'),
        css='.pop{transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.34,1.56,.64,1) both}@keyframes pop{from{opacity:0;transform:scale(.4)}}',
    )
    + DOTS
    + card(1200, 490)
    + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="var(--acc)">{fmt(six)}<tspan fill="var(--fg)" font-size="22" font-weight="600" letter-spacing="0" dx="10">contributions in the last 6 months</tspan></text>
{''.join(labels)}{''.join(cells)}
<text x="48" y="466" class="m" font-size="14" fill="var(--dim)">contributions per day</text>
<text x="990" y="466" class="m" font-size="14" fill="var(--dim)" text-anchor="end">less</text>{legend}<text x="1112" y="466" class="m" font-size="14" fill="var(--dim)">more</text>
</svg>''',
)

# ---- months: last 12 months as bars ----
keys = sorted(months)[-12:]
top = max(months[k] for k in keys) or 1
bars = []
for i, k in enumerate(keys):
    n = months[k]
    h = max(3, 190 * n / top)
    x = 48 + i * 92.5
    y = 300 - h
    hot = k == bk
    bars.append(
        f'''<rect x="{x+12:.1f}" y="{y:.1f}" width="66" height="{h:.1f}" rx="6" fill="{'var(--acc)' if hot else 'var(--bar)'}" class="bar" style="animation-delay:{.1 + i*.06:.2f}s"/>
<text x="{x+45:.1f}" y="{y-10:.1f}" class="m up" font-size="14" font-weight="600" fill="{'var(--acc)' if hot else 'var(--fg)'}" text-anchor="middle" style="animation-delay:{.5 + i*.06:.2f}s">{fmt(n)}</text>
<text x="{x+45:.1f}" y="326" class="m" font-size="14" fill="var(--mut)" text-anchor="middle">{dt.date(k[0], k[1], 1).strftime("%b")}</text>'''
        + (f'<text x="{x+45:.1f}" y="346" class="m" font-size="12" fill="var(--dim)" text-anchor="middle">so far</text>' if k == (today.year, today.month) else '')
    )
first = next((months[k] for k in keys if months[k]), 0)
w(
    'months',
    HEAD.format(
        w=1200,
        h=370,
        a=esc(f'Contributions per month over the last 12 months, from {first} to {fmt(full[bk])}.'),
        css='.bar{transform-box:fill-box;transform-origin:bottom;animation:gr .9s cubic-bezier(.2,.8,.2,1) both}@keyframes gr{from{transform:scaleY(0)}}',
    )
    + DOTS
    + card(1200, 370)
    + f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="var(--fg)">From {first} to <tspan fill="var(--acc)">{fmt(full[bk])}</tspan> a month</text>
<line x1="48" y1="300.5" x2="1152" y2="300.5" stroke="var(--bd)"/>
{''.join(bars)}
</svg>''',
)

# ---- "Currently Shipping" live commit card (now.svg) ----
latest_repo = None
for r in user_data['repositories']['nodes']:
    ref = r.get('defaultBranchRef') or {}
    tgt = ref.get('target') or {}
    msg = tgt.get('messageHeadline') or ''
    if msg and msg != 'Redraw cards' and r['name'] != LOGIN:
        latest_repo = (r['name'], msg, tgt.get('oid', '')[:7], (tgt.get('committedDate') or '')[:10])
        break
if not latest_repo and user_data['repositories']['nodes']:
    r = user_data['repositories']['nodes'][0]
    tgt = (r.get('defaultBranchRef') or {}).get('target') or {}
    latest_repo = (r['name'], tgt.get('messageHeadline', 'Shipping code'), tgt.get('oid', '')[:7], (tgt.get('committedDate') or '')[:10])

r_name, r_msg, r_sha, r_date = latest_repo or ('rajyavardhan26', 'Building AI/ML & Python tools', 'main', str(today))
w(
    'now',
    HEAD.format(
        w=1200,
        h=156,
        a=esc(f'Currently shipping in {r_name}: {r_msg} ({r_sha}) on {r_date}.'),
        css='.blink{animation:bl 1.8s ease-in-out infinite}@keyframes bl{0%,100%{opacity:1}50%{opacity:.25}}',
    )
    + DOTS
    + card(1200, 156)
    + f'''
<circle cx="58" cy="48" r="6" fill="var(--acc)" class="blink"/>
<text x="74" y="53" class="m up" font-size="14" font-weight="700" fill="var(--mut)" letter-spacing=".5">CURRENTLY SHIPPING</text>
<text x="1152" y="53" class="m up" font-size="14" fill="var(--dim)" text-anchor="end">{esc(r_sha)} · {esc(r_date)}</text>
<text x="48" y="102" class="s up" font-size="30" font-weight="800" letter-spacing="-0.8" fill="var(--fg)" style="animation-delay:.1s">{esc(trunc(r_name, 26))}<tspan class="m" font-size="18" font-weight="400" fill="var(--mut)" dx="16">{esc(trunc(r_msg, 50))}</tspan></text>
<g class="up" style="animation-delay:.2s"><rect x="1038" y="76" width="114" height="36" rx="10" fill="var(--tile)" stroke="var(--bd2)"/><text x="1095" y="99" class="m" font-size="14" font-weight="700" fill="var(--acc)" text-anchor="middle">repo →</text></g>
</svg>''',
)

# ---- 4-axis skill radar (radar.svg) ----
cx, cy, R = 228, 178, 102
rings = ''.join(
    f'<polygon points="{cx},{cy-r} {cx+r},{cy} {cx},{cy+r} {cx-r},{cy}" fill="none" stroke="var(--bd)" stroke-width="1"/>'
    for r in (34, 68, 102)
)
axes = (
    f'<line x1="{cx}" y1="{cy-R}" x2="{cx}" y2="{cy+R}" stroke="var(--bd)" stroke-width="1"/>'
    f'<line x1="{cx-R}" y1="{cy}" x2="{cx+R}" y2="{cy}" stroke="var(--bd)" stroke-width="1"/>'
)
pts = [(cx, cy - int(R * 0.90)), (cx + int(R * 0.86), cy), (cx, cy + int(R * 0.78)), (cx - int(R * 0.88), cy)]
poly_pts = ' '.join(f'{px},{py}' for px, py in pts)
dots_svg = ''.join(f'<circle cx="{px}" cy="{py}" r="5" fill="var(--acc)"/>' for px, py in pts)

pillars = [
    ('AI &amp; ML', 'Python · scikit-learn · MLflow · LLMs'),
    ('Data &amp; Viz', 'Pandas · NumPy · Plotly · MySQL'),
    ('Python &amp; Dev', 'CLI Tools · JavaScript · Kotlin · Git'),
    ('Cloud &amp; Growth', 'Cloud Computing · Hackathons · OSS'),
]
ptiles = []
for i, (ptitle, psub) in enumerate(pillars):
    px = 456 + (i % 2) * 356
    py = 104 + (i // 2) * 108
    ptiles.append(
        f'<g class="up" style="animation-delay:{.15 + i*.08:.2f}s">'
        f'<rect x="{px}" y="{py}" width="340" height="92" rx="14" fill="var(--tile)" stroke="var(--bd)"/>'
        f'<circle cx="{px + 22}" cy="{py + 32}" r="5" fill="var(--acc)"/>'
        f'<text x="{px + 36}" y="{py + 38}" class="s" font-size="20" font-weight="800" fill="var(--fg)">{ptitle}</text>'
        f'<text x="{px + 22}" y="{py + 66}" class="m" font-size="12" fill="var(--mut)">{esc(psub)}</text>'
        f'</g>'
    )

w(
    'radar',
    HEAD.format(
        w=1200,
        h=340,
        a=esc('Skill radar across AI & ML, Data & Viz, Cloud & Growth, and Python & Dev.'),
        css='',
    )
    + DOTS
    + card(1200, 340)
    + f'''
<text x="48" y="64" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="var(--fg)">Skill Radar</text>
<text x="1152" y="62" class="m up" font-size="14" fill="var(--dim)" text-anchor="end">4 core pillars</text>
{rings}{axes}
<polygon points="{poly_pts}" fill="var(--acc)" fill-opacity=".18" stroke="var(--acc)" stroke-width="2.5" class="up"/>
{dots_svg}
<text x="{cx}" y="{cy-R-14}" class="m" font-size="13" font-weight="700" fill="var(--fg)" text-anchor="middle">AI &amp; ML</text>
<text x="{cx+R+14}" y="{cy+4}" class="m" font-size="13" font-weight="700" fill="var(--fg)" text-anchor="start">DATA</text>
<text x="{cx}" y="{cy+R+24}" class="m" font-size="13" font-weight="700" fill="var(--fg)" text-anchor="middle">CLOUD</text>
<text x="{cx-R-14}" y="{cy+4}" class="m" font-size="13" font-weight="700" fill="var(--fg)" text-anchor="end">PYTHON</text>
{''.join(ptiles)}
</svg>''',
)

print('drawn', today, '| last year:', cal['totalContributions'], '| top month:', full[bk], '| streak:', cur_streak, 'best:', best_streak, '| gh followers:', gh_followers, '| langs:', len(top_langs), '| projects:', len(projects), '| now:', r_name)
