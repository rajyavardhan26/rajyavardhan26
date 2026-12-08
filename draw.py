# Draws every card of the Wow / Cinematic GitHub profile README into src/:
# - Living Identity hero with 3D layered wordmark, rotating orbital rings & colored ASCII portrait
# - 3D ASCII terminal wordmark banner
# - Animated focus highlights, technology spectrum, project constellation + timeline,
#   live "currently shipping" signal, momentum stats, contribution energy field, and open channel CTA.
# Supports both dark (default, midnight aurora) and light (@media prefers-color-scheme: light) themes.
# Run: GH_TOKEN=... python draw.py && python build.py
import datetime as dt
import html
import io
import json
import os
import subprocess
import textwrap
import urllib.request
from collections import defaultdict
from PIL import Image, ImageEnhance, ImageOps

os.makedirs('src', exist_ok=True)
LOGIN = 'rajyavardhan26'

CFG = {}
if os.path.exists('config.json'):
    with open('config.json', 'r', encoding='utf-8') as fh:
        CFG = json.load(fh)


def esc(s):
    return html.escape(str(s), quote=True)


def clean_ascii(s):
    """Strip emojis/symbols missing from subsetted fonts so monospace alignment stays crisp."""
    return ''.join(ch for ch in str(s) if 32 <= ord(ch) <= 126 or ch in '·—–…')


def trunc(s, n):
    s = ' '.join(clean_ascii(s).split())
    return s if len(s) <= n else s[: n - 1].rstrip() + '...'


def fmt(n):
    return f'{n:,}'


def mon(d):
    return d.strftime('%b')


THEME_CSS = '''
:root{
  --bg:#080c18;--bg2:#0d1326;--tile:#0f172a;--term:#090e1c;--grid:#16223d;
  --bd:#1e2c4d;--bd2:#2f4575;--fg:#edf4ff;--sub:#b8c7e0;--mut:#8a9bb9;--dim:#5f7296;
  --acc:#60a5fa;--acc2:#a78bfa;--acc3:#38bdf8;--acc-fg:#060a14;--acc-sub:#111d38;
  --bar:#1f2e4f;--track:#121c33;
  --c0:#10182b;--c1:#1a365d;--c1t:#bfdbfe;--c2:#2563eb;--c2t:#edf4ff;--c3:#60a5fa;--c3t:#060a14;--c4:#a78bfa;--c4t:#060a14;
}
@media (prefers-color-scheme:light){
  :root{
    --bg:#f7f9fc;--bg2:#ffffff;--tile:#ffffff;--term:#f1f5f9;--grid:#e2e8f0;
    --bd:#d7e1ef;--bd2:#b7c6dc;--fg:#0f172a;--sub:#334155;--mut:#475569;--dim:#64748b;
    --acc:#2563eb;--acc2:#7c3aed;--acc3:#0284c7;--acc-fg:#ffffff;--acc-sub:#dbeafe;
    --bar:#cbd5e1;--track:#e2e8f0;
    --c0:#e8eef6;--c1:#bfdbfe;--c1t:#1e3a8a;--c2:#60a5fa;--c2t:#0f172a;--c3:#3b82f6;--c3t:#ffffff;--c4:#7c3aed;--c4t:#ffffff;
  }
}
'''

SHARED_DEFS = '''<defs>
  <linearGradient id="aur" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="var(--acc)"/><stop offset="1" stop-color="var(--acc2)"/></linearGradient>
  <linearGradient id="aurH" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="var(--acc)"/><stop offset=".5" stop-color="var(--acc3)"/><stop offset="1" stop-color="var(--acc2)"/></linearGradient>
  <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="var(--grid)" stroke-width="1"/></pattern>
  <radialGradient id="halo" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="var(--acc)" stop-opacity=".22"/><stop offset=".6" stop-color="var(--acc2)" stop-opacity=".08"/><stop offset="1" stop-color="var(--acc)" stop-opacity="0"/></radialGradient>
  <radialGradient id="halo2" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="var(--acc2)" stop-opacity=".18"/><stop offset="1" stop-color="var(--acc2)" stop-opacity="0"/></radialGradient>
</defs>'''

HEAD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{a}">
<style>
/*FONTS*/
/*THEME*/
.s{{font-family:'SG',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}
.m{{font-family:'JB',ui-monospace,SFMono-Regular,Menlo,monospace}}
.up{{animation:up .7s cubic-bezier(.2,.8,.2,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(14px)}}}}
.pulse{{animation:pulse 3.4s ease-in-out infinite}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
.orbit{{animation:orbit 44s linear infinite}}
@keyframes orbit{{to{{transform:rotate(360deg)}}}}
.orbit-rev{{animation:orbitRev 34s linear infinite}}
@keyframes orbitRev{{to{{transform:rotate(-360deg)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
'''


def card(w, h, glow_cx=None, glow_cy=None, glow_r=300):
    glow = (
        f'<circle cx="{glow_cx}" cy="{glow_cy}" r="{glow_r}" fill="url(#halo)"/>'
        if glow_cx is not None
        else ''
    )
    return (
        f'<rect width="{w}" height="{h}" rx="24" fill="var(--bg)"/>'
        f'<rect width="{w}" height="{h}" rx="24" fill="url(#grid)" opacity=".75"/>'
        f'{glow}'
        f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="23.25" fill="none" stroke="var(--bd)"/>'
    )


def header_bar(eyebrow, title, right_label, w=1200):
    return f'''
<text x="48" y="44" class="m up" font-size="12" font-weight="600" letter-spacing="3" fill="var(--acc)">{esc(eyebrow)}</text>
<text x="{w - 48}" y="44" class="m up" font-size="12" fill="var(--dim)" text-anchor="end">{esc(right_label)}</text>
<text x="48" y="84" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="var(--fg)" style="animation-delay:.06s">{esc(title)}</text>'''


def write_svg(name, body):
    with open(f'src/{name}.svg', 'w', encoding='utf-8') as fh:
        fh.write(body.replace('/*THEME*/', THEME_CSS.strip()))


def fetch_github(extra_repos=()):
    token = os.environ.get('GH_TOKEN') or subprocess.run(
        ['gh', 'auth', 'token'], capture_output=True, text=True
    ).stdout.strip()
    extra_fields = '\n'.join(
        f'  extra_{i}: repository(owner:"{LOGIN}", name:"{name}"){{ name description stargazerCount forkCount pushedAt primaryLanguage{{ name color }} }}'
        for i, name in enumerate(extra_repos)
    )
    query = '''{
      user(login:"%s"){
        name
        bio
        avatarUrl(size: 460)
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
              forkCount
              pushedAt
              primaryLanguage{ name color }
            }
          }
        }
        repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC, orderBy:{field:PUSHED_AT, direction:DESC}){
          nodes{
            name
            description
            stargazerCount
            forkCount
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
%s
    }''' % (LOGIN, extra_fields)
    req = urllib.request.Request(
        'https://api.github.com/graphql',
        json.dumps({'query': query}).encode(),
        {'Authorization': f'bearer {token}', 'User-Agent': 'profile-readme'},
    )
    data = json.load(urllib.request.urlopen(req))['data']
    user = data['user']
    user['_extra_repos'] = {
        v['name']: v
        for k, v in data.items()
        if k.startswith('extra_') and isinstance(v, dict) and v.get('name')
    }
    return user


def build_ascii_portrait(avatar_url, radius=136, step_x=5.2, step_y=5.8):
    """Fetch GitHub avatar and convert a circular crop into vivid colored ASCII SVG text elements."""
    try:
        req = urllib.request.Request(avatar_url, headers={'User-Agent': 'profile-readme'})
        raw = urllib.request.urlopen(req, timeout=15).read()
        im = Image.open(io.BytesIO(raw)).convert('RGB')
    except Exception:
        return ''

    # Trim outer border padding slightly so circular avatars fill the orbital ring edge-to-edge
    w, h = im.size
    inset = int(min(w, h) * 0.08)
    if inset > 0:
        im = im.crop((inset, inset, w - inset, h - inset))

    # Enhance local contrast & color saturation so dark/moody avatars read vividly in ASCII
    im = ImageOps.autocontrast(im, cutoff=2)
    im = ImageEnhance.Contrast(im).enhance(1.3)
    im = ImageEnhance.Color(im).enhance(1.35)

    cols = int((radius * 2) / step_x)
    rows = int((radius * 2) / step_y)
    im = im.resize((cols, rows), Image.Resampling.LANCZOS)
    px = im.load()

    ramp = ':=+*#%@'
    cx = (cols - 1) / 2.0
    cy = (rows - 1) / 2.0
    out = []
    for r in range(rows):
        y = r * step_y - radius + step_y * 0.65
        for c in range(cols):
            nx = (c - cx) / (cols / 2.0)
            ny = (r - cy) / (rows / 2.0)
            dist2 = nx * nx + ny * ny
            if dist2 > 0.95:
                continue
            red, green, blue = px[c, r]
            lum = (0.299 * red + 0.587 * green + 0.114 * blue) / 255.0
            # Gamma-lift luminance so dark hair, hoodies, and night-sky avatars stay detailed
            lum_gamma = lum ** 0.48
            ch = ramp[min(len(ramp) - 1, int(lum_gamma * (len(ramp) - 1)))]
            # Preserve hue while strongly lifting dark shadows above the #090e1c lens backdrop
            rr = min(255, int((red / 255.0) ** 0.45 * 225 + 26))
            gg = min(255, int((green / 255.0) ** 0.45 * 225 + 26))
            bb = min(255, int((blue / 255.0) ** 0.45 * 225 + 32))
            fade = 1.0 if dist2 < 0.78 else max(0.45, 1.0 - (dist2 - 0.78) / 0.20)
            x = c * step_x - radius + step_x * 0.12
            op_attr = '' if fade > 0.96 else f' opacity="{fade:.2f}"'
            out.append(
                f'<text x="{x:.1f}" y="{y:.1f}" fill="#{rr:02x}{gg:02x}{bb:02x}"{op_attr}>{esc(ch)}</text>'
            )
    return ''.join(out)


def layered_3d_text(x, y, text, size):
    """Render bold 3D extruded typography using stepped shadow layers + gradient stroke."""
    layers = []
    for d in range(6, 0, -1):
        op = 0.12 + (7 - d) * 0.05
        col = 'var(--acc2)' if d > 3 else 'var(--acc)'
        layers.append(
            f'<text x="{x + d * 1.6:.1f}" y="{y + d * 1.6:.1f}" class="s" font-size="{size}" '
            f'font-weight="800" letter-spacing="-2" fill="{col}" fill-opacity="{op:.2f}">{esc(text)}</text>'
        )
    layers.append(
        f'<text x="{x}" y="{y}" class="s" font-size="{size}" font-weight="800" letter-spacing="-2" '
        f'fill="var(--fg)" stroke="url(#aurH)" stroke-width="1.1">{esc(text)}</text>'
    )
    return ''.join(layers)


# ---- fetch live data ----
featured_names = CFG.get('featured_repos') or []
excluded_names = set(CFG.get('exclude_repos') or []) | {LOGIN}
desc_overrides = CFG.get('repo_descriptions') or {}
user_data = fetch_github(featured_names)
cal = user_data['contributionsCollection']['contributionCalendar']
gh_followers = user_data['followers']['totalCount']
repos = user_data['repositories']['nodes']
pub_repos_count = len(repos)
total_stars = sum(r.get('stargazerCount', 0) for r in repos)

weeks = [[(dt.date.fromisoformat(d['date']), d['contributionCount']) for d in w_['contributionDays']] for w_ in cal['weeks']]
days = [d for w_ in weeks for d in w_]
today = days[-1][0]
active_days = sum(1 for _, n in days if n > 0)

months = defaultdict(int)
for d, n in days:
    months[(d.year, d.month)] += n
full = {k: v for k, v in months.items() if k != (today.year, today.month)} or months
bk = max(full, key=full.get)
stamp = f'redrawn nightly · {today.day} {today.strftime("%b %Y")}'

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
        best_streak = max(best_streak, run)
    else:
        run = 0

# ---- 1. hero.svg: Living Identity (3D Wordmark + Colored ASCII Portrait + Live Signal Strip) ----
ascii_portrait = build_ascii_portrait(user_data.get('avatarUrl') or f'https://github.com/{LOGIN}.png')
hero_chips = [
    ('AI & ML', 1),
    ('LLMs & Agents', 0),
    ('Python · Cloud', 0),
]
cx_chip = 52
chip_svg = []
for i, (label, hot) in enumerate(hero_chips):
    cw = len(label) * 8.6 + 30
    chip_svg.append(
        f'<g class="up" style="animation-delay:{.35 + i * .07:.2f}s">'
        f'<rect x="{cx_chip:.0f}" y="352" width="{cw:.0f}" height="34" rx="17" fill="var(--tile)" '
        f'stroke="{"var(--acc)" if hot else "var(--bd2)"}"/>'
        f'<text x="{cx_chip + cw / 2:.1f}" y="374" class="m" font-size="13" font-weight="600" '
        f'fill="var(--fg)" text-anchor="middle">{esc(label)}</text></g>'
    )
    cx_chip += cw + 12

hero_metrics = [
    ('REPOSITORIES', fmt(pub_repos_count)),
    ('CONTRIBUTIONS', fmt(cal['totalContributions'])),
    ('BEST STREAK', f'{best_streak}d'),
    ('FOLLOWERS', fmt(gh_followers)),
]
metric_svg = []
for i, (mlabel, mval) in enumerate(hero_metrics):
    mx = 52 + i * 282
    metric_svg.append(
        f'<g transform="translate({mx} 488)" class="up" style="animation-delay:{.42 + i * .07:.2f}s">'
        f'<text class="m" font-size="11" font-weight="600" letter-spacing="2" fill="var(--mut)">{mlabel}</text>'
        f'<text y="38" class="s" font-size="30" font-weight="800" fill="var(--fg)">{esc(mval)}</text>'
        f'<circle class="pulse" cx="210" cy="-4" r="3.5" fill="var(--acc)" style="animation-delay:{i * .5:.1f}s"/></g>'
    )

write_svg(
    'hero',
    HEAD.format(
        w=1200,
        h=560,
        a=esc("Rajya Vardhan .M — Student Developer exploring AI/ML, LLMs, Python & Cloud."),
        css='''
.scan{animation:scan 7s ease-in-out infinite}
@keyframes scan{0%{transform:translateY(-136px);opacity:0}15%{opacity:.85}85%{opacity:.85}100%{transform:translateY(136px);opacity:0}}
.portrait{animation:arrive 1.1s cubic-bezier(.2,.8,.2,1) both}
@keyframes arrive{from{opacity:0;transform:scale(.95)}}
''',
    )
    + SHARED_DEFS.replace('</defs>', '<clipPath id="pclip"><circle cx="0" cy="0" r="136"/></clipPath></defs>')
    + card(1200, 560, glow_cx=920, glow_cy=228, glow_r=290)
    + f'''
<text x="52" y="42" class="m up" font-size="11" font-weight="600" letter-spacing="3" fill="var(--mut)">LIVING IDENTITY // PORTFOLIO</text>
<circle cx="984" cy="38" r="4" fill="#22c55e" class="pulse"/>
<text x="1148" y="42" class="m up" font-size="12" fill="var(--mut)" text-anchor="end">@{LOGIN} · live</text>

<g class="up" style="animation-delay:.08s">
  <text x="52" y="106" class="m" font-size="12" font-weight="700" letter-spacing="3.5" fill="var(--acc)">HELLO, WORLD. I&apos;M</text>
  {layered_3d_text(52, 182, 'Rajya', 78)}
  {layered_3d_text(52, 254, 'Vardhan .M', 66)}
  <rect x="52" y="276" width="168" height="4" rx="2" fill="url(#aurH)"/>
  <text x="52" y="310" class="s" font-size="20" font-weight="600" fill="var(--fg)">Student Developer · AI/ML · Python · Cloud</text>
  <text x="52" y="336" class="m" font-size="13" fill="var(--mut)">Exploring LLMs, multi-agent systems &amp; real-world tools.</text>
</g>
{''.join(chip_svg)}

<g transform="translate(920 228)">
  <circle r="186" fill="url(#halo2)"/>
  <g class="orbit">
    <circle r="166" fill="none" stroke="url(#aur)" stroke-width="2" stroke-dasharray="88 24 4 24" stroke-linecap="round"/>
  </g>
  <g class="orbit-rev">
    <circle r="150" fill="none" stroke="var(--acc2)" stroke-opacity=".35" stroke-width="1.2" stroke-dasharray="36 18"/>
  </g>
  <circle r="138" fill="#090e1c" stroke="var(--bd2)" stroke-width="1.5"/>
  <g clip-path="url(#pclip)">
    <g class="portrait m" font-size="6.1" font-weight="700">{ascii_portrait}</g>
    <line class="scan" x1="-140" y1="0" x2="140" y2="0" stroke="url(#aurH)" stroke-width="2.2"/>
  </g>
</g>

<line x1="48" y1="448" x2="1152" y2="448" stroke="var(--bd)"/>
{''.join(metric_svg)}
</svg>''',
)

# ---- 2. wordmark.svg: 3D ASCII Terminal Banner ----
ASCII_3D_WORDMARK = [
    r"  _____           _                      __  __ ",
    r" |  __ \         (_)                    |  \/  |",
    r" | |__) |__ _     _ _   _  __ _         | \  / |",
    r" |  _  // _` |   | | | | |/ _` |        | |\/| |",
    r" | | \ \ (_| |   | | |_| | (_| |   _    | |  | |",
    r" |_|  \_\__,_|   | |\__, |\__,_|  (_)   |_|  |_|",
    r"                _/ | __/ |                      ",
    r"               |__/ |___/                       ",
]
wm_shadow = ''.join(
    f'<text xml:space="preserve" x="76" y="{104 + i * 20}" class="m" font-size="16.5" font-weight="700" fill="var(--acc2)" fill-opacity=".35">{esc(line)}</text>'
    for i, line in enumerate(ASCII_3D_WORDMARK)
)
wm_front = ''.join(
    f'<text xml:space="preserve" x="72" y="{100 + i * 20}" class="m" font-size="16.5" font-weight="700" fill="url(#aurH)">{esc(line)}</text>'
    for i, line in enumerate(ASCII_3D_WORDMARK)
)
write_svg(
    'wordmark',
    HEAD.format(
        w=1200,
        h=286,
        a=esc('3D ASCII wordmark terminal: Rajya .M'),
        css='''
.wipe{animation:wipe 1.8s cubic-bezier(.2,.8,.2,1) both}
@keyframes wipe{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}
.blink{animation:bl 1.1s steps(1) infinite}
@keyframes bl{50%{opacity:0}}
''',
    )
    + SHARED_DEFS
    + card(1200, 286)
    + f'''
<rect x="20" y="20" width="1160" height="246" rx="16" fill="var(--term)" stroke="var(--bd)"/>
<path d="M20 36 a16 16 0 0 1 16 -16 h1128 a16 16 0 0 1 16 16 v24 h-1160 z" fill="var(--bg2)"/>
<line x1="20" y1="60" x2="1180" y2="60" stroke="var(--bd)"/>
<circle cx="44" cy="40" r="6" fill="#ff5f56"/><circle cx="64" cy="40" r="6" fill="#ffbd2e"/><circle cx="84" cy="40" r="6" fill="#27c93f"/>
<text x="600" y="45" class="m" font-size="13" fill="var(--mut)" text-anchor="middle">{LOGIN}@github: ~$ ./wordmark.sh --3d</text>
<g class="wipe">{wm_shadow}{wm_front}</g>
<line x1="650" y1="88" x2="650" y2="236" stroke="var(--bd)"/>
<g transform="translate(682 104)" class="up" style="animation-delay:.3s">
  <text class="m" font-size="12" font-weight="700" letter-spacing="2" fill="var(--acc)">WHOAMI // SIGNAL</text>
  <text y="34" class="s" font-size="22" font-weight="800" fill="var(--fg)">Learning. Building. Improving.</text>
  <text y="64" class="m" font-size="13" fill="var(--sub)">&gt; role:   student developer · ai/ml &amp; cloud</text>
  <text y="88" class="m" font-size="13" fill="var(--sub)">&gt; stack:  python · scikit-learn · mlflow · kotlin</text>
  <text y="112" class="m" font-size="13" fill="var(--sub)">&gt; focus:  llms · multi-agent systems · hackathons</text>
  <text y="138" class="m" font-size="13" font-weight="700" fill="var(--acc)">$ <tspan fill="var(--fg)">ready_to_ship</tspan></text>
  <rect x="136" y="125" width="9" height="16" fill="var(--acc)" class="blink"/>
</g>
</svg>''',
)

# ---- 3. Link buttons (btn-github, btn-linkedin, btn-instagram, btn-email) ----
buttons = [
    ('btn-github', 'GitHub', f'@{LOGIN}', 1),
    ('btn-linkedin', 'LinkedIn', '@rajya-vardhan', 0),
    ('btn-instagram', 'Instagram', '@rajyavardhan_26', 0),
    ('btn-email', 'Email', 'rajyavardhan200@gmail.com', 0),
]
for bname, label, sub, hot in buttons:
    bw = int(len(label) * 10.6 + len(sub) * 8.6 + 60)
    fill = 'url(#aur)' if hot else 'var(--tile)'
    bd = 'none' if hot else 'var(--bd2)'
    fg = 'var(--acc-fg)' if hot else 'var(--fg)'
    sub_col = 'var(--acc-fg)' if hot else 'var(--mut)'
    write_svg(
        bname,
        HEAD.format(w=bw, h=46, a=esc(f'{label} {sub}'), css='')
        + SHARED_DEFS
        + f'''<rect x="1" y="1" width="{bw-2}" height="44" rx="12" fill="{fill}" stroke="{bd}"/>
<text x="22" y="29" class="m" font-size="16" font-weight="700" fill="{fg}">{esc(label)}<tspan font-weight="400" font-size="13.5" fill="{sub_col}" fill-opacity="{".85" if hot else "1"}" dx="14">{esc(sub)}</tspan></text>
</svg>''',
    )

# ---- 4. highlights.svg: "What moves the work" (3 animated focus cards) ----
focus_cards = [
    (
        '01',
        'AI & LLMs',
        'Multi-agent orchestration & ML',
        'Building practical LLM workflows, scikit-learn models & MLflow tracking.',
        '''<circle cx="290" cy="64" r="26" fill="none" stroke="var(--acc)" stroke-opacity=".42" stroke-width="1.4" stroke-dasharray="6 4" class="orbit" style="transform-origin:290px 64px"/>
           <circle cx="290" cy="64" r="6" fill="var(--acc)" class="pulse"/>
           <circle cx="268" cy="48" r="3.5" fill="var(--acc2)"/><circle cx="312" cy="80" r="3.5" fill="var(--acc3)"/>
           <path d="M268 48 L290 64 L312 80" fill="none" stroke="url(#aurH)" stroke-width="1.6" class="draw" pathLength="1"/>''',
    ),
    (
        '02',
        'Python & Systems',
        'Clean code & real-world tools',
        'Turning ideas into fast CLI tools, data pipelines & Kotlin/JS apps.',
        '''<rect x="266" y="42" width="48" height="44" rx="10" fill="var(--bg2)" stroke="var(--bd2)"/>
           <path d="M278 58 L286 64 L278 70 M291 70 H302" fill="none" stroke="var(--acc)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="draw" pathLength="1"/>''',
    ),
    (
        '03',
        'Cloud & Craft',
        'Shipping in public & hackathons',
        'Exploring cloud architectures, open-source workflows & daily iteration.',
        '''<path d="M266 78 C276 74 282 56 294 54 C304 52 312 44 316 40" fill="none" stroke="url(#aurH)" stroke-width="2.2" stroke-linecap="round" class="draw" pathLength="1"/>
           <circle cx="316" cy="40" r="4.5" fill="var(--acc2)" class="pulse"/>
           <circle cx="266" cy="78" r="3.5" fill="var(--acc)"/>''',
    ),
]
hl_cards = []
for i, (num, title, sub, desc, icon_svg) in enumerate(focus_cards):
    hx = 48 + i * 376
    wrapped = textwrap.wrap(desc, width=38)[:2]
    desc_lines = ''.join(
        f'<text x="24" y="{152 + li * 20}" class="m" font-size="12.5" fill="var(--mut)">{esc(line)}</text>'
        for li, line in enumerate(wrapped)
    )
    hl_cards.append(
        f'<g transform="translate({hx} 112)" class="up" style="animation-delay:{.14 + i * .08:.2f}s">'
        f'<rect width="352" height="206" rx="18" fill="var(--tile)" stroke="var(--bd)"/>'
        f'<text x="24" y="48" class="m" font-size="28" font-weight="800" fill="url(#aur)">{num}</text>'
        f'{icon_svg}'
        f'<text x="24" y="96" class="s" font-size="22" font-weight="800" fill="var(--fg)">{esc(title)}</text>'
        f'<text x="24" y="120" class="m" font-size="13" font-weight="600" fill="var(--acc)">{esc(sub)}</text>'
        f'{desc_lines}'
        f'</g>'
    )

write_svg(
    'highlights',
    HEAD.format(
        w=1200,
        h=356,
        a=esc('Current focus: AI & LLMs, Python & Systems, Cloud & Craft.'),
        css='.draw{stroke-dasharray:1;animation:draw 4.5s ease-in-out infinite}@keyframes draw{0%{stroke-dashoffset:1}35%,80%{stroke-dashoffset:0}100%{stroke-dashoffset:-1}}',
    )
    + SHARED_DEFS
    + card(1200, 356, glow_cx=600, glow_cy=180, glow_r=380)
    + header_bar('CURRENT FOCUS', 'What moves the work', '3 active pillars')
    + ''.join(hl_cards)
    + '</svg>',
)

# ---- 5. stack.svg: Technology Spectrum (Live languages + core toolkit) ----
lang_bytes = defaultdict(int)
lang_colors = {}
for repo in repos:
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
lang_cards = []
for i, (lname, sz) in enumerate(top_langs):
    pct = sz / total_bytes
    w_seg = bar_w * (sz / top_sum)
    col = lang_colors.get(lname, '#60a5fa')
    rx_attr = ' rx="7"' if i == 0 or i == len(top_langs) - 1 else ''
    segs.append(
        f'<rect x="{seg_x:.1f}" y="112" width="{max(w_seg - 4, 6):.1f}" height="14"{rx_attr} '
        f'fill="{esc(col)}" class="bar" style="animation-delay:{.12 + i * .06:.2f}s"/>'
    )
    seg_x += w_seg

    lx = 48 + (i % 3) * 374
    ly = 148 + (i // 3) * 62
    meter_w = max(12.0, 310.0 * min(pct * 1.15, 1.0))
    lang_cards.append(
        f'<g transform="translate({lx} {ly})" class="up" style="animation-delay:{.2 + i * .06:.2f}s">'
        f'<rect width="356" height="50" rx="12" fill="var(--tile)" stroke="var(--bd)"/>'
        f'<circle cx="20" cy="21" r="5.5" fill="{esc(col)}"/>'
        f'<text x="36" y="25" class="m" font-size="14" font-weight="700" fill="var(--fg)">{esc(lname)}</text>'
        f'<text x="336" y="25" class="m" font-size="13" fill="var(--mut)" text-anchor="end">{pct:.1%}</text>'
        f'<rect x="20" y="36" width="316" height="4" rx="2" fill="var(--track)"/>'
        f'<rect x="20" y="36" width="{meter_w:.1f}" height="4" rx="2" fill="{esc(col)}" class="bar" style="animation-delay:{.3 + i * .06:.2f}s"/>'
        f'</g>'
    )

tools = ['scikit-learn', 'MLflow', 'Pandas', 'NumPy', 'Plotly', 'MySQL', 'Git', 'Linux']
tx = 48
tool_pills = []
for i, tool in enumerate(tools):
    tw = len(tool) * 8.4 + 26
    tool_pills.append(
        f'<g class="up" style="animation-delay:{.42 + i * .04:.2f}s">'
        f'<rect x="{tx:.0f}" y="286" width="{tw:.0f}" height="28" rx="8" fill="var(--bg2)" stroke="var(--bd)"/>'
        f'<text x="{tx + tw / 2:.1f}" y="304" class="m" font-size="12" fill="var(--sub)" text-anchor="middle">{esc(tool)}</text></g>'
    )
    tx += tw + 10

write_svg(
    'stack',
    HEAD.format(
        w=1200,
        h=340,
        a=esc('Technology spectrum: ' + ', '.join(f'{k} {v/total_bytes:.0%}' for k, v in top_langs)),
        css='.bar{transform-box:fill-box;transform-origin:left;animation:gr .9s cubic-bezier(.2,.8,.2,1) both}@keyframes gr{from{transform:scaleX(0)}}',
    )
    + SHARED_DEFS
    + card(1200, 340, glow_cx=240, glow_cy=160, glow_r=280)
    + header_bar('TECHNOLOGY SPECTRUM', 'The tools behind the signal', f'across {pub_repos_count} public repos')
    + ''.join(segs)
    + ''.join(lang_cards)
    + ''.join(tool_pills)
    + '</svg>',
)

# ---- 6. projects.svg: Constellation Launch Timeline + 4 Featured Cards ----
pinned = (user_data.get('pinnedItems') or {}).get('nodes') or []
repo_map = {r['name']: r for r in repos}
repo_map.update(user_data.get('_extra_repos') or {})
for r in pinned:
    repo_map.setdefault(r['name'], r)

chosen, seen_names = [], set()
for name in featured_names:
    if name in repo_map and name not in excluded_names and name not in seen_names:
        chosen.append(repo_map[name])
        seen_names.add(name)

candidates = pinned + [r for r in repos if r.get('description')] + [r for r in repos if not r.get('description')]
for r in candidates:
    if len(chosen) >= 4:
        break
    if r['name'] not in excluded_names and r['name'] not in seen_names:
        chosen.append(r)
        seen_names.add(r['name'])

projects = [
    (
        r['name'],
        r.get('description') or desc_overrides.get(r['name']) or 'Public repository built and shared on GitHub.',
        (r.get('primaryLanguage') or {}).get('name') or 'Code',
        (r.get('primaryLanguage') or {}).get('color') or '#60a5fa',
        r.get('stargazerCount', 0),
        (r.get('pushedAt') or '')[:10],
    )
    for r in chosen[:4]
]

nodes_svg = []
proj_cards = []
for i, (pname, pdesc, plang, pcol, pstars, ppushed) in enumerate(projects):
    nx = 178 + i * 281
    ny = 166
    nodes_svg.append(
        f'<g class="up" style="animation-delay:{.15 + i * .08:.2f}s">'
        f'<circle cx="{nx}" cy="{ny}" r="30" fill="{esc(pcol)}" fill-opacity=".12" stroke="{esc(pcol)}" '
        f'stroke-width="1.8" stroke-dasharray="16 8" class="orbit" style="transform-origin:{nx}px {ny}px"/>'
        f'<circle cx="{nx}" cy="{ny}" r="9" fill="{esc(pcol)}" class="pulse" style="animation-delay:{i * .4:.1f}s"/>'
        f'<text x="{nx}" y="{ny - 42}" class="m" font-size="11" font-weight="700" fill="var(--mut)" text-anchor="middle">0{i + 1}</text>'
        f'<line x1="{nx}" y1="{ny + 34}" x2="{nx}" y2="238" stroke="var(--bd2)" stroke-dasharray="3 3"/>'
        f'</g>'
    )

    cx = 48 + i * 281
    clean_desc = clean_ascii(pdesc)
    all_lines = textwrap.wrap(clean_desc, width=31)
    wrapped = all_lines[:3]
    if len(all_lines) > 3:
        wrapped[-1] = wrapped[-1][:27].rstrip() + '...'
    desc_svg = ''.join(
        f'<text x="20" y="{94 + li * 19}" class="m" font-size="12" fill="var(--mut)">{esc(line)}</text>'
        for li, line in enumerate(wrapped)
    )
    title_txt = trunc(pname, 17 if sum(c.isupper() for c in pname) > 6 else 20)
    proj_cards.append(
        f'<g transform="translate({cx} 238)" class="up" style="animation-delay:{.22 + i * .08:.2f}s">'
        f'<rect width="260" height="186" rx="16" fill="var(--tile)" stroke="var(--bd)"/>'
        f'<rect x="20" y="18" width="{len(plang) * 7.6 + 26:.0f}" height="22" rx="11" fill="var(--bg2)" stroke="var(--bd)"/>'
        f'<circle cx="31" cy="29" r="4" fill="{esc(pcol)}"/>'
        f'<text x="41" y="33" class="m" font-size="11" font-weight="600" fill="var(--sub)">{esc(plang)}</text>'
        f'<text x="240" y="33" class="m" font-size="11" fill="var(--dim)" text-anchor="end">{esc(ppushed[:7])}</text>'
        f'<text x="20" y="68" class="s" font-size="18.5" font-weight="800" fill="var(--fg)">{esc(title_txt)}</text>'
        f'{desc_svg}'
        f'<polygon points="25,156 26.8,160 31,160.4 27.8,163.2 28.8,167.3 25,165 21.2,167.3 22.2,163.2 19,160.4 23.2,160" fill="var(--acc)"/>'
        f'<text x="37" y="166" class="m" font-size="11.5" fill="var(--acc)">{pstars} · view repo</text>'
        f'</g>'
    )

write_svg(
    'projects',
    HEAD.format(
        w=1200,
        h=454,
        a=esc('Featured projects: ' + ', '.join(p[0] for p in projects)),
        css='.flow{stroke-dasharray:10 8;animation:flow 4s linear infinite}@keyframes flow{to{stroke-dashoffset:-72}}',
    )
    + SHARED_DEFS
    + card(1200, 454, glow_cx=600, glow_cy=180, glow_r=380)
    + header_bar('FEATURED REEL', 'Built, shipped, shared', 'synced from github')
    + '<line x1="178" y1="166" x2="1021" y2="166" stroke="var(--bd)" stroke-width="2"/>'
    + '<line x1="178" y1="166" x2="1021" y2="166" stroke="url(#aurH)" stroke-width="2" class="flow"/>'
    + ''.join(nodes_svg)
    + ''.join(proj_cards)
    + '</svg>',
)

# ---- 7. now.svg: Currently Shipping live commit beacon ----
latest_repo = None
for r in repos:
    tgt = (r.get('defaultBranchRef') or {}).get('target') or {}
    msg = tgt.get('messageHeadline') or ''
    if msg and msg != 'Redraw cards' and r['name'] != LOGIN:
        latest_repo = (r['name'], msg, tgt.get('oid', '')[:7], (tgt.get('committedDate') or '')[:10])
        break
if not latest_repo and repos:
    r = repos[0]
    tgt = (r.get('defaultBranchRef') or {}).get('target') or {}
    latest_repo = (r['name'], tgt.get('messageHeadline', 'Shipping code'), tgt.get('oid', '')[:7], (tgt.get('committedDate') or '')[:10])

r_name, r_msg, r_sha, r_date = latest_repo or (LOGIN, 'Building AI/ML & Python tools', 'main', str(today))
write_svg(
    'now',
    HEAD.format(
        w=1200,
        h=142,
        a=esc(f'Currently shipping in {r_name}: {r_msg} ({r_sha}) on {r_date}.'),
        css='',
    )
    + SHARED_DEFS
    + card(1200, 142)
    + f'''
<circle cx="58" cy="46" r="5.5" fill="#22c55e" class="pulse"/>
<text x="74" y="50" class="m up" font-size="12" font-weight="700" letter-spacing="2.5" fill="var(--acc)">CURRENTLY SHIPPING</text>
<text x="1152" y="50" class="m up" font-size="12" fill="var(--dim)" text-anchor="end">{esc(r_sha)} · {esc(r_date)}</text>
<text x="48" y="98" class="s up" font-size="28" font-weight="800" letter-spacing="-0.6" fill="var(--fg)" style="animation-delay:.08s">{esc(trunc(r_name, 26))}<tspan class="m" font-size="16" font-weight="400" fill="var(--mut)" dx="16">{esc(trunc(r_msg, 52))}</tspan></text>
<g class="up" style="animation-delay:.16s"><rect x="1028" y="72" width="124" height="36" rx="10" fill="var(--tile)" stroke="var(--bd2)"/><text x="1090" y="95" class="m" font-size="13" font-weight="700" fill="var(--acc)" text-anchor="middle">open repo</text></g>
</svg>''',
)

# ---- 8. stats.svg: Momentum, made visible ----
yr = [(d, n) for d, n in days if d > today - dt.timedelta(days=365)]
bd_day, bd_n = max(yr, key=lambda x: x[1])
stat_tiles = [
    (fmt(cal['totalContributions']), ['contributions in', 'the last year'], 1),
    (fmt(full[bk]), ['top month,', dt.date(bk[0], bk[1], 1).strftime('%b %Y')], 0),
    (fmt(bd_n), ['best single day,', f'{bd_day.day} {bd_day.strftime("%b %Y")}'], 0),
    (f'{cur_streak}d', ['current streak,', f'best {best_streak}d · {active_days}d active'], 0),
]
st_svg = []
for i, (big, small, hot) in enumerate(stat_tiles):
    sx = 48 + i * 280
    bg = 'url(#aur)' if hot else 'var(--tile)'
    bd = 'none' if hot else 'var(--bd)'
    fg = 'var(--acc-fg)' if hot else 'var(--fg)'
    sub = 'var(--acc-fg)' if hot else 'var(--mut)'
    st_svg.append(
        f'<g transform="translate({sx} 112)" class="up" style="animation-delay:{.14 + i * .08:.2f}s">'
        f'<rect width="264" height="172" rx="18" fill="{bg}" stroke="{bd}"/>'
        f'<text x="22" y="76" class="s" font-size="56" font-weight="800" letter-spacing="-2" fill="{fg}">{esc(big)}</text>'
        f'<text x="22" y="114" class="m" font-size="13" fill="{sub}" fill-opacity="{".88" if hot else "1"}">{esc(small[0])}</text>'
        f'<text x="22" y="136" class="m" font-size="13" fill="{sub}" fill-opacity="{".88" if hot else "1"}">{esc(small[1])}</text>'
        f'</g>'
    )

write_svg(
    'stats',
    HEAD.format(
        w=1200,
        h=320,
        a=esc(f"Momentum: {stat_tiles[0][0]} contributions, {stat_tiles[1][0]} in top month, {stat_tiles[2][0]} peak day, {cur_streak}d streak."),
        css='',
    )
    + SHARED_DEFS
    + card(1200, 320, glow_cx=180, glow_cy=200, glow_r=260)
    + header_bar('PROFILE SIGNAL', 'Momentum, made visible', stamp)
    + ''.join(st_svg)
    + '</svg>',
)

# ---- 9. heatmap.svg: Contribution Energy Field (last 26 weeks) ----
last = weeks[-26:]
vals = sorted(n for w_ in last for _, n in w_ if n)
cut = [vals[int(len(vals) * f)] for f in (.25, .5, .75)] if vals else [1, 2, 3]


def shade_cls(n):
    if not n:
        return 'c0'
    return ['c1', 'c2', 'c3', 'c4'][sum(n > c for c in cut)]


cells, labels, seen = [], [], set()
for ci, w_ in enumerate(last):
    x = 48 + ci * 42.4
    for d, n in w_:
        if d.month not in seen and (d.day <= 7 or ci == 0):
            seen.add(d.month)
            labels.append(f'<text x="{x:.1f}" y="124" class="m" font-size="13" fill="var(--mut)">{mon(d)}</text>')
        y = 140 + ((d.weekday() + 1) % 7) * 40.5
        cls = shade_cls(n)
        pulse_cls = ' pulse' if cls == 'c4' else ''
        cells.append(
            f'<g class="pop" style="animation-delay:{ci * .025:.3f}s">'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="35" height="35" rx="8" fill="var(--{cls})" class="{pulse_cls.strip()}"/>'
            + (f'<text x="{x + 17.5:.1f}" y="{y + 22:.1f}" class="m" font-size="11" font-weight="700" fill="var(--{cls}t)" text-anchor="middle">{n}</text>' if n else '')
            + '</g>'
        )

six = sum(n for w_ in last for _, n in w_)
legend = ''.join(f'<rect x="{1000 + k * 22}" y="438" width="16" height="16" rx="4" fill="var(--c{k})"/>' for k in range(5))
write_svg(
    'heatmap',
    HEAD.format(
        w=1200,
        h=474,
        a=esc(f'{fmt(six)} contributions in the last 6 months.'),
        css='.pop{transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.34,1.56,.64,1) both}@keyframes pop{from{opacity:0;transform:scale(.4)}}',
    )
    + SHARED_DEFS
    + card(1200, 474, glow_cx=900, glow_cy=260, glow_r=320)
    + header_bar('CONTRIBUTION ENERGY', 'Every day leaves a trace', f'{fmt(six)} contributions · last 6 months')
    + ''.join(labels)
    + ''.join(cells)
    + f'''
<text x="48" y="451" class="m" font-size="13" fill="var(--dim)">{active_days} active days in the last year · current streak {cur_streak}d</text>
<text x="990" y="451" class="m" font-size="13" fill="var(--dim)" text-anchor="end">less</text>{legend}<text x="1112" y="451" class="m" font-size="13" fill="var(--dim)">more</text>
</svg>''',
)

# ---- 10. social.svg: Open Channel CTA ----
write_svg(
    'social',
    HEAD.format(
        w=1200,
        h=240,
        a=esc('Open to AI/ML, Python, Cloud & hackathon collaborations. Email rajyavardhan200@gmail.com.'),
        css='',
    )
    + SHARED_DEFS
    + card(1200, 240, glow_cx=1020, glow_cy=120, glow_r=220)
    + f'''
<text x="48" y="46" class="m up" font-size="12" font-weight="600" letter-spacing="3" fill="var(--acc)">OPEN CHANNEL</text>
<text x="48" y="96" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="var(--fg)" style="animation-delay:.08s">Keep the signal moving</text>
<text x="48" y="132" class="m up" font-size="14" fill="var(--mut)" style="animation-delay:.14s">Open to AI/ML, Python, Cloud &amp; hackathon collaborations.</text>
<g class="up" style="animation-delay:.2s">
  <rect x="48" y="160" width="290" height="44" rx="12" fill="url(#aur)"/>
  <text x="193" y="187" class="m" font-size="14" font-weight="700" fill="var(--acc-fg)" text-anchor="middle">rajyavardhan200@gmail.com</text>
</g>
<g transform="translate(1010 120)">
  <circle r="86" fill="var(--acc)" fill-opacity=".06" stroke="var(--bd)"/>
  <g class="orbit"><circle r="66" fill="none" stroke="url(#aur)" stroke-width="1.8" stroke-dasharray="48 16 4 16"/></g>
  <g class="orbit-rev"><circle r="44" fill="none" stroke="var(--acc2)" stroke-opacity=".45" stroke-width="1.4" stroke-dasharray="24 12"/></g>
  <circle r="10" fill="url(#aur)" class="pulse"/>
  <circle cx="66" cy="0" r="4" fill="var(--acc3)" class="orbit" style="transform-origin:0 0"/>
</g>
</svg>''',
)

print(
    'drawn',
    today,
    '| last year:',
    cal['totalContributions'],
    '| top month:',
    full[bk],
    '| streak:',
    cur_streak,
    'best:',
    best_streak,
    '| gh followers:',
    gh_followers,
    '| langs:',
    len(top_langs),
    '| projects:',
    len(projects),
    '| now:',
    r_name,
)
