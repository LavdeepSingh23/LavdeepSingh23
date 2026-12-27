#!/usr/bin/env python3
"""Builds the pixel profile README as a stack of picture slices: assets/<slice>-light.svg and assets/<slice>-dark.svg.

It is drawn as ONE continuous scene and then cut into slices, so that every slice can carry its own link in README.md
while the page still looks like a single picture. Slices are listed in assets/slices.json.

  * EDIT THE WORDS in the CONTENT block right below. Nothing else needs touching for normal updates.
  * live data (contributions, commits, weather) is fetched on every run; offline it falls back to live_snapshot.json
  * standard library only. The avatar comes from avatar_cells.json, the cat from cat_cells.json.

Run from anywhere:   python scripts/generate_page.py"""
import os, re, sys, math, json, random, datetime, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'assets')
sys.path.insert(0, HERE)
import pxlib as px

# =========================================================================== CONTENT
NAME = 'LAVDEEP SINGH'
DEGREE_LINE = 'COMPUTER ENGG . THAPAR INSTITUTE . 2028'
HERO_LINES = [('BEST PAPER AWARD . IEEE PUBLISHED', 'gold'), ('2X HACKATHON WINNER', 'ink'), ('OPEN TO INTERNSHIPS 2027', 'accent')]

CARD = [  # label, value
    ('OPEN TO', 'ML + ROBOTICS INTERNSHIPS'), ('NOW ON', 'EV BATTERY REMAINING LIFE'), ('FOCUS', 'RL, NLP, APPLIED ML'), ('INTERESTS', 'PIXEL ART, PLATFORMERS')]

PAPERS = [  # both get exactly the same space. slice name, icon, award, venue, title, big number, notes, one-liner, team, scene
    dict(slice='paper', icon='trophy', award='BEST PAPER AWARD', where='IPROMM 2026 . AI/ML ROBOTICS THEME',
         title='DT-PPO: TEMPORAL VALUE CONSISTENCY FOR STABLE POLICY OPTIMIZATION IN AUTONOMOUS ROBOTIC SYSTEMS',
         big='~21%', notes=['MORE REWARD THAN PPO', '540 ITERATIONS,', 'SIMULATED ANYMAL-B'],
         line='TEMPORAL CONSISTENCY ADDED TO THE CRITIC LOSS.', team='SANJAM WADHWA . DR. SACHIN KANSAL', scene='robot'),
    dict(slice='ieee', icon='paper', award='IEEE PUBLISHED', where='COMPUTINGCON 2025 . ON IEEE XPLORE',
         title='ENHANCED DIABETES PREDICTION USING ENSEMBLE LEARNING AND SPARSEPCA BASED FEATURE REDUCTION',
         big='94.6%', notes=['ACCURACY. 92.9% F1.', 'SPARSEPCA + OPTUNA.', 'BEAT ALL 7 BASELINES'],
         line='35 SPARSEPCA COMPONENTS, STACKED ENSEMBLE.', team='SANJAM WADHWA . DR. RINKLE RANI', scene='race')]
RACE = [('SVC', 83.5), ('R.FOREST', 91.5), ('XGBOOST', 92.3), ('ADABOOST', 93.6), ('CATBOOST', 93.9), ('OURS', 94.6)]   # accuracy, from the repo notebook

WINS = [  # scene, label, title, sub   (big gold cards)
    ('medal', 'BEST PAPER', 'DT-PPO', 'IPROMM . DEC 2026'), ('press', 'PUBLISHED', 'DIABETES ML', 'IEEE . DEC 2025'),
    ('laptop', 'WINNER', 'NIOHACK', 'HACKATHON . SEP 26'), ('atom', 'WINNER', 'QUANTUMHACKS', 'HACKATHON . AUG 26')]
ALSO = [('flag', 'OOSC 4.0 FINALIST', 'IIIT ALLAHABAD'), ('medal', 'HACKMOL 6.0', 'TOP 10'), ('bulb', 'RESEARCH FELLOW', 'UNDERGRAD . NLP'),
        ('star', 'GOOGLE GEMINI', 'STUDENT AMBASSADOR'), ('shield', 'PLACEMENT REP', 'STUDENT REP . TIET')]

CHECKPOINTS = [  # name, date, gold?
    ('THAPAR', 'AUG 24', 0), ('HACKMOL', 'APR 25', 0), ('IEEE', 'DEC 25', 1), ('FELLOW', 'JAN 26', 0), ('GEMINI', 'JUN 26', 0),
    ('OOSC', 'AUG 26', 0), ('QUANTUM', 'AUG 26', 1), ('NIOHACK', 'SEP 26', 1), ('REP', 'SEP 26', 0), ('DT-PPO', 'DEC 26', 1)]

SKILLS = [  # branch, skills, where it was used
    ('RL', ['PPO', 'DT-PPO'], 'THE DT-PPO PAPER'), ('NLP', ['SENTENCE-BERT', 'TF-IDF'], 'SO-DEDUPE'),
    ('CLUSTERING', ['K-MEANS', 'DBSCAN', 'PCA'], 'ENERLYTICS, SO-DEDUPE'), ('ENSEMBLES', ['RANDOM FOREST', 'XGBOOST', 'CATBOOST'], 'THE IEEE PAPER'),
    ('TUNING', ['OPTUNA'], 'THE IEEE PAPER'), ('DATABASES', ['MYSQL', 'PL/SQL', 'TRIGGERS'], 'ACADHUB, CAMPUSCARE'),
    ('FULL STACK', ['FASTAPI', 'REACT', 'REDIS'], 'CAMPUSCARE')]
BASE = [('LANGUAGES', 'PYTHON . C++ . C . JAVA . SQL'), ('ML KIT', 'SKLEARN . PANDAS . NUMPY . TENSORFLOW'), ('TOOLS', 'GIT . GITHUB . JUPYTER . STREAMLIT')]

WORLD = dict(  # key: x, y inside the panel, label, kind (paper / project / next / skill)
    dt=(62, 36, 'DT-PPO', 'paper'), ie=(238, 36, 'IEEE DIABETES', 'paper'), ev=(50, 86, 'EV BATTERY RUL', 'next'), en=(258, 92, 'ENERLYTICS', 'project'),
    so=(124, 112, 'SO-DEDUPE', 'project'), ac=(206, 146, 'ACADHUB', 'project'), ca=(56, 146, 'CAMPUSCARE', 'project'), po=(272, 150, 'POPCORNKEYS', 'project'),
    ml=(148, 58, 'MACHINE LEARNING', 'skill'), rl=(112, 34, 'RL', 'skill'), pca=(258, 60, 'PCA', 'skill'), km=(192, 96, 'K-MEANS', 'skill'), nl=(118, 86, 'NLP', 'skill'),
    sq=(130, 152, 'MYSQL', 'skill'), st=(238, 120, 'STREAMLIT', 'skill'))
LINKS = [('dt', 'rl'), ('rl', 'ml'), ('ie', 'ml'), ('ev', 'ml'), ('ie', 'pca'), ('pca', 'en'), ('en', 'km'), ('km', 'so'), ('so', 'nl'), ('nl', 'ml'), ('km', 'ml'),
         ('en', 'st'), ('st', 'ac'), ('ac', 'sq'), ('sq', 'ca')]

CONTACT = [('linkedin', 'in', 'LINKEDIN', 'IN/LAVDEEP-SINGH-109802210'), ('github', 'code', 'GITHUB', 'LAVDEEPSINGH23'), ('email', 'mail', 'EMAIL', 'ITS.LAVDEEP.SINGH@GMAIL.COM')]

SHOW_COMMITS = True                   # False hides the latest-commits list
WEATHER_AT = ('30.34', '76.39')      # Patiala
# =========================================================================== /CONTENT

WC = 450                   # page width in pixel cells
L, R = 26, 424             # content column
TRACK = 11                 # x of the path down the left side
LINE = 11                  # body line pitch
SCALE = 2                  # 450 cells -> 900px
TOTAL = 9                  # numbered sections
USER = os.environ.get('GH_USER', 'LavdeepSingh23')
TOKEN = os.environ.get('GITHUB_TOKEN', '')
TZ = int(os.environ.get('TZ_OFFSET_MIN', '330'))
MON = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']

# one accent for headings, gold only for wins, one quiet colour for labels; c0..c3 are data colours (clusters, scenes)
px.THEMES['dark'].update(accent='#ff8a7a', label='#7cc4e8', dim='#93a1c4', divider='#38426e', panel='#0a1030', edge='#2f3b70', edge_hi='#4a5aa0',
                         empty='#171d3d', c0='#9b8cff', c1='#3fd6a8', c2='#f5c542', c3='#4cc9f0', metal='#c9d2ee', metal_d='#6d79a8', goldf='#f5c542')
px.THEMES['light'].update(accent='#067a53', label='#0b5f99', dim='#46607d', divider='#86a8c8', panel='#ffffff', edge='#8fb0d0', edge_hi='#ffffff',
                          gold='#a05a00', empty='#d5e3f0', c0='#6b4fd0', c1='#0f9a6b', c2='#d98a00', c3='#1786c9', metal='#5b6f8c', metal_d='#93a7c0', goldf='#e09a10')
px.ICONS.update({
    'in': ["XX......", "XX......", "........", "XX.XXXX.", "XX.XX.XX", "XX.XX.XX", "XX.XX.XX", "XX.XX.XX"],
    'mail': ["........", "XXXXXXXX", "XX....XX", "X.X..X.X", "X..XX..X", "X......X", "XXXXXXXX", "........"],
    'code': ["........", "..X..X..", ".X....X.", "X......X", "X......X", ".X....X.", "..X..X..", "........"],
    'card': ["........", "XXXXXXXX", "X......X", "X.XX.X.X", "X.XX...X", "X....X.X", "XXXXXXXX", "........"],
    'sword': ["......XX", ".....XXX", "....XXX.", "X..XXX..", "XXXXX...", ".XXX....", "XXXX....", "XX.X...."],
    'chart': ["X.......", "XX......", "X.X.....", "X..X....", "X...XX..", "X.....XX", "X.......", "XXXXXXXX"],
    'tree': ["...XX...", "...XX...", ".XXXXXX.", ".X.XX.X.", "XX.XX.XX", "XX.XX.XX", "........", "........"],
    'dots': ["XX......", "XX...XX.", ".....XX.", "........", "..XX....", "..XX..XX", "......XX", "........"],
    'pulse': ["........", "...X....", "...X....", "X.X.X..X", ".X..X.X.", "....X.X.", ".....X..", "........"]})


def _lerp(a, b, t):
    ra, rb = px._rgb(a), px._rgb(b)
    return px._hex(tuple(ra[i] + (rb[i] - ra[i]) * t for i in range(3)))
SKY_STOPS = {   # light: sunrise -> clear day -> sunset. dark: dusk -> deep night
    'light': [(0.00, '#ffd9a8'), (0.05, '#ffe9cc'), (0.10, '#e6f1ff'), (0.22, '#b4dbff'), (0.50, '#a3d2ff'),
              (0.68, '#cfe6ff'), (0.80, '#ffe6d2'), (0.91, '#ffc9b8'), (1.00, '#e9b9dc')],
    'dark': [(0.00, '#1a2058'), (0.06, '#0d1338'), (0.30, '#060923'), (0.75, '#04051a'), (1.00, '#0b0726')]}
def sky_at(theme, t):
    st = SKY_STOPS[theme]
    for (t0, c0), (t1, c1) in zip(st, st[1:]):
        if t0 <= t <= t1: return _lerp(c0, c1, (t - t0) / (t1 - t0))
    return st[-1][1]


def disc(cx, cy, r):
    return {(x, y) for x in range(cx - r, cx + r + 1) for y in range(cy - r, cy + r + 1)
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + r * 0.6}
def rect(x, y, w, h): return {(a, b) for a in range(x, x + w) for b in range(y, y + h)}
def seg(x0, y0, x1, y1):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    return {(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)}
def anim(attr, values, times, dur, discrete=True, begin=0):
    mode = ' calcMode="discrete"' if discrete else ''
    b = f' begin="-{begin:.2f}s"' if begin else ''
    return (f'<animate attributeName="{attr}" values="{";".join(str(v) for v in values)}" keyTimes="{";".join(f"{t:.4f}".rstrip("0").rstrip(".") for t in times)}"'
            f'{mode} dur="{dur:g}s"{b} repeatCount="indefinite"/>')
def move(values, times, dur, discrete=False):
    mode = ' calcMode="discrete"' if discrete else ''
    return (f'<animateTransform attributeName="transform" type="translate" values="{";".join(f"{x:g} {y:g}" for x, y in values)}" '
            f'keyTimes="{";".join(f"{t:.4f}".rstrip("0").rstrip(".") for t in times)}"{mode} dur="{dur:g}s" repeatCount="indefinite"/>')


class Slice:
    def __init__(self, name, y0, x0, x1): self.name, self.y0, self.y1, self.x0, self.x1, self.content, self.defs = name, y0, y0, x0, x1, [], []


class Page(px.Scene):
    def __init__(self, theme, seed=5):
        super().__init__(WC, 9000, theme, seed=seed)
        self.slices, self.top = [], 0
    # ---- slices
    def begin(self, name, y, x0=0, x1=WC):
        self.cur = Slice(name, y, x0, x1); self.slices.append(self.cur); self.content, self.defs = self.cur.content, self.cur.defs
    def end(self, y): self.cur.y1 = y
    # ---- drawing helpers
    def text(self, s, x, y, k=1, color='ink', lim=None):
        s = px.safe(s); x1 = x + px.tw(s, k)
        if x1 > (lim or self.cur.x1 - 12): print('OVERFLOW:', self.cur.name, s, x1 - (lim or self.cur.x1 - 12))
        self.add(px.P(px.text_cells(s, x, y, k), self.c(color))); self.occupy(x - 2, y - 2, x1 + 2, y + 7 * k + 2)
        return x1
    def para(self, s, x, y, x1, color='ink', lim=None):
        for l in px.wrap(s, (x1 - x + 1) // 6): self.text(l, x, y, 1, color, lim); y += LINE
        return y
    def panel(self, x, y, w, h, gold=False):
        fill, op = self.c('panel'), (.8 if self.theme == 'dark' else .66)
        self.add(f'<path d="{px.path_d(px.cut_rect(x + 1, y + 1, x + w - 1, y + h - 1, [1]))}" fill="{fill}" fill-opacity="{op}"/>')
        ring = px.cut_rect(x, y, x + w, y + h, [2, 1]) - px.cut_rect(x + 1, y + 1, x + w - 1, y + h - 1, [2, 1])
        self.add(px.P(ring, self.c('goldf' if gold else 'edge')))
        self.add(px.P({(a, y + 1) for a in range(x + 3, x + w - 3)}, _lerp(self.c('goldf'), self.c('panel'), .55) if gold else self.c('edge_hi')))
        self.occupy(x - 2, y - 2, x + w + 2, y + h + 2)
    def clip(self, x, y, w, h):
        i = f'c{len(self.defs)}'; self.defs.append(f'<clipPath id="{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'); return i

    # ---- backdrop
    def sky(self, sl):
        H = self.hc; n = 48; out = []; e = [round(i * H / n) for i in range(n + 1)]; w = sl.x1 - sl.x0
        for i in range(n):
            if e[i + 1] < sl.y0 or e[i] - 6 > sl.y1: continue
            col = sky_at(self.theme, i / (n - 1))
            y0, y1 = max(e[i], sl.y0), min(e[i + 1], sl.y1)
            if y1 > y0: out.append(f'<rect x="{sl.x0}" y="{y0}" width="{w}" height="{y1 - y0}" fill="{col}"/>')
        for i in range(n - 1):
            if e[i + 1] - 4 > sl.y1 or e[i + 1] < sl.y0: continue
            nxt = sky_at(self.theme, (i + 1) / (n - 1))
            sl.defs.append(f'<pattern id="k{i}" width="2" height="2" patternUnits="userSpaceOnUse"><path d="M0 0h1v1h-1zM1 1h1v1h-1z" fill="{nxt}"/></pattern>')
            out.append(f'<rect x="{sl.x0}" y="{e[i + 1] - 4}" width="{w}" height="4" fill="url(#k{i})"/>')
        return ''.join(out)
    def stars(self, sl):
        rnd = random.Random(f'{sl.name}{self.seed}'); sc = {'#3b4468': set(), '#8f9bc4': set(), '#ffffff': set()}; tws = []
        for _ in range((sl.x1 - sl.x0) * (sl.y1 - sl.y0) // 170):
            x, y = rnd.randint(sl.x0 + 2, sl.x1 - 3), rnd.randint(sl.y0 + 2, max(sl.y0 + 2, sl.y1 - 3))
            if not self._free(x - 1, y - 1, x + 1, y + 1): continue
            r = rnd.random()
            if r < .5: sc['#3b4468'].add((x, y))
            elif r < .85: sc['#8f9bc4'].add((x, y))
            elif r < .93: sc['#ffffff'].add((x, y))
            else: tws.append(({(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)}, rnd.choice(['#ffffff', '#ffe9a8', '#9fc4ff'])))
        return ''.join(px.P(c, col) for col, c in sc.items()) + ''.join(f'<path d="{px.path_d(c)}" fill="{col}">{self.blink(rnd=rnd)}</path>' for c, col in tws)
    def clouds(self, sl):
        rnd = random.Random(sl.name + 'cloud'); out = []; want = max(1, (sl.y1 - sl.y0) // 60)
        for _ in range(500):
            if want <= 0: break
            w = rnd.randint(6, 12); d = rnd.randint(3, 7); lo, hi = sl.x0 + w + d + 3, sl.x1 - w - d - 3; top = int(w * .85) + 2
            if sl.y1 - 4 <= sl.y0 + top + 2: break
            cx, cy = rnd.randint(lo, hi), rnd.randint(sl.y0 + top + 2, sl.y1 - 4)
            if not self._free(cx - w - d - 1, cy - top, cx + w + d + 1, cy + 2): continue
            body, under = px.cloud_cells(cx, cy, w); T = rnd.uniform(38, 80)
            out.append(f'<g>{move([(0, 0), (d, 0), (0, 0), (-d, 0), (0, 0)], [0, .25, .5, .75, 1], round(T))}{px.P(body, "#ffffff")}{px.P(under, "#cfe3f7")}</g>')
            self.occupy(cx - w - d - 1, cy - top, cx + w + d + 1, cy + 2); want -= 1
        return ''.join(out)
    def planet(self, cx, cy, r, bands, ring=None, craters=False):
        layers, ldir = {}, (-0.55, -0.6, 0.58)
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                nx, ny = (x - cx) / r, (y - cy) / r; d = nx * nx + ny * ny
                if d > 1.0: continue
                lum = max(0, nx * ldir[0] + ny * ldir[1] + math.sqrt(1 - d) * ldir[2]) + (px.bayer(x, y) - 0.5) * 0.24
                f = 1.15 if lum > 0.62 else (0.82 if lum > 0.3 else 0.48)
                bi = int(((ny + 1) / 2 * len(bands) * 1.0 + 0.5 * math.sin(nx * 3.2)) % len(bands)) if len(bands) > 1 else 0
                layers.setdefault(px.shade(bands[bi], f), set()).add((x, y))
        out = []
        back, front = set(), set()
        if ring:
            a, b, tilt = int(r * 1.9), r * 0.4, 0.22
            for x in range(cx - a - 1, cx + a + 2):
                for y in range(cy - r, cy + r + 1):
                    yr = (y - cy) - tilt * (x - cx); e = ((x - cx) / a) ** 2 + (yr / b) ** 2
                    if 0.5 <= e <= 1.0: (front if yr > 0 else back).add((x, y))
            out.append(px.P(back, ring))
        out += [px.P(cells, col) for col, cells in layers.items()]
        if craters:
            cr = set()
            for dx, dy, rr in ((-2, -1, 1), (2, 2, 1), (-1, 3, 1), (3, -2, 1)):
                cr |= {(cx + dx + a, cy + dy + b) for a in (0, 1) for b in (0, 1)}
            out.append(px.P(cr, px.shade(bands[0], 0.6)))
        if ring: out.append(px.P(front, ring))
        return ''.join(out)

    def planets(self):
        """Dark mode: a few planets, only where a whole one fits clear of every panel and word."""
        rnd = random.Random(23); specs = [('ring', 8, ['#d8b07a', '#c99c64', '#d8b07a'], '#ecd9ae'), ('gas', 9, ['#7fa7e8', '#a9c4f0', '#6a8fd6', '#c3b5f0', '#7a6ad0'], None),
                                          ('rocky', 5, ['#b9bccb'], None), ('red', 6, ['#d9694a', '#c2553a', '#d9694a'], None)]
        for kind, r, bands, ring in specs:
            a = int(r * 1.9) if ring else r
            for _ in range(6000):
                sl = rnd.choice([s for s in self.slices if s.name != 'hero' and s.x1 - s.x0 == WC and s.y1 - s.y0 > 60])
                cx, cy = rnd.randint(a + 22, WC - a - 4), rnd.randint(sl.y0 + r + 2, sl.y1 - r - 2)
                if self._free(cx - a - 3, cy - r - 3, cx + a + 3, cy + r + 3):
                    sl.back = getattr(sl, 'back', '') + self.planet(cx, cy, r, bands, ring=ring, craters=(kind == 'rocky'))
                    self.occupy(cx - a - 3, cy - r - 3, cx + a + 3, cy + r + 3); break
    def shooting(self, sl, i):
        T = 11 + i * 3; mv = 1.1 / T; x0 = 330 - i * 40; y0 = sl.y0 + 6
        g = px.P(rect(0, 0, 2, 2), '#ffffff')
        for a, b, col in [(1, 3, '#dfe8ff'), (4, 7, '#9fb4e8'), (8, 11, '#5a6ea8'), (12, 15, '#2b3866')]: g += px.P({(k + e, -(k // 2)) for k in range(a, b + 1) for e in (0, 1)}, col)
        return (f'<g transform="translate({x0} {y0})"><g opacity="0"><g>{g}{move([(0, 0), (-110, 55), (-110, 55)], [0, mv, 1], T)}</g>'
                f'{anim("opacity", [0, 1, 0, 0], [0, .001, mv, 1], T)}</g></g>')

    def render(self, sl):
        x0, w, h = sl.x0, sl.x1 - sl.x0, sl.y1 - sl.y0
        back = self.sky(sl)
        if self.theme == 'dark':
            back += getattr(sl, 'back', '') + self.stars(sl)
            back += getattr(sl, 'sky_art', '')
            if sl.name in ('hero', 'timeline', 'live'): back += self.shooting(sl, ['hero', 'timeline', 'live'].index(sl.name))
        elif sl.name != 'hero': back += self.clouds(sl)
        if self.theme == 'light': back += getattr(sl, 'sky_art', '')
        defs = f'<defs>{"".join(sl.defs)}</defs>\n' if sl.defs else ''
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * SCALE:g}" height="{h * SCALE:g}" viewBox="{x0} {sl.y0} {w} {h}" '
                f'preserveAspectRatio="none" shape-rendering="crispEdges">\n{defs}{back}\n' + '\n'.join(b for b in sl.content if b) + '\n</svg>\n')


# --------------------------------------------------------------------------- avatar
AV_COLS, AV_ROWS, AV_ROW0 = 69, 69, 4
AV_B, AV_P = (26.34, 26.2), (16.5, 17.5)
_AV = {}
def avatar_cells():
    if _AV: return _AV
    jp = os.path.join(HERE, 'avatar_cells.json')
    if os.path.exists(jp):
        _AV.update({c: {tuple(p) for p in v} for c, v in json.load(open(jp)).items()}); return _AV
    from PIL import Image
    import numpy as np
    a = np.asarray(Image.open(os.path.join(ROOT, 'assets', 'avatar.png')).convert('RGB')); H, W, _ = a.shape
    flat = Image.new('RGB', (AV_COLS, AV_ROWS)); data = []
    for j in range(AV_ROWS):
        for i in range(AV_COLS):
            cx = AV_P[0] + (i + 0.5) * AV_B[0]; cy = AV_P[1] + (AV_ROW0 + j - 0.5) * AV_B[1]
            data.append(tuple(int(v) for v in np.median(a[int(max(0, cy - 6)):int(min(H, cy + 7)), int(max(0, cx - 6)):int(min(W, cx + 7))].reshape(-1, 3), axis=0)))
    flat.putdata(data)
    q = flat.quantize(colors=28, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    for j in range(AV_ROWS):
        for i in range(AV_COLS): _AV.setdefault(px._hex(q.getpixel((i, j))), set()).add((i, j))
    json.dump({c: sorted(v) for c, v in _AV.items()}, open(jp, 'w'), separators=(',', ':'))
    return _AV
_SUBJ = {}
def avatar_subject():
    """Cuts the figure out of the avatar's purple background (flood fill from the edges, stopped by the black outline)."""
    if _SUBJ: return _SUBJ
    N = AV_COLS; grid = [[None] * N for _ in range(AV_ROWS)]
    for col, cells in avatar_cells().items():
        for i, j in cells: grid[j][i] = col
    def rgb(h): return tuple(int(h[k:k + 2], 16) for k in (1, 3, 5))
    def is_bg(col):
        r, g, b = rgb(col); luma = .3 * r + .59 * g + .11 * b
        return b - r >= 7 and 25 <= luma <= 95
    bg, stack = set(), [(i, j) for j in range(AV_ROWS) for i in range(N) if (i in (0, N - 1) or j in (0, AV_ROWS - 1)) and is_bg(grid[j][i])]
    while stack:
        i, j = stack.pop()
        if (i, j) in bg: continue
        bg.add((i, j))
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            x, y = i + a, j + b
            if 0 <= x < N and 0 <= y < AV_ROWS and (x, y) not in bg and is_bg(grid[y][x]): stack.append((x, y))
    subj = {(i, j) for j in range(AV_ROWS) for i in range(N)} - bg
    comps, seen = [], set()                              # keep only the biggest connected piece (drops stray specks)
    for c0 in subj:
        if c0 in seen: continue
        comp, st = set(), [c0]
        while st:
            c_ = st.pop()
            if c_ in seen or c_ not in subj: continue
            seen.add(c_); comp.add(c_)
            st += [(c_[0] + a, c_[1] + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        comps.append(comp)
    subj = max(comps, key=len)
    _SUBJ.update(cells=subj, grid=grid); return _SUBJ

def avatar_svg(theme, ax, ay, halo=True):
    sj = avatar_subject(); subj, grid = sj['cells'], sj['grid']; by = {}
    rim = {(i, j) for i, j in subj if any((i + a, j + b) not in subj and 0 <= i + a < AV_COLS and 0 <= j + b < AV_ROWS - 6
                                           for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    for i, j in subj:
        if j >= AV_ROWS - 9 and px.bayer(i, j) >= (AV_ROWS - j) / 9.0: continue   # soft dithered fade at the bottom edge
        col = grid[j][i]
        if theme == 'dark' and (i, j) in rim and (i + j) % 2 == 0: col = '#6c78c8'   # dotted moonlight rim so the dark turban reads on a night sky
        by.setdefault(col, set()).add((i + ax, j + ay))
    cx, cy, out = ax + AV_COLS // 2, ay + 30, []
    glow = {}
    for y in range(cy - 46, cy + 46) if halo else ():                           # soft dithered halo behind the figure
        for x in range(cx - 46, cx + 46):
            d = math.hypot(x - cx, (y - cy) * 1.05) / 44.0
            if d >= 1: continue
            cov = (1 - d) ** 1.5 * 0.62
            if px.bayer(x, y) < cov: glow.setdefault('in' if d < 0.55 else 'out', set()).add((x, y))
    gc = {'dark': ('#323f94', '#222c70'), 'light': ('#fffaf0', '#fff1d6')}[theme]
    out.append(px.P(glow.get('out', set()), gc[1]) + px.P(glow.get('in', set()), gc[0]))
    out += [px.P(cells, col) for col, cells in by.items()]
    return ''.join(out)


# --------------------------------------------------------------------------- live data
def http_get(url, accept=None):
    h = {'User-Agent': 'pixel-profile-readme'}
    if accept: h['Accept'] = accept
    if TOKEN and 'api.github.com' in url: h['Authorization'] = f'Bearer {TOKEN}'
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=12) as r:
        return r.read().decode('utf-8', 'replace')

def fetch_calendar():
    html = http_get(f'https://github.com/users/{USER}/contributions')
    tips = {}
    for m in re.finditer(r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        n = re.match(r'\s*(\d[\d,]*)\s+contribution', m.group(2)); tips[m.group(1)] = int(n.group(1).replace(',', '')) if n else 0
    days = []
    for m in re.finditer(r'<td\b[^>]*>', html):
        tag = m.group(0)
        if 'data-date' not in tag: continue
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', tag)); idm = re.match(r'contribution-day-component-(\d+)-(\d+)', a.get('id', ''))
        if not idm: continue
        days.append(dict(date=datetime.date.fromisoformat(a['data-date']), row=int(idm.group(1)), col=int(idm.group(2)),
                         level=int(a.get('data-level', '0')), count=tips.get(a['id'], 0)))
    if not days: raise RuntimeError('no contribution cells found')
    tm = re.search(r'([\d,]+)\s+contributions\s+in\s+the\s+last\s+year', html, re.S)
    return days, int(tm.group(1).replace(',', '')) if tm else sum(d['count'] for d in days)

def streak(days):
    by = {d['date']: d['count'] for d in days}; d = datetime.datetime.now(datetime.timezone.utc).date()
    if not by.get(d): d -= datetime.timedelta(days=1)
    n = 0
    while by.get(d, 0) > 0: n += 1; d -= datetime.timedelta(days=1)
    return n

def fetch_activity():
    try:
        repos = [r for r in json.loads(http_get(f'https://api.github.com/users/{USER}/repos?sort=pushed&per_page=15&type=owner')) if not r.get('fork')]
    except Exception as e:
        print('repo list failed:', e); return [], []
    recent = [dict(name=r['name'], lang=r.get('language') or '', date=r['pushed_at'][:10]) for r in repos[:3]]; commits = []
    for r in repos[:5]:
        try:
            for c in json.loads(http_get(f"https://api.github.com/repos/{USER}/{r['name']}/commits?author={USER}&per_page=3")):
                commits.append(dict(repo=r['name'], msg=c['commit']['message'].split('\n')[0], date=c['commit']['author']['date'][:10]))
        except Exception as e: print('commits failed for', r['name'], e)
    commits.sort(key=lambda c: c['date'], reverse=True)
    return commits[:4], recent

def get_live():
    snap = json.load(open(os.path.join(HERE, 'live_snapshot.json')))
    live = dict(total=snap['total'], streak=snap['streak'], cols=snap['cols'], cells=[tuple(c) for c in snap['cells']],
                updated=datetime.date.fromisoformat(snap['updated']), commits=[], repos=[], source='snapshot')
    if os.environ.get('LIVE_NO_API') == '1': return live
    try:
        days, total = fetch_calendar(); commits, repos = fetch_activity()
        live.update(total=total, streak=streak(days), cols=max(d['col'] for d in days) + 1,
                    cells=[(d['col'], d['row'], d['level']) for d in days if d['level'] > 0],
                    updated=datetime.datetime.now(datetime.timezone.utc).date(), commits=commits, repos=repos, source='live')
        # remember the last good answer, so a failed fetch never falls back to months-old numbers
        json.dump(dict(updated=live['updated'].isoformat(), total=total, streak=live['streak'], cols=live['cols'], rows=7,
                       cells=[list(c) for c in live['cells']]), open(os.path.join(HERE, 'live_snapshot.json'), 'w'))
    except Exception as e:
        print('live fetch failed, using snapshot:', e)
    print('live data source:', live['source'])
    return live

def now_local(): return datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=TZ)

WMO = [((0, 1), 'CLEAR SKY'), ((2, 3), 'CLOUDY'), ((45, 48), 'FOG'), ((51, 67), 'RAIN'), ((71, 77), 'SNOW'), ((80, 82), 'RAIN'), ((95, 99), 'THUNDERSTORM')]
def get_weather():
    """Current weather at WEATHER_AT (open-meteo, no key needed). None when offline."""
    if os.environ.get('LIVE_NO_API') == '1': return None
    try:
        c = json.loads(http_get('https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s&current=temperature_2m,weather_code' % WEATHER_AT))['current']
        code = int(c['weather_code']); name = next((n for (a, b), n in WMO if a <= code <= b), 'CLOUDY')
        return dict(temp=round(c['temperature_2m']), name=name, rain=name in ('RAIN', 'THUNDERSTORM'))
    except Exception as e:
        print('weather fetch failed:', e); return None

def fmt(date_str):
    d = datetime.date.fromisoformat(date_str); return f'{d.day} {MON[d.month - 1]}'


# --------------------------------------------------------------------------- landscapes between sections
SCN = {
    'light': dict(back='#a9ecb8', front='#4cc06b', edge='#8fe39f', trunk='#8a5a2b', leaf=('#2f9e57', '#4cc06b', '#1f7a46'),
                  tower='#f6f9fc', tshade='#a9bfd6', blade='#ffffff', bshade='#8fa9c4'),
    'dark': dict(back='#121c44', front='#1a2858', edge='#3a52a8', trunk='#2a2450', leaf=('#14404f', '#22657a', '#0d2d38'),
                 tower='#8f9bc4', tshade='#4b5a86', blade='#cfd8f5', bshade='#4b5a86')}
#               back        front      edge       detail     light
BIOME = {
    'light': dict(city=('#b9cbe6', '#8fa8cc', '#dfe9f7', '#6f8ab3', '#fff3b8'), rack=('#c3d0e2', '#8b9cb8', '#e6edf7', '#5f7190', '#35c98f'),
                  sea=('#9fdcf0', '#4fb3dc', '#ffffff', '#2f8fbd', '#fff6df'), peak=('#c4cfe6', '#8d9dc2', '#ffffff', '#6d7da6', '#ffffff'),
                  moon=('#ead9f2', '#c9b3dc', '#f8effc', '#a98fc4', '#ffffff')),
    'dark': dict(city=('#141b45', '#1c2658', '#3a52a8', '#0e1436', '#ffd76a'), rack=('#141b45', '#1b244f', '#3a52a8', '#0d1230', '#3fd6a8'),
                 sea=('#0f2350', '#16356b', '#5c8fe0', '#0b1a3e', '#dfe8ff'), peak=('#151c46', '#1f2a60', '#aebbe8', '#111738', '#ffffff'),
                 moon=('#3a3f63', '#565c85', '#8d93ba', '#363b5e', '#ffffff'))}

def line_cells(x0, y0, ang, n):
    return {(round(x0 + i * math.cos(ang)), round(y0 + i * math.sin(ang))) for i in range(1, n + 1)}

def tree(s, x, ty, rnd):
    c = SCN[s.theme]; out = []
    if rnd.random() < 0.55:                                    # round tree
        r = rnd.randint(4, 6); th = rnd.randint(3, 5)
        out.append(px.P({(x + a, ty - b) for a in (0, 1) for b in range(th)}, c['trunk']))
        cy = ty - th - r + 1; blob = disc(x, cy, r)
        out.append(px.P(blob, c['leaf'][0]))
        out.append(px.P({(a, b) for a, b in blob if (a - x) + (b - cy) < -r * 0.6}, c['leaf'][1]))
        out.append(px.P({(a, b) for a, b in blob if (a - x) + (b - cy) > r * 0.9}, c['leaf'][2]))
        box = (x - r - 1, cy - r - 1, x + r + 2, ty + 1)
    else:                                                      # pine
        h = rnd.randint(11, 17); out.append(px.P({(x + a, ty - b) for a in (0, 1) for b in range(3)}, c['trunk']))
        cells, hi = set(), set()
        for k in range(h):
            half = 1 + int(k * 0.42) if k < h - 1 else 0
            half = min(half, 5)
            for dx in range(-half, half + 2): cells.add((x + dx, ty - 3 - (h - 1 - k)))
        for a, b in cells:
            if a - x < 0: hi.add((a, b))
        out.append(px.P(cells, c['leaf'][2])); out.append(px.P({(a, b) for a, b in cells if a <= x and (a + b) % 2 == 0} | {(a, b) for a, b in hi if (a + b) % 3 == 0}, c['leaf'][0]))
        box = (x - 7, ty - 3 - h, x + 8, ty + 1)
    s.add(''.join(out)); s.occupy(*box)

def turbine(s, x, ty, rnd):
    c = SCN[s.theme]; h = rnd.choice([16, 19, 22]); bl = rnd.choice([7, 8, 9]); hy = ty - h
    tower = {(x + a, ty - b) for a in (0, 1) for b in range(h)}
    s.add(px.P(tower, c['tower']) + px.P({(x + 1, ty - b) for b in range(h)}, c['tshade']))
    s.add(px.P({(x - 1, hy - 1), (x, hy - 1), (x - 1, hy), (x, hy), (x + 1, hy), (x + 1, hy - 1)}, c['tshade']))
    dur = rnd.uniform(1.5, 2.3); begin = rnd.uniform(0, 1.5); frames = []
    for k in range(4):
        cells, sh = set(), set()
        for m in range(3):
            ang = math.radians(-90 + 30 * k + 120 * m)
            ln = line_cells(x, hy, ang, bl); cells |= ln; sh |= {(a + 1, b + 1) for a, b in ln}
        vals = ';'.join('1' if i == k else '0' for i in range(4))
        anim = (f'<animate attributeName="opacity" values="{vals}" keyTimes="0;0.25;0.5;0.75" calcMode="discrete" '
                f'dur="{dur:.2f}s" begin="-{begin:.2f}s" repeatCount="indefinite"/>')
        frames.append(f'<g opacity="{1 if k == 0 else 0}">{anim}{px.P(sh - cells, c["bshade"])}{px.P(cells, c["blade"])}</g>')
    s.add(''.join(frames))
    if s.theme == 'dark':
        s.add(f'<path d="{px.path_d({(x - 1, hy - 2), (x, hy - 2)})}" fill="#ff5f57">{s.blink(1.0, 1.6, rnd)}</path>')
    s.occupy(x - bl - 2, hy - bl - 2, x + bl + 3, ty + 2)


def ground(s, yb, top, col, base):
    s.add(px.P({(x, yy) for x in range(WC) for yy in range(top(x), base + 8) if yy <= base or px.bayer(x, yy) < 1 - (yy - base) / 8}, col))

def strip(s, y, kind, idx):
    """A 48-cell landscape that closes a section. Returns the y where the next one starts."""
    rnd = random.Random(300 + idx); yb = y + 34; ph = rnd.uniform(0, 6)
    s.occupy(0, yb - 22, WC, yb + 14)
    if kind == 'hills':
        c = SCN[s.theme]
        ftop = lambda x: int(yb - (4 + 3 * math.sin(x / 36 + ph) + 1.5 * math.sin(x / 12 + ph)))
        ground(s, yb, lambda x: int(yb - (10 + 5 * math.sin(x / 58 + ph + 1) + 2 * math.sin(x / 21))), c['back'], yb + 2); ground(s, yb, ftop, c['front'], yb + 4)
        s.add(px.P({(x, ftop(x)) for x in range(WC)}, c['edge'])); placed = []
        for fn, n, gap in ((turbine, 2, 34), (tree, 5, 22)):
            tries = 0
            while n and tries < 90:
                tries += 1; x = rnd.randint(30, WC - 14)
                if any(abs(x - p) < gap for p in placed): continue
                placed.append(x); n -= 1; fn(s, x, ftop(x) + 1, rnd)
        return yb + 14
    bk, fr, ed, dt, li = BIOME[s.theme][kind]
    if kind == 'city':
        dark = {}
        for col, lo, hi, base in ((bk, 12, 24, yb), (fr, 6, 17, yb + 2)):
            x, cells, win, blink = 0, set(), set(), set()
            while x < WC:
                w = rnd.randint(9, 17); h = rnd.randint(lo, hi); cells |= rect(x, base - h, min(w, WC - x), h + 1)
                if rnd.random() < .3: cells |= rect(x + w // 2, base - h - 4, 1, 4)
                for wx in range(x + 2, min(x + w - 2, WC - 2), 3):
                    for wy in range(base - h + 2, base - 1, 4):
                        r = rnd.random()
                        if r < .34: win.add((wx, wy)); win.add((wx, wy + 1))
                        elif r < .39: blink |= {(wx, wy), (wx, wy + 1)}
                        else: dark.setdefault((col == fr, wx // 24), set()).update({(wx, wy), (wx, wy + 1)})
                x += w + rnd.choice([0, 0, 1])
            s.add(px.P(cells, col)); s.add(px.P(win, li if col == fr or s.theme == 'light' else '#8a7a55')); s.add(f'<g>{px.P(blink, li)}{anim("opacity", [1, 0, 1], [0, .4, .8], 5)}</g>')
        ground(s, yb, lambda x: yb + 1, dt, yb + 3); s.city = (s.cur, yb, dark, li)
    elif kind == 'rack':
        ground(s, yb, lambda x: yb - 2, dt, yb + 3)
        for x in range(20, WC - 20, 23):
            h = rnd.choice([18, 21, 24]); s.add(px.P(rect(x, yb - h, 19, h), fr)); s.add(px.P(rect(x, yb - h, 19, 1), ed)); s.add(px.P(rect(x + 18, yb - h, 1, h), dt))
            s.add(px.P({c for ry in range(yb - h + 3, yb - 2, 4) for c in rect(x + 2, ry, 14, 2)}, bk))
            for g in range(2):
                led = {(x + 3 + 2 * k, ry) for ry in range(yb - h + 3, yb - 2, 4) for k in range(4) if rnd.random() < .33}
                if led: s.add(f'<g>{px.P(led, li if g else s.c("c3"))}{anim("opacity", [1, .15, 1], [0, .5, .7], round(rnd.uniform(.7, 1.9), 1))}</g>')
    elif kind == 'sea':
        for col, off, amp, T, d in ((bk, 9, 2.4, 11, 63), (fr, 4, 2, 7, -63), (dt, -1, 1.4, 9, 63)):
            top = lambda x, o=off, a=amp: int(yb - o - a * math.sin(x * 2 * math.pi / 63))
            cells = {(x, yy) for x in range(-64, WC + 64) for yy in range(top(x), yb + 5)}
            s.add(f'<g>{px.P(cells, col)}{px.P({(x, top(x)) for x in range(-64, WC + 64) if x % 9 < 5}, ed)}{move([(0, 0), (d, 0)], [0, 1], T)}</g>')
            if off == 9:
                bx = 300; hull = {(bx + i, yb - 9 + j) for j in range(4) for i in range(j, 24 - j)}
                s.add(f'<g>{px.P(hull, "#c2553a")}{px.P(rect(bx + 11, yb - 25, 1, 16), "#8a5a2b")}{px.P({(bx + 12 + i, yb - 24 + j) for j in range(13) for i in range(0, 1 + j * 9 // 13)}, li)}'
                      f'{px.P({(bx + 10 - i, yb - 21 + j) for j in range(10) for i in range(0, 1 + j * 6 // 10)}, "#ff8a7a")}{move([(0, 0), (-3, 1), (-6, 0), (-3, -1), (0, 0)], [0, .25, .5, .75, 1], 6)}</g>')
        s.add(px.P({(x, yy) for x in range(WC) for yy in range(yb + 5, yb + 12) if px.bayer(x, yy) < 1 - (yy - yb - 4) / 8}, dt))
    elif kind == 'peak':
        for col, n, lo, hi in ((bk, 6, 16, 26), (fr, 7, 9, 18)):
            cells, snow = set(), set()
            for k in range(n):
                cx = int((k + .5) * WC / n + rnd.randint(-12, 12)); h = rnd.randint(lo, hi)
                for j in range(h):
                    hw = int(j * 1.7) + 1
                    for x in range(cx - hw, cx + hw + 1):
                        if 0 <= x < WC:
                            cells.add((x, yb - h + j))
                            if j < h * .3 + (x * 7 % 3) - 1: snow.add((x, yb - h + j))
            s.add(px.P(cells, col)); s.add(px.P(snow, li if col == fr else ed))
        ground(s, yb, lambda x: int(yb - 2 - 1.5 * math.sin(x / 17)), dt, yb + 3)
        for x in range(34, WC - 10, 27): tree(s, x + rnd.randint(-7, 7), yb, rnd)
    elif kind == 'moon':
        ftop = lambda x: int(yb - 5 - 3 * math.sin(x / 47 + 1) - 1.5 * math.sin(x / 15))
        ground(s, yb, lambda x: int(yb - 11 - 4 * math.sin(x / 70)), bk, yb + 2); ground(s, yb, ftop, fr, yb + 4); s.add(px.P({(x, ftop(x)) for x in range(WC)}, ed))
        for cx, r in ((60, 7), (118, 4), (225, 9), (410, 5)): s.add(px.P({(x, yb + 1 + yy) for x in range(cx - r, cx + r) for yy in range(-1, 2) if abs(x - cx) < r - abs(yy) * 2}, dt))
        fx, fy = 352, ftop(352); s.add(px.P(rect(fx, fy - 20, 1, 21), s.c('metal'))); s.add(px.P(rect(fx + 1, fy - 20, 11, 7), s.c('accent')))
        rx, ry = 150, ftop(156)          # little rover
        body = px.P(rect(rx, ry - 8, 15, 4), s.c('metal')) + px.P(rect(rx + 10, ry - 13, 1, 5) | rect(rx + 9, ry - 14, 4, 2), s.c('metal_d')) + px.P({c for k in (0, 6, 12) for c in rect(rx + k, ry - 4, 3, 3)}, s.c('metal_d'))
        s.add(f'<g>{body}{move([(0, 0), (24, 0), (24, 0), (0, 0), (0, 0)], [0, .35, .5, .85, 1], 16)}</g>')
    return yb + 14


# --------------------------------------------------------------------------- walker
SPR = ["..tttt..", ".tttttt.", "tttttttt", "tttttttt", ".ssssss.", ".gggggg.", ".ssssss.", ".bbbbbb.", ".hhhhhh.", "hhhhhhhh", ".hhhhhh."]
LEGS = (["..l..l..", "..l..l.."], ["...ll...", "...ll..."])
def walk_plan(nodes):
    speed, hold = 42.0, 2.0; ev, t, arrive = [(0.0, nodes[0])], hold, [0.0]; ev.append((hold, nodes[0]))
    for a, b in zip(nodes, nodes[1:]): t += abs(b - a) / speed; arrive.append(t); ev.append((t, b)); t += hold; ev.append((t, b))
    T = round(t + .6, 1); ev.append((T, nodes[-1])); return ev, arrive, T
def walker(s, ev, T):
    pal = dict(t='#2a2a33' if s.theme == 'light' else '#5a5a80', s='#e0a67a', g='#0b0b10', b='#1a1a22', h=s.c('accent'), l='#394156' if s.theme == 'light' else '#7d8da8'); frames = []
    for f in (0, 1):
        by = {}
        for r, row in enumerate(SPR + list(LEGS[f])):
            for k, ch in enumerate(row):
                if ch != '.': by.setdefault(pal[ch], set()).add((TRACK - 4 + k, r))
        frames.append(f'<g>{"".join(px.P(c, col) for col, c in by.items())}{anim("opacity", [1 - f, f], [0, .5], .5)}</g>')
    return f'<g>{"".join(frames)}{move([(0, y - 17) for _, y in ev], [t / T for t, _ in ev], T)}</g>'


# --------------------------------------------------------------------------- little animated scenes (x, y = top left)
def scene_robot(s, x, y, w, h):
    """An original robot dog trotting over rough ground."""
    g = y + h - 9; cid = s.clip(x, y, w, h); out = [px.P(rect(x, g, w, 1), s.c('metal_d'))]
    pebbles = {(x + k * 20 + d, g + 2 + (d % 3)) for k in range(w // 20 + 3) for d in (1, 2, 6, 7, 13)} | {(x + k * 20 + d, g - 1) for k in range(w // 20 + 3) for d in (9, 10, 11)}
    out.append(f'<g>{px.P(pebbles, s.c("metal_d"))}{move([(0, 0), (-20, 0)], [0, 1], .8)}</g>')
    bx, by = x + w // 2 - 22, g - 27
    legs = [[(-4, 0), (3, 1), (5, 0), (-1, 4)], [(3, 1), (5, 0), (-1, 4), (-4, 0)], [(5, 0), (-1, 4), (-4, 0), (3, 1)], [(-1, 4), (-4, 0), (3, 1), (5, 0)]]
    for f in range(4):
        near, far = set(), set()
        for k, (lx, pose) in enumerate(((5, 0), (35, 2), (9, 2), (39, 0))):
            dx, up = legs[(f + pose) % 4][0]; hipx, hipy = bx + lx, by + 13; fx, fy = hipx + dx, g - 1 - up; kx, ky = (hipx + fx) // 2 + (4 if k % 2 else -4), (hipy + fy) // 2 + 1
            leg = seg(hipx, hipy, kx, ky) | seg(kx, ky, fx, fy); leg |= {(a + 1, b) for a, b in leg} | rect(fx - 1, fy, 4, 1); (near if k < 2 else far).update(leg)
        out.append(f'<g>{px.P(far, s.c("metal_d"))}{px.P(near, s.c("metal"))}{anim("opacity", [1 if i == f else 0 for i in range(4)], [0, .25, .5, .75], .8)}</g>')
    torso = px.cut_rect(bx, by + 3, bx + 46, by + 14, [2, 1]); head = px.cut_rect(bx + 43, by - 3, bx + 57, by + 6, [1])
    out.append(f'<g>{px.P(torso, s.c("metal"))}{px.P(rect(bx + 5, by + 6, 30, 3), s.c("accent"))}{px.P(rect(bx + 12, by, 12, 3), s.c("metal_d"))}{px.P(head, s.c("metal"))}{px.P(rect(bx + 51, by - 1, 5, 3), "#0b1026")}'
               f'<path d="{px.path_d(rect(bx + 53, by - 1, 2, 2))}" fill="#4cf0c0">{anim("opacity", [1, .2, 1], [0, .92, .96], 3)}</path>{move([(0, 0), (0, 1), (0, 0), (0, 1)], [0, .25, .5, .75], .8, True)}</g>')
    s.add(f'<g clip-path="url(#{cid})">{"".join(out)}</g>')

def scene_nfc(s, x, y, w, h):
    """CampusCare: tap card -> green light -> queue ticket."""
    T = 6; m, d = s.c('metal'), s.c('metal_d'); rx, ry = x + 50, y + 14
    s.add(px.P(px.cut_rect(rx, ry, rx + 30, ry + 36, [2, 1]), d)); s.add(px.P(rect(rx + 3, ry + 3, 24, 13), '#0b1026'))
    s.add(f'<g>{px.P(px.text_cells("TAP", rx + 7, ry + 6), "#7cc4e8")}{anim("opacity", [1, 0, 1], [0, .4, .9], T)}</g>')
    s.add(f'<g opacity="0">{px.P(px.text_cells("OK!", rx + 7, ry + 6), "#3fd6a8")}{anim("opacity", [0, 1, 0], [0, .4, .9], T)}</g>')
    s.add(px.P(rect(rx + 6, ry + 20, 18, 2), m)); s.add(px.P(rect(rx + 11, ry + 26, 8, 4), '#c2553a'))
    s.add(f'<path d="{px.path_d(rect(rx + 11, ry + 26, 8, 4))}" fill="#3fd6a8" opacity="0">{anim("opacity", [0, 1, 0], [0, .4, .9], T)}</path>')
    for i in range(3): 
        r = 5 + i * 4; arc = {(rx - 2 - round(r * math.cos(a / 20)), ry + 18 + round(r * math.sin(a / 20))) for a in range(-16, 17)}
        s.add(f'<g opacity="0">{px.P(arc, s.c("accent"))}{anim("opacity", [0, 1, 0], [0, .3 + i * .03, .42 + i * .03], T)}</g>')
    card = px.P(px.cut_rect(x + 1, ry + 9, x + 29, ry + 27, [1]), s.c('c3')) + px.P(rect(x + 4, ry + 13, 7, 7), '#ffe9c9') + px.P(rect(x + 14, ry + 13, 11, 1) | rect(x + 14, ry + 16, 8, 1) | rect(x + 4, ry + 23, 20, 1), '#ffffff')
    s.add(f'<g>{card}{move([(0, 0), (0, 0), (19, 0), (19, 0), (0, 0), (0, 0)], [0, .15, .32, .5, .65, 1], T)}</g>')
    cid = s.clip(rx + 33, ry + 4, 40, 40)
    tk = px.P(rect(rx + 34, ry + 4, 27, 26), '#fffdf5') + px.P(px.text_cells('NO.', rx + 39, ry + 8), '#46607d') + px.P(px.text_cells('07', rx + 42, ry + 19), '#0e2036')
    s.add(f'<g clip-path="url(#{cid})"><g>{tk}{move([(0, -28), (0, -28), (0, 2), (0, 2), (0, 30), (0, 30)], [0, .42, .55, .88, .96, 1], T)}</g></g>')

def scene_city(s, x, y, w, h):
    """Enerlytics: anonymous grey buildings get sorted into 4 colours."""
    rnd = random.Random(12); base = y + h - 3; bx = x + 2; T = 8; wins = {k: set() for k in range(4)}; body = set(); labels = [0, 2, 1, 3, 0, 1, 2, 3, 1, 0]
    i = 0
    while bx < x + w - 10:
        bw = rnd.choice([11, 14]); bh = rnd.randint(16, h - 8); body |= rect(bx, base - bh, bw, bh); k = labels[i % 10]; i += 1
        for wx in range(bx + 2, bx + bw - 2, 3):
            for wy in range(base - bh + 2, base - 2, 4): wins[k] |= rect(wx, wy, 2, 2)
        bx += bw + 2
    s.add(px.P(body, '#1b2452' if s.theme == 'dark' else '#5b7196')); s.add(px.P(rect(x, base, w, 1), s.c('metal_d')))
    pal = ['#9b8cff', '#3fd6a8', '#f5c542', '#4cc9f0']
    for k, c in wins.items():
        s.add(px.P(c, '#33407a' if s.theme == 'dark' else '#8195b5')); t = .1 + .14 * k
        s.add(f'<g opacity="0">{px.P(c, pal[k])}{anim("opacity", [0, 1, 0], [0, t, .94], T)}</g>')

def scene_keys(s, x, y, w, h):
    """PopcornKeys: every key press pops."""
    kx, ky = x + (w - 115) // 2, y + 17; T = 4; m, d = s.c('metal'), s.c('metal_d'); s.add(px.P(px.cut_rect(kx - 4, ky - 4, kx + 119, ky + 28, [2, 1]), d)); rnd = random.Random(4)
    keys = [(kx + 1 + c * 11 + (r * 2), ky + r * 9, 9) for r in range(2) for c in range(10)] + [(kx + 1, ky + 18, 16), (kx + 20, ky + 18, 70), (kx + 93, ky + 18, 20)]
    hits = [3, 16, 8, 11, 5, 21, 1, 18]
    for i, (a, b, kw) in enumerate(keys):
        if i not in hits: s.add(px.P(rect(a, b, kw, 7), m)); continue
        q = hits.index(i) / len(hits); on, off = max(.001, q), q + .09; col = s.c(('accent', 'c2', 'c3', 'c0')[hits.index(i) % 4])
        s.add(px.P(rect(a, b, kw, 7), m)); s.add(f'<g opacity="0">{px.P(rect(a, b, kw, 7), col)}{anim("opacity", [0, 1, 0], [0, on, off], T)}</g>')
        cx = min(x + w - 6, a + kw // 2); pop = px.P(disc(cx - 1, b - 3, 2) | disc(cx + 2, b - 4, 2) | disc(cx, b - 6, 2), '#fff3cf') + px.P({(cx, b - 4), (cx + 1, b - 3)}, '#e8a93a')
        s.add(f'<g opacity="0"><g>{pop}{move([(0, 0), (0, 0), (rnd.choice([-4, 3, 5]), -(b - y - 8)), (0, 0)], [0, on, min(.99, off + .10), 1], T)}</g>{anim("opacity", [0, 1, 0], [0, on, min(.99, off + .10)], T)}</g>')

def scene_race(s, x, y, w, h):
    """IEEE paper: every baseline sprints, the stacked ensemble starts last and still wins. Bars start at 80%, as labelled."""
    T = 9; x0 = x + 52; full = w - 52 - 26; lo = 80.0; hi = max(v for _, v in RACE)
    for i, (n, v) in enumerate(RACE):
        ours = i == len(RACE) - 1; yy = y + i * 9; ln = round(full * (v - lo) / (hi - lo)); t0, t1 = (.24, .48) if ours else (.02, .16 + .02 * i); col = s.c('goldf' if ours else 'metal_d')
        s.text(n, x, yy, 1, 'gold' if ours else 'dim'); s.add(px.P(rect(x0, yy + 1, full, 5), s.c('empty')))
        s.add(f'<rect x="{x0}" y="{yy + 1}" width="{ln}" height="5" fill="{col}">{anim("width", [0, 0, ln, ln], [0, t0, t1, 1], T, False)}</rect>')
        run = px.P(disc(0, yy + 3, 2), s.c('gold' if ours else 'metal')); s.add(f'<g>{run}{move([(x0, 0), (x0, 0), (x0 + ln, 0), (x0 + ln, 0)], [0, t0, t1, 1], T)}</g>')
        s.text(f'{v:.1f}', x0 + full + 4, yy, 1, 'gold' if ours else 'dim')
    s.text('BARS START AT 80%', x, y + 9 * len(RACE) + 1, 1, 'dim')

# one small scene per loot card, each in a 26 x 32 box
def loot_medal(s, x, y):
    s.add(px.P({(x + 5 + i, y + i) for i in range(8)} | {(x + 6 + i, y + i) for i in range(8)} | {(x + 20 - i, y + i) for i in range(8)} | {(x + 19 - i, y + i) for i in range(8)}, s.c('accent')))
    s.add(px.P(disc(x + 13, y + 18, 10), s.c('goldf'))); s.add(px.P(disc(x + 13, y + 18, 8), _lerp(s.c('goldf'), '#7a4a00', .28))); s.add(px.P(px.text_cells('1', x + 9, y + 12, 2), '#fff6d8'))
    cid = s.clip(x + 3, y + 8, 21, 21); g = px.P({(x - 8 + i + e, y + 28 - i) for i in range(21) for e in range(3)}, '#ffffff')
    s.add(f'<g clip-path="url(#{cid})" opacity=".55"><g>{g}{move([(0, 0), (0, 0), (34, 0), (34, 0)], [0, .55, .75, 1], 4)}</g></g>')
def loot_press(s, x, y):
    s.add(px.P(px.cut_rect(x + 2, y, x + 24, y + 31, [1]), '#fffdf5')); s.add(px.P(rect(x + 2, y + 30, 22, 1) | rect(x + 23, y + 1, 1, 29), s.c('metal_d'))); s.add(px.P(rect(x + 5, y + 3, 16, 2), s.c('accent')))
    for i in range(6):                                                           # the abstract types itself, then gets stamped
        w = (16, 14, 16, 11, 16, 9)[i]; s.add(f'<rect x="{x + 5}" y="{y + 8 + i * 3}" width="{w}" height="1" fill="#7a8aa5">{anim("width", [0, 0, w, w], [0, .06 + i * .07, .13 + i * .07, 1], 6, False)}</rect>')
    s.add(f'<g>{px.P(rect(x + 2, y + 15, 23, 13), "#fffdf5")}{px.P(px.cut_rect(x + 1, y + 15, x + 26, y + 28, [1]) - px.cut_rect(x + 2, y + 16, x + 25, y + 27, [1]) | px.text_cells("OK!", x + 5, y + 18), "#c2312b")}{anim("opacity", [0, 1], [0, .62], 6)}</g>')
def loot_laptop(s, x, y):
    s.add(px.P(px.cut_rect(x + 1, y + 4, x + 26, y + 23, [1]), s.c('metal_d'))); s.add(px.P(rect(x + 3, y + 6, 21, 15), '#0b1026')); s.add(px.P(px.cut_rect(x - 2, y + 24, x + 29, y + 28, [0, 0, 1, 2]), s.c('metal')))
    for i, (ind, w, col) in enumerate(((0, 9, '#ff8a7a'), (2, 13, '#4cc9f0'), (4, 8, '#f5c542'), (4, 12, '#3fd6a8'), (0, 6, '#ff8a7a'))):
        s.add(f'<rect x="{x + 4 + ind}" y="{y + 7 + i * 3}" width="{w}" height="1" fill="{col}">{anim("width", [0, 0, w, w], [0, .05 + i * .14, .17 + i * .14, 1], 4, False)}</rect>')
def loot_atom(s, x, y):
    cx, cy = x + 13, y + 16
    for k, (ang, col, T) in enumerate(((0, 'c3', 2.4), (60, 'accent', 3), (120, 'c0', 3.6))):
        a = math.radians(ang); pt = lambda t: (round(cx + 13 * math.cos(t) * math.cos(a) - 5 * math.sin(t) * math.sin(a)), round(cy + 13 * math.cos(t) * math.sin(a) + 5 * math.sin(t) * math.cos(a)))
        s.add(px.P({pt(i * math.pi / 60) for i in range(120)}, s.c('metal_d'))); p = [pt(i * math.pi / 12) for i in range(25)]
        s.add(f'<g>{px.P(rect(-1, -1, 3, 3), s.c(col))}{move(p, [i / 24 for i in range(25)], T)}</g>')
    s.add(px.P(disc(cx, cy, 2), s.c('goldf')))
LOOT = dict(medal=loot_medal, press=loot_press, laptop=loot_laptop, atom=loot_atom)

def scene_merge(s, x, y, w, h):
    """SO-dedupe: two questions realise they are the same question."""
    T = 6; cy = y + h // 2 - 2
    def bub(bx, col, txt, bw=30):
        return px.P(px.cut_rect(bx, cy - 12, bx + bw, cy + 9, [2, 1]), col) + px.P({(bx + 5 + i, cy + 9 + j) for j in range(4) for i in range(4 - j)}, col) + px.P(px.text_cells(txt, bx + (bw - px.tw(txt)) // 2, cy - 5), '#ffffff')
    a, b = '#6b5fd6', '#1f86b8'; mid = w // 2 - 15
    s.add(f'<g><g>{bub(x + 4, a, "WHY?")}{move([(0, 0), (0, 0), (mid - 4, 0), (mid - 4, 0)], [0, .12, .45, 1], T)}</g><g>{bub(x + w - 34, b, "WHY?")}{move([(0, 0), (0, 0), (-(mid - 4), 0), (-(mid - 4), 0)], [0, .12, .45, 1], T)}</g>{anim("opacity", [1, 0], [0, .46], T)}</g>')
    s.add(f'<g opacity="0">{bub(x + w // 2 - 30, "#1a8a5f", "DUPLICATE", 60)}{anim("opacity", [0, 1, 0], [0, .46, .94], T)}</g>')

def scene_db(s, x, y, w, h):
    """AcadHub: 12 entities, all talking to each other."""
    pts = [(x + 8 + (i % 4) * (w - 16) // 3 + (3 if i // 4 == 1 else 0) - (3 if i % 4 == 3 else 0), y + 6 + (i // 4) * 17) for i in range(12)]
    edges = [(0, 1), (1, 2), (2, 3), (0, 4), (1, 5), (2, 6), (3, 7), (4, 5), (5, 6), (6, 7), (4, 8), (5, 9), (6, 10), (7, 11), (8, 9), (9, 10), (10, 11), (1, 6), (5, 10)]
    for a, b in edges: s.add(px.P(seg(*pts[a], *pts[b]), s.c('metal_d')))
    for route, col, T in (([0, 1, 6, 7, 11], 'accent', 5), ([8, 9, 5, 6, 2, 3], 'c2', 6), ([4, 5, 10, 11], 'c3', 4)):
        p = [pts[i] for i in route]; s.add(f'<g>{px.P(rect(-1, -1, 3, 3), s.c(col))}{move(p, [i / (len(p) - 1) for i in range(len(p))], T)}</g>')
    for i, (a, b) in enumerate(pts):
        s.add(px.P(px.cut_rect(a - 5, b - 4, a + 6, b + 5, [1]), s.c('metal'))); s.add(px.P(rect(a - 3, b - 2, 7, 1) | rect(a - 3, b, 5, 1) | rect(a - 3, b + 2, 7, 1), s.c('panel')))


# --------------------------------------------------------------------------- header and world map
def soft(s,x,y,near=2,far=16):
    d=min((max(a-x,x-c,b-y,y-e,0) for a,b,c,e in s.occ),default=99); return max(0,min(1,(d-near)/far))
def aurora(s,y0,h,base=12,amp=9,st=.8):
    """A whole curtain: fades in at the top, out at the bottom, and thins out softly around words."""
    rnd=random.Random(4); G={}; cols=['#2fd0c0','#35d6a0','#3dc8ff','#7d9bff','#b48cff','#ff8fb8']
    for x in range(WC):
        cr=y0+base+amp*math.sin(x/58+.4)+amp*.45*math.sin(x/21+1.3); cur=.5+.5*math.sin(x/6+3*math.sin(x/37))
        for k in range(-8,h):
            y=int(cr+k)
            if y<y0: continue
            a=(k+8)/8 if k<0 else (1-k/h)**1.5
            if px.bayer(x,y)<a*st*(.35+.65*cur)*soft(s,x,y):
                ci=max(0,min(5,int(x/WC*6+.6*math.sin(x/50)+k/h*1.2))); G.setdefault((ci,x*5//WC),set()).add((x,y))
    return ''.join(f'<g>{px.P(c,cols[i])}{anim("opacity",[.45,1,.45],[0,.5,1],round(4+b*1.3+i*.5,1),False,rnd.uniform(.1,4))}</g>' for (i,b),c in sorted(G.items()))
PAL = {'dark':dict(m=['#131a45','#182155','#0f1536','#0a0f28'],snow='#aebbe8',tip='#dfe6ff',gr='#1d2a5c',gd='#131c42',ge='#4a63c0',rock='#33437f',lake='#0e1a48',gl='#7fa0ff'),
     'light':dict(m=['#cdb9d8','#a99cc9','#7f86b4','#4f6a86'],snow='#fff3ee',tip='#ffffff',gr='#58b56c',gd='#3a8f55',ge='#a5e3a8',rock='#7b8a72',lake='#f4b9a0',gl='#fff3d6')}
def ridge(s,yb,h0,seed,col,snow=None,sharp=1.0,tile=WC,x1=WC):
    rnd=random.Random(seed); pk=[(rnd.uniform(0,tile),rnd.uniform(.55,1)) for _ in range(max(4,int(tile/52)))]
    def top(x):
        x%=tile; v=max(p-min(abs(x-c),tile-abs(x-c))/(h0*1.5/sharp) for c,p in pk); return yb-max(.18,v)*h0-1.6*math.sin(x*2*math.pi/tile*9+seed)-1.1*math.sin(x*2*math.pi/tile*23)
    t=[int(top(x)) for x in range(x1)]; c={(x,y) for x in range(x1) for y in range(t[x],yb+1)}; o=px.P(c,col)
    if snow: o+=px.P({(x,y) for x in range(x1) for y in range(t[x],t[x]+7) if t[x]<yb-h0*.62 and y-t[x]<2+(yb-h0*.62-t[x])*.5+(x*5%3)-1},snow)
    lit={(x,t[x]) for x in range(x1)}; return o+px.P(lit,_lerp(col,'#ffffff',.22))

def hero(s):
    """Header: a cliff above a lake, with a huge moon (or sun) framing the avatar at middle right."""
    p = PAL[s.theme]; dark = s.theme == 'dark'; H, yb = 202, 172; mx, my, mr = 364, 90, 46
    s.text(DEGREE_LINE, L, 12, 1, 'dim')
    for i, w in enumerate(NAME.split()):
        t = px.safe(w); s.add(px.P(px.text_cells(t, L + 2, 29 + i * 42, 5), s.c('accent'))); s.text(t, L, 26 + i * 42, 5, 'strong')
    for i, (t, col) in enumerate(HERO_LINES): s.text(t, L, 113 + i * 12, 1, col)
    # the disc: shaded edge, craters, and a dithered glow around it
    disc_ = {(x, y) for x in range(mx - mr, mx + mr + 1) for y in range(my - mr, my + mr + 1) if (x - mx) ** 2 + (y - my) ** 2 <= mr * mr + mr * .6}
    d = lambda x, y: math.hypot(x - mx, y - my)
    glow = {(x, y) for x in range(mx - 80, WC) for y in range(0, yb) if mr < d(x, y) < 78 and px.bayer(x, y) < (.42 if dark else .55) * (1 - (d(x, y) - mr) / (78 - mr)) and soft(s, x, y) > .3}
    base, lo, spot, gl = ('#d9e0fa', '#b3bee6', '#bcc6ea', '#3c4c9c') if dark else ('#ffd873', '#ffb94a', '#ffd062', '#fff1c8')
    edge = {(x, y) for x, y in disc_ if math.hypot(x - mx + 9, y - my + 9) > mr - 1 + px.bayer(x, y) * 7}
    art = (aurora(s, 0, 112, 16, 11, .95) if dark else '') + (px.P({(x, y) for x in range(mx - mr - 4, mx + mr + 5) for y in range(my - mr - 4, my + mr + 5) if d(x, y) < mr + 3.5}, '#1a2058') if dark else '') + px.P(glow, gl) + px.P(disc_, base)
    if dark: art += px.P((disc(mx - 27, my - 18, 5) | disc(mx + 30, my - 9, 4) | disc(mx - 33, my + 8, 3) | disc(mx + 8, my - 37, 3) | disc(mx + 35, my + 12, 3) | disc(mx - 14, my - 35, 2)) & disc_, spot)
    s.cur.sky_art = art + px.P(edge, lo); s.occupy(mx - mr - 3, my - mr - 3, mx + mr + 3, my + mr + 3); s.occupy(0, 146, WC, H + 8)
    s.add(ridge(s, yb, 24, 21, p['m'][0], p['tip']) + ridge(s, yb, 18, 6, p['m'][1], p['snow']) + ridge(s, yb, 10, 14, p['m'][2])); s.add(px.P(rect(0, yb, WC, H - yb), p['lake'])); rnd = random.Random(3)
    for k in range(4):                                                            # glints on the water
        c = set()
        for _ in range(26): c |= rect(rnd.randint(0, 312), rnd.randint(yb + 2, H - 8), rnd.randint(3, 12), 1)
        s.add(f'<g>{px.P(c, _lerp(p["lake"], p["gl"], .18 + .12 * k))}{anim("opacity", [1, .2, 1], [0, .5, 1], round(2.6 + k * .7, 1), False, k * .6 + .1)}</g>')
    rnd = random.Random(9); land = p['m'][3] if dark else '#2f5a4c'
    for x in range(4, 236, 11):                                                   # pines on the near shore
        x += rnd.randint(-3, 3); h = rnd.randint(13, 22); by = H - 10 + rnd.randint(-2, 2)
        s.add(px.P({(x + a, by - h + j) for j in range(h) for a in range(-int((j % 6) * .7 + j * .16), int((j % 6) * .7 + j * .16) + 1)} | rect(x, by, 1, 5), land))
    s.add(px.P({(x, y) for x in range(WC) for y in range(int(H - 7 - 2 * math.sin(x / 19)), H)}, land))
    s.add(avatar_svg(s.theme, mx - 34, 62, False))
    # the cliff he stands behind: ledges, cracks and a grassy lip
    top = lambda x: round(124 + 1.6 * math.sin(x / 6) + 1.1 * math.sin(x / 2.7) + max(0, 318 - x) * .9); wall = lambda y: 304 - (y - 136) * .30 + 3 * math.sin(y / 5) + 2 * math.sin(y / 2.2)
    cl = {(x, y) for x in range(272, WC) for y in range(top(x), H) if x > wall(y)}; rock, hi, lo2 = ('#111a45', '#26336f', '#0a1030') if dark else ('#7c8f86', '#a9bcae', '#5c6f69')
    s.add(px.P(cl, rock)); rnd = random.Random(12); ledge, crack = set(), set()
    for _ in range(40):
        a, b = rnd.randint(286, WC), rnd.randint(137, H - 4); n = rnd.randint(5, 18); ledge |= {(a + i, b + (i * 3 // n)) for i in range(n)}; crack |= {(a + i, b + 1 + (i * 3 // n)) for i in range(n)} | {(a + n, b + 1 + j) for j in range(rnd.randint(2, 7))}
    rim = {q for q in cl if (q[0] - 1, q[1]) not in cl or (q[0] - 2, q[1]) not in cl}
    s.add(px.P(crack & cl, lo2)); s.add(px.P((ledge | rim) & cl, hi)); tops = {}
    for x, y in cl: tops[x] = min(tops.get(x, 999), y)
    xs = [x for x in tops if x > 310]; s.add(px.P({(x, tops[x] + j) for x in xs for j in range(3 + (x * 7 % 5) // 2)}, p['gr'])); tuft = {(x + a, tops[x] - b) for x in rnd.sample(xs, 22) for a, b in ((0, 1), (0, 2), (1, 3), (-1, 1))}
    s.add(px.P({(x, tops[x]) for x in xs} | tuft, p['ge']))
    for k in range(9):                                                            # fireflies
        x, y = rnd.randint(200, 440), rnd.randint(146, H - 14); s.add(f'<g><g>{px.P(rect(x, y, 1, 1), "#ffe28a")}{anim("opacity", [0, 1, 0], [0, .5, 1], round(rnd.uniform(1.8, 3.6), 1), False, rnd.uniform(.1, 3))}</g>{move([(0, 0), (4, -5), (8, 0), (0, 0)], [0, .35, .7, 1], 7)}</g>')
    s.add(px.P({(x, y) for x in range(WC) for y in range(int(H - 7 - 2 * math.sin(x / 19)), H + 8) if y < H or px.bayer(x, y) < 1 - (y - H + 1) / 9}, land))   # shoreline, fading into the page
    return H + 8

def world_map(s, y):
    """Papers and projects as stars, joined through the skills they share. Each one lights up its links in turn."""
    c = s.c; H = 188; s.panel(L, y, R - L, H); at = lambda k: (L + WORLD[k][0] * (R - L) // 312, y + WORLD[k][1]); kind = lambda k: WORLD[k][3]; tone = dict(paper='goldf', project='accent', next='c1')
    for a, b in LINKS: s.add(px.P({(u, w) for u, w in seg(*at(a), *at(b)) if 'next' not in (kind(a), kind(b)) or (u + w) % 5 < 3}, c('divider')))
    cyc = [k for k in ('dt', 'ie', 'en', 'so', 'ac', 'ca', 'ev') if k in WORLD]; n = len(cyc); T = 2 * n
    for i, k in enumerate(cyc):
        reach = [e for e in LINKS if k in e]; hub = {x for e in reach for x in e if x != k and x != 'ml'}; reach += [e for e in LINKS if set(e) & hub and e not in reach]
        vals, tm = ([1, 0], [0, 1 / n]) if i == 0 else ([0, 1, 0], [0, i / n, min(.999, (i + 1) / n)]); lit = set().union(*[seg(*at(a), *at(b)) for a, b in reach])
        dots = ''.join(f'<g>{px.P(rect(-1, -1, 3, 3), c("strong"))}{move([at(a), at(b)], [0, 1], 1)}</g>' for a, b in reach); s.add(f'<g opacity="0">{px.P(lit, c(tone[kind(k)]))}{dots}{anim("opacity", vals, tm, T)}</g>')
    for k, (_, _, t, ty) in WORLD.items():
        x, z = at(k); w = px.tw(px.safe(t))
        if ty == 'skill': s.add(px.P(rect(x - w // 2 - 3, z - 5, w + 6, 11), c('empty'))); s.text(t, x - w // 2, z - 3, 1, 'label'); continue
        rr = 6 if ty == 'paper' else 5; col = c(tone[ty]); dd = lambda a, b: math.hypot(a, b)
        halo = {(x + a, z + b) for a in range(-14, 15) for b in range(-14, 15) if rr < dd(a, b) < 14 and (b > -7 if ty == 'paper' else b < 7) and px.bayer(x + a, z + b) < .38 * (1 - (dd(a, b) - rr) / (14 - rr))}
        s.add(f'<g>{px.P(halo, col)}{anim("opacity", [.4, 1, .4], [0, .5, 1], 3 + len(t) % 4 * .5, False)}</g>'); s.add(px.P(disc(x, z, rr), col) + px.P(disc(x, z, rr - 2), c('panel')) + px.P(rect(x - 1, z - 1, 3, 3), col))
        tx = min(R - 6 - w, max(L + 6, x - w // 2)); ly = z - 16 if ty == 'paper' else z + 9; s.add(px.P(rect(tx - 2, ly - 1, w + 4, 9), c('panel') if s.theme == 'dark' else '#fff6ee')) if k == 'en' else None; s.text(t, tx, ly, 1, 'gold' if ty == 'paper' else 'strong')
    q = L + 10
    for lab, k in (('PAPER', 'paper'), ('PROJECT', 'project'), ('IN PROGRESS', 'next')): s.add(px.P(disc(q + 2, y + H - 8, 2), c(tone[k]))); q = s.text(lab, q + 8, y + H - 11, 1, 'dim') + 8
    return y + H


LEVELS = {'dark': ['#5b2a5e', '#9a3a7c', '#e0527a', '#ff8a7a'], 'light': ['#8fdcb8', '#4cc79a', '#1f9f6c', '#0a7f55']}
def game(s, live, y0):
    """Contribution invaders: the ship clears the last 12 months, shot by shot."""
    keep = 52; off = max(0, live['cols'] - keep); cells = [(c - off, r, l) for c, r, l in live['cells'] if c >= off]
    pitch, body, cols = 7, 6, min(keep, live['cols']); x0 = L + (R - L - (cols * pitch - 1)) // 2; ys = y0 + 7 * pitch + 5
    s.occupy(x0 - 1, y0 - 1, x0 + cols * pitch, ys + 7); box = lambda c, r: rect(x0 + c * pitch, y0 + r * pitch, body, body)
    s.add(px.P({c for a in range(cols) for b in range(7) for c in box(a, b)}, s.c('empty')))
    tg = {}
    for c, r, _ in cells: tg.setdefault(c, []).append(r)
    shots = [(c, r) for c in sorted(tg) for r in sorted(tg[c], reverse=True)]; dt = min(.22, 36 / max(len(shots), 1)); t, last, sched = 1.0, None, []
    for c, r in shots:
        if last is not None and c != last: t += .05
        sched.append((c, r, t)); t += dt; last = c
    T = round(max(t + 2.5, 4), 2); hit = {(c, r): q for c, r, q in sched}; ship = px.P(px.icon_cells('ship', -2, ys), s.c('label'))
    for c, r, l in cells:
        col = LEVELS[s.theme][min(l, 4) - 1]; q = hit[(c, r)]
        s.add(f'<path d="{px.path_d(box(c, r))}" fill="{col}">{anim("fill", [col, "#ffffff"], [0, (q + .14) / T], T)}{anim("opacity", [1, 0], [0, (q + .23) / T], T)}</path>')
    if not sched: s.add(f'<g transform="translate({x0} 0)">{ship}</g>'); return ys + 6
    s.add(f'<g>{ship}{move([(x0 + sched[0][0] * pitch, 0)] + [(x0 + c * pitch, 0) for c, _, _ in sched], [0] + [q / T for _, _, q in sched], T, True)}</g>')
    ts, xy, op = [0], [(0, 0)], [0]
    for c, r, q in sched:
        x = x0 + c * pitch + 2; b = y0 + r * pitch + 2
        for d, yy, o in ((0, ys - 4, 1), (.05, (ys + b) // 2, 1), (.10, b, 1), (.14, b, 0)): ts.append((q + d * min(1, dt / .15)) / T); xy.append((x, yy)); op.append(o)
    s.add(f'<g opacity="0"><rect width="1" height="3" fill="{s.c("gold")}"/>{move(xy, ts, T, True)}{anim("opacity", op, ts, T)}</g>')
    return ys + 6


# --------------------------------------------------------------------------- page
def layout(s, live, wx):
    c = s.c; nodes = []; now = now_local(); night = now.hour < 6 or now.hour >= 19

    def heading(title, icon, y, note=None):
        n = len(nodes) + 1; nodes.append((y + 6, icon))
        s.add(px.P(px.text_cells(px.safe(title), L + 1, y + 1, 2), px.shade(c('accent'), .38) if s.theme == 'dark' else px.tint(c('accent'), .6)))
        s.text(title, L, y, 2, 'accent'); s.text_r(f'{n:02d} / {TOTAL:02d}', R, y + 4, 1, 'dim'); s.dotted(L, R, y + 19); s.occupy(L, y + 17, R, y + 21); y += 27
        if note: y = s.para(note, L, y, R, 'dim') + 4
        return y
    def kv(lab, val, y, x=L + 10, col=66, x1=R - 10, lc='label', vc='ink'):
        s.text(lab, x, y, 1, lc); return s.para(val, x + col, y, x1, vc)

    # ---------------------------------------------------------------- hero
    s.begin('hero', 0); y = hero(s); s.end(y); s.begin('card', y); y += 6

    # ---------------------------------------------------------------- 01 player card
    y = heading('PLAYER CARD', 'card', y); ptop = y; y += 9; i = len(s.content)
    rows = CARD + [('LOCAL', (f"PATIALA, {wx['temp']}C, {wx['name']}" if wx else ('NIGHT, PATIALA' if night else 'DAYTIME, PATIALA')) )]
    s.content.append('')
    for lab, v in rows: y = kv(lab, v, y, x1=R - 56)
    y = max(y, ptop + 50) + 4
    mark = len(s.content); s.panel(L, ptop, R - L, y - ptop); pan = s.content[mark:]; del s.content[mark:]; s.content[i:i + 1] = pan
    cat = json.load(open(os.path.join(HERE, 'cat_cells.json'))); kx, ky = R - 50, ptop + 13; put = lambda cells: {(a + kx, b + ky) for a, b in cells}
    for col, cells in cat['body']: s.add(px.P(put(cells), col))
    for f, (col, cells) in enumerate(cat['tail']): s.add(f'<g>{px.P(put(cells), col)}{anim("opacity", [1 - f, f], [0, .5], 2.4)}</g>')
    if night:
        for k in range(3): s.add(f'<g opacity="0">{px.P(px.text_cells("Z", 0, 0), c("dim"))}{move([(kx + 30 + k * 3, ky + 1), (kx + 35 + k * 3, ky - 9)], [0, 1], 3.6)}{anim("opacity", [0, 1, 0, 0], [0, .1 + k * .2, .4 + k * .2, 1], 3.6)}</g>')
    else:
        s.add(px.P(put(rect(10, 10, 4, 1) | rect(24, 10, 4, 1)), '#e9a35c')); s.add(f'<g>{px.P(put(rect(10, 9, 3, 4) | rect(25, 9, 3, 4)), "#2a1608")}{px.P(put({(10, 9), (25, 9)}), "#ffffff")}{anim("opacity", [1, 0, 1], [0, .92, .97], 4)}</g>')
    if wx and wx['rain']:
        rr = random.Random(3); dr = {(rr.randint(L, R), rr.randint(ptop - 90, ptop + 50)) for _ in range(46)}; dr = {(a, b + k) for a, b in dr for k in (0, 1, 2)}
        s.add(f'<g opacity=".55">{px.P(dr, "#5aa9e6")}{move([(0, 0), (-10, 60)], [0, 1], .9)}</g>')
    y = strip(s, y + 2, 'hills', 0); s.end(y)

    # ---------------------------------------------------------------- 02 research: two papers, equal space, one slice each
    for i, P_ in enumerate(PAPERS):
        s.begin(P_['slice'], y); y = heading('MAIN QUEST: RESEARCH', 'sword', y + 6) if i == 0 else y + 2
        ptop = y; at = len(s.content); X, X1 = L + 10, R - 10; y += 9
        s.add(px.P(px.icon_cells(P_['icon'], X, y - 1, 2), c('goldf'))); s.text(P_['award'], X + 24, y, 2, 'gold'); s.text(P_['where'], X + 24, y + 18, 1, 'ink')
        for k, (a, b) in enumerate(((X + 20, y), (X - 4, y + 14), (X1 - 6, y + 2), (X1 - 20, y + 10))): s.add(f'<path d="{px.path_d({(a, b), (a - 1, b), (a + 1, b), (a, b - 1), (a, b + 1)})}" fill="{c("gold")}">{s.blink(1.4, 2.8, random.Random(k + i * 9))}</path>')
        y = s.para(P_['title'], X, y + 32, X1, 'strong') + 2; s.dotted(X, X1, y); y += 7
        if P_['scene'] == 'robot': scene_robot(s, X, y - 3, 216, 62)
        else: scene_race(s, X, y, 212, 62)
        bx = X + 232; s.text(P_['big'], bx, y, 3, 'gold')
        for k, l in enumerate(P_['notes']): s.text(l, bx, y + 28 + k * LINE, 1, 'ink' if k == 0 else 'dim', R - 2)
        y += 66; s.dotted(X, X1, y); y += 7; s.text(P_['line'], X, y, 1, 'accent'); y = kv('WITH', P_['team'], y + 12, X, 30, X1, 'dim', 'dim') + 4
        mark = len(s.content); s.panel(L, ptop, R - L, y - ptop, True); pan = s.content[mark:]; del s.content[mark:]; s.content[at:at] = pan
        y = strip(s, y + 2, 'moon', 1) if i == len(PAPERS) - 1 else y + 3; s.end(y)

    # ---------------------------------------------------------------- 03 projects: every card is its own slice (= its own link)
    s.begin('campuscare', y); y = heading('SIDE QUESTS', 'flag', y + 6)
    H = 74; s.panel(L, y, R - L, H); scene_nfc(s, R - 132, y + 3, 124, 74); X = L + 10; yy = y + 9; s.add(px.P(rect(X, yy, 3, 7), c('accent'))); s.text('CAMPUSCARE', X + 7, yy, 1, 'strong'); yy += 13
    s.text('NFC CLINIC CHECK-IN', X, yy, 1, 'accent'); yy = s.para('LIVE CLINIC QUEUE, DIGITAL PRESCRIPTIONS, ALLERGY ALERTS.', X, yy + 13, R - 138) + 3
    s.para('FASTAPI . REACT . REDIS', X, yy, R - 138, 'dim'); y += H + 4; s.end(y)
    cards = [('enerlytics', 'ENERLYTICS', '52,585 BUILDINGS', '4 BEHAVIOURAL SEGMENTS, $0.3M POTENTIAL SAVING.', 'PCA . K-MEANS', scene_city),
             ('popcorn', 'POPCORNKEYS', '108 KB, 0 AUDIO FILES', 'LIVE-SYNTHESIZED SWITCH SOUND, 13 PROFILES.', 'C# . WASAPI . WINDOWS', scene_keys),
             ('dedupe', 'SO-DEDUPE', 'DUPLICATE QUESTIONS', 'SENTENCE EMBEDDINGS VS A TF-IDF BASELINE.', 'SENTENCE-BERT . DBSCAN', scene_merge),
             ('acadhub', 'ACADHUB', '12-TABLE SCHEMA', 'ROLE-BASED ACCESS, TRIGGERS, PROCEDURES.', 'MYSQL . PL/SQL', scene_db)]
    H = 127
    for i, (sl, name, stat, desc, tags, fn) in enumerate(cards):
        lft = i % 2 == 0; x0, x1 = (0, WC // 2) if lft else (WC // 2, WC); s.begin(sl, y, x0, x1); cx = L if lft else WC // 2 + 4; cw = 195
        s.panel(cx, y + 3, cw, H); fn(s, cx + 7, y + 9, cw - 14, 46); s.dotted(cx + 7, cx + cw - 7, y + 59); yy = y + 66; X = cx + 8
        s.add(px.P(rect(X, yy, 3, 7), c('accent'))); s.text(name, X + 7, yy, 1, 'strong', cx + cw - 4); s.text(stat, X, yy + 12, 1, 'accent', cx + cw - 4); yy = s.para(desc, X, yy + 24, cx + cw - 7, 'ink', cx + cw - 5) + 2
        s.text(tags, X, yy, 1, 'dim', cx + cw - 4)
        s.end(y + H + 5)
        if not lft: y += H + 5
    s.begin('coast', y); y = strip(s, y - 6, 'city', 2); s.end(y)

    # ---------------------------------------------------------------- 04 wins
    s.begin('wins', y); y = heading('LOOT', 'trophy', y + 6)
    for i, (ic, lab, title, sub) in enumerate(WINS):
        x = L + (i % 2) * 203; yy = y + (i // 2) * 51; s.panel(x, yy, 195, 46, True); LOOT[ic](s, x + 7, yy + 7)
        s.text(lab, x + 41, yy + 7, 1, 'gold'); s.text(title, x + 41, yy + 19, 1, 'strong'); s.text(sub, x + 41, yy + 31, 1, 'dim', x + 193)
        for k, (a, b) in enumerate(((x + 188, yy + 7), (x + 180, yy + 13))): s.add(f'<path d="{px.path_d({(a, b), (a - 1, b), (a + 1, b), (a, b - 1), (a, b + 1)})}" fill="{c("gold")}">{s.blink(1.6, 3.2, random.Random(i * 2 + k))}</path>')
    y += 108; s.text('ALSO COLLECTED', L, y, 1, 'label'); y += 14
    for i, (ic, t, sub) in enumerate(ALSO):
        x = L + (i % 2) * 203; yy = y + (i // 2) * 22; s.add(px.P(px.icon_cells(ic, x + 2, yy + 5, 1), c('label'))); s.text(t, x + 16, yy, 1, 'ink'); s.text(sub, x + 16, yy + 10, 1, 'dim')
    y = strip(s, y + 22 * ((len(ALSO) + 1) // 2) - 4, 'peak', 3); s.end(y)

    # ---------------------------------------------------------------- 05 career as a loss curve
    s.begin('timeline', y); y = heading('TRAINING LOG', 'chart', y + 6); H = 146; s.panel(L, y, R - L, H); gx, gy, gw, gh = L + 14, y + 32, R - L - 28, 96
    s.text('MILESTONES', L + 10, y + 7, 1, 'label'); s.text_r('AUG 2024 TO NOW', R - 10, y + H - 13, 1, 'dim')
    n = len(CHECKPOINTS); rnd = random.Random(8); f = lambda u: -.0 + .70 * (1 - math.exp(-2.3 * u)) / (1 - math.exp(-2.3)); xs = [gx + 8 + round(i * (gw - 30) / (n - 1)) for i in range(n)]; u = lambda x: (x - gx) / gw
    noise = 0; curve = set(); prev = None
    for x in range(gx, gx + gw + 1):
        noise = noise * .6 + rnd.gauss(0, 1.5) * (1 - .6 * u(x)); v = gy + gh * f(u(x)) + (0 if any(abs(x - a) < 2 for a in xs) else noise); q_ = round(v)
        curve |= seg(x - 1, prev, x, q_) if prev is not None else {(x, q_)}; prev = q_
    s.add(px.P({(x, y + H - 19) for x in range(gx, gx + gw) if x % 4 < 3} | {(gx - 3, a) for a in range(gy, y + H - 19) if a % 4 < 3}, c('divider')))
    cid = s.clip(gx - 2, y, gw + 6, H); s.defs[-1] = s.defs[-1].replace('/></clip', f'>{anim("width", [0, gw + 6, gw + 6], [0, .45, 1], 12, False)}</rect></clip')
    s.add(px.P(curve, _lerp(c('accent'), c('panel'), .62))); s.add(f'<g clip-path="url(#{cid})">{px.P(curve | {(a, b + 1) for a, b in curve}, c("accent"))}</g>')
    for i, ((nm_, d, hot), x) in enumerate(zip(CHECKPOINTS, xs)):
        py = round(gy + gh * f(u(x))); up = i % 2 == 1; col = 'gold' if hot else 'ink'
        ly = (py - 27 if up else py + 12); 
        if i == 0: ly = py + 34
        lx = min(R - 8 - max(px.tw(nm_), px.tw(d)), max(L + 18, x - px.tw(nm_) // 2)); a, b = (ly + 18, py - 4) if ly < py else (py + 5, ly - 2)
        s.add(px.P({(x, k) for k in range(a, b) if k % 3}, c('divider'))); s.text(nm_, lx, ly, 1, col); s.text(d, min(lx, R - 8 - px.tw(d)), ly + 9, 1, 'dim')
        s.add(px.P(px.cut_rect(x - 3, py - 3, x + 4, py + 4, [1]), c('goldf' if hot else 'accent'))); s.add(px.P(rect(x - 1, py - 1, 3, 3), c('panel')))
    y = strip(s, y + H + 2, 'rack', 4); s.end(y)

    # ---------------------------------------------------------------- 06 skill tree
    s.begin('stack', y); y = heading('SKILL TREE', 'tree', y + 6); ptop = y; at = len(s.content); y += 9; X = L + 10; tx = X + 4; bxs = X + 84; first = y + 3
    for i, (br, sk, used) in enumerate(SKILLS):
        s.add(px.P({(k, y + 3) for k in range(tx, tx + 8)} | rect(tx - 1, y + 2, 3, 3), c('accent'))); s.text(br, tx + 12, y, 1, 'label'); x = bxs
        for k in sk:
            w = px.tw(px.safe(k)); s.add(px.P(rect(x, y + 2, 3, 3), c('accent'))); s.text(k, x + 6, y, 1, 'strong', R - 4); x += w + 14
        s.text(f'> USED IN {used}', bxs + 6, y + 9, 1, 'dim', R - 4); last = y + 3; y += 21
    trunk = rect(tx, first, 1, last - first); s.content.insert(at, px.P(trunk, c('divider')))
    s.add(f'<g>{px.P(rect(tx - 1, 0, 3, 4), c("gold"))}{move([(0, first), (0, last - 3)], [0, 1], 4)}</g>'); s.dotted(X, R - 10, y); y += 7
    for lab, v in BASE: y = kv(lab, v, y, X, 66, R - 6, 'label', 'ink') + 1
    y += 4; mark = len(s.content); s.panel(L, ptop, R - L, y - ptop); pan = s.content[mark:]; del s.content[mark:]; s.content[at:at] = pan
    y = strip(s, y + 2, 'sea', 5); s.end(y)

    # ---------------------------------------------------------------- 07 how the work connects
    s.begin('world', y); y = heading('WORLD MAP', 'dots', y + 6); y = world_map(s, y)
    y = strip(s, y + 2, 'hills', 6); s.end(y)

    # ---------------------------------------------------------------- 08 live
    s.begin('live', y); y = heading('LIVE ACTIVITY', 'pulse', y + 6); d_ = live['updated']; fresh = live['source'] == 'live'
    s.text(str(live['total']), L, y, 3, 'strong'); s.text('CONTRIBUTIONS IN 12 MONTHS', L + px.tw(str(live['total']), 3) + 9, y + 2, 1, 'ink')
    tail = 'LIVE' if fresh else f'AS OF {d_.day} {MON[d_.month - 1]} {d_.year}'
    if fresh: tail = f'CURRENT STREAK: {live["streak"]} DAY{"S" * (live["streak"] != 1)}' if live['streak'] else 'UPDATED TODAY'
    s.text(tail, L + px.tw(str(live['total']), 3) + 9, y + 13, 1, 'dim'); y += 32
    if live['commits'] and SHOW_COMMITS:                                                          # empty panels are simply not drawn
        s.text('LATEST COMMITS', L, y, 1, 'label'); y += 13
        for cm in live['commits'][:3]: s.text(px.clip(cm['repo'], 50), L, y, 1, 'accent'); s.text_r(fmt(cm['date']), R, y, 1, 'dim'); s.text(px.clip(cm['msg'], 66), L, y + 10, 1, 'ink'); y += 23
        y += 3
    s.text('CONTRIBUTION INVADERS', L, y, 1, 'gold'); s.text_r('LAST 12 MONTHS', R, y, 1, 'dim'); y = game(s, live, y + 13)
    y = strip(s, y, 'moon', 7); s.end(y)

    # ---------------------------------------------------------------- 09 contact: one slice per row, so each is clickable
    s.begin('contact', y); y = heading('CONTINUE?', 'mail', y + 6); s.end(y)
    for sl, ic, lab, v in CONTACT:
        s.begin(sl, y); s.panel(L, y + 1, R - L, 26); s.add(px.P(px.icon_cells(ic, L + 9, y + 6, 2), c('accent'))); s.text(lab, L + 34, y + 11, 1, 'strong'); s.text(v, L + 92, y + 11, 1, 'label')
        s.add(f'<g>{px.P(px.text_cells(">", R - 14, y + 11), c("accent"))}{move([(0, 0), (3, 0), (0, 0)], [0, .5, 1], 1.2)}</g>'); y += 31; s.end(y)
    s.begin('end', y)
    tops = {'light': ['#7be08f', '#4cc06b', '#2f9e57'], 'dark': ['#0d1330', '#141d44', '#1c2a5e']}[s.theme]; hc = y + 44; s.occupy(0, y, WC, hc)
    if s.theme == 'light': sun = {(a, b) for a, b in disc(364, y + 22, 15) if not (b > y + 18 and b % 4 == 0)}; s.add(px.P(sun, '#ff8a3c') + px.P({(a, b) for a, b in sun if b < y + 16 and a < 364}, '#ffb347'))
    for i, col in enumerate(tops):
        s.add(px.P({(x, yy) for x in range(WC) for yy in range(int(y + 20 + i * 7 - 8 * math.sin(x / (31 + i * 9) + i * 1.7) * .6 - 2.5 * math.sin(x / (11 + i * 3) + i)), hc)}, col))
    s.end(hc); s.hc = hc

    # the path, the walker, and an item to pick up at every section
    ys = [a for a, _ in nodes]; ev, arrive, T = walk_plan(ys); wk = walker(s, ev, T)
    cs, cy, dark, li = s.city; t0 = next(p[0] + (cy - 10 - p[1]) / max(1, q[1] - p[1]) * (q[0] - p[0]) for p, q in zip(ev, ev[1:]) if p[1] <= cy - 10 <= q[1])
    for (front, band), cells in sorted(dark.items()):                             # as he walks past, the lights come on from left to right
        on = t0 + band * .14; cs.content.append(f'<g opacity="0">{px.P(cells, li if front or s.theme == "light" else "#b39a62")}{anim("opacity", [0, 1, 0], [0, on / T, min(.999, (on + 9) / T)], T)}</g>')
    for sl in s.slices:
        if sl.x0 != 0: continue
        a, b = max(sl.y0, ys[0]), min(sl.y1, ys[-1])
        head = [px.P({(xx, yy) for xx in (TRACK - 1, TRACK) for yy in range(a, b) if yy % 6 < 4}, c('divider'))] if b > a else []
        for (ny, ic), t in zip(nodes, arrive):
            if sl.y0 <= ny < sl.y1:
                ico = px.P(px.icon_cells(ic, TRACK - 4, ny - 3), c('gold')); hold = 2.2
                head.append(f'<g>{px.P(px.cut_rect(TRACK - 7, ny - 6, TRACK + 7, ny + 8, [2, 1]), c("panel"))}<g>{ico}{anim("opacity", [1, 0, 1], [0, max(.001, (t + .3) / T), (t + 3.5) / T if t + 3.5 < T else .999], T)}</g></g>')
        sl.content[0:0] = head; sl.content.append(wk)


def build(theme, live, wx):
    s = Page(theme); layout(s, live, wx)
    if theme == 'dark': s.planets()
    os.makedirs(OUT, exist_ok=True); size = 0
    for sl in s.slices:
        svg = s.render(sl); size += len(svg)
        with open(os.path.join(OUT, f'{sl.name}-{theme}.svg'), 'w', encoding='utf-8') as f: f.write(svg)
    print(f'{theme}: {len(s.slices)} slices, {size // 1024} KB, {s.hc * SCALE:g}px tall'); return [sl.name for sl in s.slices]


if __name__ == '__main__':
    live, wx = get_live(), get_weather()
    for theme in ('light', 'dark'): names = build(theme, live, wx)
    json.dump(names, open(os.path.join(OUT, 'slices.json'), 'w'))
