"""Build doshproperty.html: DoshProperty mock-up (3 Dec).
Sydney split into Dosh Zones of 20 postcodes (DZ01-DZ08). Each zone holds builds from Duston Homzz (DH codes)
or partner developers (DP codes); the projects and their figures are read from services.html, so both pages match.
Each build's capital is split into 10,000 numbered units; members reserve units, and when every unit is taken the
build goes ahead and members share the projected profit at completion. Not funded by the deadline: everyone is refunded.
Sample data only. Same page format as the other new pages (doshcoin.html template, black page, slate panels).
Usage: python3 build.py [output path]"""
import pathlib, re, sys, json, math

SITE = pathlib.Path('/home/claude/dosh-capital/site')
PAGES = pathlib.Path('/home/claude/work/pages/build.py').read_text()
BASE_CSS = re.search(r"BASE_CSS = r'''(.*?)'''", PAGES, re.S).group(1)
TODO = lambda t: f'<span class="todo" title="To be confirmed before launch">{t}</span>'
UNITS = 10000

# Dosh Zone code, name, map position (x, y), sample postcodes (20), sample suburbs for builds (suburb, postcode)
ZONES = [
    ('DZ01', 'Inner West', (195, 170), '2037 2038 2039 2040 2041 2042 2043 2044 2045 2046 2047 2048 2049 2050 2130 2131 2132 2133 2203 2204', [('Leichhardt', 2040), ('Marrickville', 2204), ('Abbotsford', 2046)]),
    ('DZ02', 'Eastern Suburbs', (311, 170), '2010 2011 2016 2017 2018 2019 2020 2021 2022 2023 2024 2025 2026 2027 2028 2029 2030 2031 2034 2035', [('Randwick', 2031), ('Maroubra', 2035), ('Mascot', 2020)]),
    ('DZ03', 'North Shore & Ryde', (253, 70), '2060 2061 2062 2063 2064 2065 2066 2067 2068 2069 2070 2071 2072 2073 2074 2075 2076 2077 2079 2080 2081 2082 2083 2088 2089 2090 2109 2110 2111 2112 2113 2114 2115 2116 2117 2121 2122 2127 2128 2134 2135 2136 2137 2138 2139 2140', [('Gordon', 2072), ('Macquarie Park', 2113), ('Hornsby', 2077)]),
    ('DZ04', 'Northern Beaches', (368, 70), '2084 2085 2086 2087 2092 2093 2094 2095 2096 2097 2099 2100 2101 2102 2103 2104 2105 2106 2107 2108', [('Dee Why', 2099), ('Narrabeen', 2101), ('Brookvale', 2100)]),
    ('DZ05', 'Hills & North West', (138, 70), '2118 2119 2120 2125 2126 2146 2147 2148 2151 2152 2153 2154 2155 2156 2157 2158 2159 2753 2754 2755 2756 2757 2758 2761 2762 2763 2765 2766 2767 2768 2769 2770 2775', [('Kellyville', 2155), ('Dural', 2158), ('Windsor', 2756), ('Schofields', 2762)]),
    ('DZ06', 'Parramatta & Penrith', (80, 170), '2141 2142 2143 2144 2145 2150 2160 2161 2162 2163 2164 2165 2166 2190 2191 2192 2196 2197 2198 2200 2747 2748 2749 2750 2759 2760 2773 2774 2776 2777 2778 2779 2780 2782 2783 2784 2785 2786', [('Parramatta', 2150), ('Penrith', 2750), ('Merrylands', 2160)]),
    ('DZ07', 'South West & Airport', (138, 270), '2167 2168 2170 2171 2173 2174 2176 2177 2178 2179 2555 2556 2557 2558 2559 2560 2565 2566 2567 2570 2745', [('Oran Park', 2570), ('Badgerys Creek', 2555), ('Leppington', 2179)]),
    ('DZ08', 'St George & Sutherland', (253, 270), '2205 2207 2208 2209 2210 2211 2212 2216 2217 2218 2219 2220 2221 2222 2223 2224 2225 2226 2229 2232', [('Kogarah', 2217), ('Hurstville', 2220), ('Caringbah', 2229)]),
]

def load_projects():
    """The builds and their figures come from the Services page (propertyCategories / project data)."""
    import random
    svc = (SITE / 'services.html').read_text()
    cats = {c: (dev, title) for c, dev, title in re.findall(r"\{ code:'(D[HP]\d\d)', developer:'([^']*)', title:'([^']*)'", svc)}
    rows = re.findall(r"'(D[HP]\d\d\.\d\d)': \{ name:'([^']*)', sales:([\d.]+), costs:([\d.]+), profit:([\d.]+), roDev:([\d.]+), capital:([\d.]+), targetReturn:([\d.]+), exampleReturn:(\d+), months:(\d+) \}", svc)
    rng = random.Random(12)
    order = list(range(len(rows))); rng.shuffle(order)
    out = []
    per_zone = 6   # 6 builds in each Sydney zone; the rest are kept for other cities later
    for slot, i in enumerate(order[:per_zone * len(ZONES)]):
        code, name, sales, costs, profit, rodev, cap, tr, ex, months = rows[i]
        dev, title = cats.get(code[:4], ('Partner developer', 'Property build'))
        z = ZONES[slot % len(ZONES)]; sub, pc = z[4][(slot // len(ZONES)) % len(z[4])]
        pct = rng.choice([100, 100] + list(range(24, 99)))
        out.append({'code': code, 'name': name, 'type': title, 'dev': dev, 'zone': z[0], 'suburb': sub, 'pc': pc,
                    'sales': float(sales), 'costs': float(costs), 'profit': float(profit), 'rodev': float(rodev), 'capital': float(cap),
                    'target': float(tr), 'example': int(ex), 'months': int(months), 'pct': pct, 'days': 0 if pct >= 100 else rng.randint(2, 28)})
    return sorted(out, key=lambda h: h['code'])

PROJECTS = load_projects()

def money(v): return f'${v:,.0f}'

def hexpath(cx, cy, r=61):
    pts = [(cx + r * math.cos(math.radians(60 * k - 30)), cy + r * math.sin(math.radians(60 * k - 30))) for k in range(6)]
    return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + 'Z'

def mix(a, b, t):
    a, b = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x + (y - x) * t):02x}' for x, y in zip(a, b))

def demand(code):
    hs = [h['pct'] for h in PROJECTS if h['zone'] == code]
    return round(sum(hs) / len(hs)) if hs else 0

def main():
    hexes = ''
    for code, name, (x, y), *_ in ZONES:
        d = demand(code)
        base = mix('#16332b', '#0f8a62', max(0, min(1, (d - 45) / 40)))
        words = name.split(' ')
        if name == 'Western Sydney Airport': lines = ['W. Sydney', 'Airport']
        elif name == 'Penrith & Blue Mountains': lines = ['Penrith &', 'Blue Mtns']
        elif len(name) > 13: lines = [' '.join(words[:len(words) // 2 + (1 if len(words) % 2 else 0)]), ' '.join(words[len(words) // 2 + (1 if len(words) % 2 else 0):])]
        else: lines = [name]
        txt = ''.join(f'<tspan x="{x}" dy="{0 if k == 0 else 13}">{w.replace("&", "&amp;")}</tspan>' for k, w in enumerate(lines))
        hexes += f'''<g class="pz" data-z="{code}" tabindex="0" role="button" aria-label="{name.replace('&', 'and')}, zone {code}">
      <defs><linearGradient id="g{code}" x1="0" y1="0" x2="1" y2=".35"><stop offset="0" stop-color="{mix(base, '#ffffff', .22)}"/><stop offset=".45" stop-color="{base}"/><stop offset="1" stop-color="{mix(base, '#000000', .35)}"/></linearGradient></defs><path d="{hexpath(x, y)}" style="fill:url(#g{code})"/><text class="c" x="{x}" y="{y - 16}">{code}</text><text class="n" x="{x}" y="{y + 4 - (6 if len(lines) > 1 else 0)}">{txt}</text><text class="f" x="{x}" y="{y + 34}">{d}% funded</text></g>'''
    steps = [('1', 'Pick a zone', 'Sydney is split into 8 Dosh Zones, each a group of neighbouring postcodes, including the new Western Sydney Airport.'),
             ('2', 'Pick a build', 'Each zone has Duston Homzz builds (DH) and partner builds (DP). Each build’s capital is split into 10,000 numbered units.'),
             ('3', 'Reserve units', 'Take as few or as many units as you like. Your money is held in trust while the build fills up.'),
             ('4', 'Fully funded: it’s built', 'When all 10,000 units are taken, the build goes ahead. When it’s finished and sold, you share the profit. Not filled by the deadline? Everyone gets their money back.')]
    st = ''.join(f'<div class="pg-panel"><span class="pp-step">{n}</span><h3>{t}</h3><p>{p}</p></div>' for n, t, p in steps)
    return f'''<main class="pg pp">
  <section class="pg-head pg-w">
    <span class="pg-eyebrow">DoshProperty · homes by Duston Homzz</span>
    <h1>Own a piece of Sydney</h1>
    <p class="pg-lead">Sydney, split into Dosh Zones. Each zone, a mix of Duston Homzz and partner builds. Each build, 10,000 numbered units. Reserve units in the builds you like, and when one is fully funded it goes ahead and you share the profit when it’s sold.</p>
    <p class="pp-sample">Sample figures from the Services page. DoshProperty isn’t open yet.</p>
  </section>

  <section class="pg-w pp-how"><div class="pp-four">{st}</div></section>

  <section class="pg-w pp-explore">
    <div class="pp-mapcol">
      <div class="pp-h"><h2>Sydney zones</h2><span>Tap a zone</span></div>
      <div class="pg-panel pp-map">
        <svg viewBox="0 0 520 352" role="group" aria-label="Map of Sydney zones">
          <defs><linearGradient id="ppSea" gradientUnits="userSpaceOnUse" x1="436" y1="0" x2="520" y2="0"><stop offset="0" stop-color="#2f78c8" stop-opacity="0"/><stop offset="1" stop-color="#3a86d6" stop-opacity=".6"/></linearGradient><radialGradient id="ppBay" gradientUnits="userSpaceOnUse" cx="520" cy="352" r="236"><stop offset="0" stop-color="#3a86d6" stop-opacity=".55"/><stop offset=".55" stop-color="#2f78c8" stop-opacity=".25"/><stop offset="1" stop-color="#2f78c8" stop-opacity="0"/></radialGradient></defs>
          <rect class="sea" x="436" y="0" width="84" height="352" fill="url(#ppSea)"/><rect class="sea" x="0" y="0" width="520" height="352" fill="url(#ppBay)"/>
          <text class="sea-t" x="496" y="200" transform="rotate(90 496 200)">TASMAN SEA</text>
          <path class="harbour" d="M150 176 C 190 168, 220 184, 260 174 S 330 166, 372 176 S 440 188, 500 180"/>
          <text class="hb-t" x="402" y="204">Harbour</text>
          {hexes}
        </svg>
        <div class="pp-legend"><span>Less funded</span><i></i><span>More funded</span></div>
      </div>
    </div>
    <div class="pp-zcol">
      <div class="pp-h"><h2 id="ppZT">Zone</h2><span id="ppZC"></span></div>
      <div class="pg-panel pp-zone">
        <div class="pp-stats" id="ppStats"></div>
        <p class="pp-lab" id="ppPcT">Postcodes</p>
        <div class="pp-pcs" id="ppPcs"></div>
      </div>
    </div>
  </section>

  <section class="pg-w pp-homes">
    <div class="pp-h"><h2 id="ppHT">Builds</h2><span>DH = Duston Homzz · DP = partner developer · 10,000 units each</span></div>
    <div class="pp-cards" id="ppCards"></div>
  </section>

  <section class="pg-w pp-detail" id="ppDetail" hidden>
    <div class="pg-panel pp-dp">
      <div class="pp-dleft">
        <div class="pp-dart" id="ppDArt"></div>
        <h3 id="ppDName"></h3><p class="pp-dsub" id="ppDSub"></p>
        <div class="pp-dfacts" id="ppDFacts"></div>
      </div>
      <div class="pp-dright">
        <div class="pp-h"><h2>The unit stack</h2><span id="ppStackT"></span></div>
        <div class="pp-stack" id="ppStack" aria-label="Each square is 100 units"></div>
        <div class="pp-skey"><span><i class="t"></i>Taken</span><span><i class="y"></i>Your units</span><span><i></i>Still free</span></div>
        <div class="pp-buy" id="ppBuy">
          <div class="pp-qty"><button type="button" data-q="-10" aria-label="10 fewer units">−</button><input id="ppQ" type="number" min="1" value="50" inputmode="numeric" aria-label="Units"><button type="button" data-q="10" aria-label="10 more units">+</button></div>
          <div class="pp-quick"><button type="button" data-set="10">10</button><button type="button" data-set="50">50</button><button type="button" data-set="100">100</button><button type="button" data-set="500">500</button></div>
          <dl class="pp-sum" id="ppSum"></dl>
          <button type="button" class="pp-go" id="ppGo">Reserve units</button>
          <p class="pg-note" id="ppNote">Members only. Your money is held in trust until the build is fully funded. If it isn’t by the deadline, you get all of it back. *Projected payout at completion, from the Services figures; not a promise.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="pg-w pp-more">
    <div class="pg-panel"><span class="pp-tag">Coming soon</span><h3>DoshLot Property</h3><p>A free weekly game like DoshLot: pick the 3 zones whose asking prices rise the most, and the homes that sell above their price guide at Saturday’s auctions. Points, a leaderboard and prizes from DoshCapital.</p><a class="pp-link" href="doshlot.html">Play DoshLot now ›</a></div>
    <div class="pg-panel"><span class="pp-tag">Once a year</span><h3>The Prize Home</h3><p>Duston Homzz builds a home, and a registered charity runs the prize draw under its own licence. The charity gets its share of every ticket. {TODO('Charity partner to confirm')}</p></div>
  </section>

  <section class="pg-w pp-rules">
    <p class="pg-note"><b>Before launch.</b> Units would be offered through a registered managed investment scheme with a Product Disclosure Statement, by a holder of an Australian financial services licence. Each build would sit in its own trust, separate from DoshCapital. Profits and returns shown are projections, not promises: builds can run late, cost more or sell for less, and you can lose money. Zones and postcodes are a sample layout. Nothing here is financial advice.</p>
    <p class="pp-todo">{TODO('Scheme, licence and trustee to confirm with our lawyer')}</p>
  </section>
</main>'''

CSS = r'''
.pp, .pp * { font-variant-numeric: lining-nums; }   /* full-height numbers in Cormorant, e.g. DZ04.02 */
.pp .pg-head { margin-bottom: 28px; }
.pp h2 { margin: 0; color: #f2f5f9; font: 700 17px 'Manrope', sans-serif; letter-spacing: -.01em; }
.pp-h { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; margin: 0 0 12px; }
.pp-h span { color: #8f9aab; font: 600 12px 'Manrope', sans-serif; }
.pp-sample { margin: 12px 0 0; color: #d4a83c; font: 700 12.5px 'Manrope', sans-serif; }
.pp-four { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 44px; }
.pp-four > div { padding: 20px; }
.pp-step { display: grid; place-items: center; width: 34px; height: 34px; border-radius: 50%; background: #d4a83c; color: #1a1206; font: 800 14px 'Manrope', sans-serif; }
.pp-four h3, .pp-more h3 { margin: 14px 0 6px; color: #f2f5f9; font: 700 15px 'Manrope', sans-serif; }
.pp-four p, .pp-more p { margin: 0; color: #aab4c3; font: 400 13.5px/1.6 'Manrope', sans-serif; }

/* map + zone */
.pp-explore { display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); gap: 22px; align-items: stretch; }
.pp-mapcol, .pp-zcol { display: flex; flex-direction: column; }
.pp-map, .pp-zone { flex: 1; }
.pp-map { padding: 14px 14px 10px; }
.pp-map svg { display: block; width: 100%; height: auto; }
.pp-map .sea-t { fill: #8fb0d6; font: 700 11px 'Manrope', sans-serif; letter-spacing: .3em; text-anchor: middle; opacity: .7; }
.pp-map .harbour { fill: none; stroke: #6c8fb9; stroke-width: 5; stroke-linecap: round; stroke-linejoin: round; opacity: .8; }
.pp-map .hb-t { fill: #8fb0d6; font: 600 10px 'Manrope', sans-serif; font-style: italic; opacity: .8; }
.pz { cursor: pointer; outline: none; }
.pz path { stroke: rgba(255,255,255,.18); stroke-width: 1.5; transition: stroke .45s ease, transform .45s ease, filter .45s ease; transform-box: fill-box; transform-origin: center; }
.pz:hover path, .pz:focus-visible path { stroke: rgba(255,255,255,.6); }
.pz.on path { stroke: #ffd76a; stroke-width: 1.5; transform: scale(1.06); filter: drop-shadow(0 6px 14px rgba(0,0,0,.45)); }
.pz text { text-anchor: middle; pointer-events: none; }
.pz .c { fill: #fff; font: 800 13.5px 'Manrope', sans-serif; }
.pz .n { fill: #e9edf2; font: 600 10.5px 'Manrope', sans-serif; }
.pz .f { fill: #9ff0cc; font: 700 9.5px 'Manrope', sans-serif; }
.pp-legend { display: flex; align-items: center; justify-content: center; gap: 10px; margin-top: 6px; color: #8f9aab; font: 600 11px 'Manrope', sans-serif; }
.pp-legend i { width: 120px; height: 8px; border-radius: 4px; background: linear-gradient(90deg, #16332b, #0f8a62); }
.pp-zone { padding: 20px; }
.pp-stats { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 20px; }
.pp-stats div { padding: 12px 14px; border-radius: 8px; background: rgba(0,0,0,.2); }
.pp-stats small { display: block; color: #8f9aab; font: 700 10px 'Manrope', sans-serif; letter-spacing: .12em; text-transform: uppercase; }
.pp-stats b { display: block; margin-top: 4px; color: #f2f5f9; font: 800 18px 'Manrope', sans-serif; }
.pp-lab { margin: 0 0 10px; color: #8f9aab; font: 700 10.5px 'Manrope', sans-serif; letter-spacing: .14em; text-transform: uppercase; }
.pp-pcs { display: grid; grid-template-columns: repeat(5, 1fr); gap: 6px; }
.pp-pcs span { padding: 6px 0; border-radius: 6px; background: rgba(255,255,255,.06); color: #dfe5ee; text-align: center; font: 700 12.5px 'Manrope', sans-serif; animation: ppIn .45s ease both; }
@keyframes ppIn { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: none; } }

/* homes */
.pp-homes { margin-top: 80px; margin-bottom: 88px; }   /* double the space above the 6 build cards and below them (8 Dec) */
.pp-cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
.pp-card { display: flex; flex-direction: column; border-radius: 10px; border: 1px solid rgba(255,255,255,.14); background: linear-gradient(180deg, rgba(62,76,96,.45) 0%, rgba(86,104,128,.38) 100%); overflow: hidden; text-align: left; color: #f2f5f9; cursor: pointer; font: inherit; padding: 0; transition: border-color .5s ease, transform .5s ease; animation: ppIn .5s ease both; }
.pp-card:hover { border-color: rgba(212,168,60,.55); }
.pp-card.on { border-color: #d4a83c; }
.pp-art { position: relative; display: block; height: 180px; overflow: hidden; background: #2c3e57; }
.pp-art img, .pp-art svg { display: block; width: 100%; height: 100%; object-fit: cover; }   /* photos and pictures from the Services page */
.pp-code { position: absolute; top: 10px; left: 10px; padding: 4px 9px; border-radius: 999px; background: #000; box-shadow: 0 2px 6px rgba(0,0,0,.35); color: #ffd76a; font: 800 11.5px 'Manrope', sans-serif; letter-spacing: .04em; }
.pp-badge { position: absolute; top: 10px; right: 10px; padding: 4px 9px; border-radius: 999px; background: #2f7a55; color: #fff; font: 800 11px 'Manrope', sans-serif; }
.pp-cb { display: block; padding: 14px 16px 16px; }
.pp-cb b { display: block; font: 800 15px 'Manrope', sans-serif; }
.pp-cb small { display: block; margin-top: 2px; color: #aab4c3; font: 600 12.5px 'Manrope', sans-serif; }
.pp-cb em { display: block; margin-top: 6px; color: #8f9aab; font: 600 11.5px 'Manrope', sans-serif; font-style: normal; }
.pp-ret { display: flex; justify-content: space-between; margin-top: 16px; padding: 8px 10px; border-radius: 6px; background: rgba(95,211,154,.14); color: #9ff0cc; font: 700 12.5px 'Manrope', sans-serif; }
html.light .pp-ret { background: rgba(31,138,85,.1); color: #1f7a52; } html.light .pp-cb em { color: #5d6470; }
.pp-dfacts.six { grid-template-columns: 1fr 1fr; }
.pp-row { display: flex; justify-content: space-between; align-items: baseline; margin-top: 12px; color: #aab4c3; font: 600 12px 'Manrope', sans-serif; }
.pp-row strong { color: #f2f5f9; font: 800 14px 'Manrope', sans-serif; }
.pp-bar { display: block; height: 4px; margin-top: 8px; border-radius: 2px; background: rgba(0,0,0,.3); overflow: hidden; }
.pp-bar i { display: block; height: 100%; border-radius: 4px; background: linear-gradient(90deg, #b8862a, #ffd76a); transition: width .8s cubic-bezier(.22,.8,.3,1); }
.pp-bar.full i { background: linear-gradient(90deg, #2f7a55, #5fd39a); }

/* home detail */
.pp-detail { margin-top: 18px; scroll-margin-top: 100px; }
.pp-detail[hidden] { display: none; }
.pp-dp { display: grid; grid-template-columns: 300px minmax(0, 1fr); gap: 28px; padding: 22px; animation: ppIn .5s ease both; }
.pp-dart { position: relative; height: 200px; border-radius: 8px; overflow: hidden; background: #2c3e57; }
.pp-dart img, .pp-dart svg { position: absolute; top: 0; left: 0; width: 100%; height: 100%; object-fit: cover; display: block; }
.pp-dleft h3 { margin: 16px 0 2px; color: #f2f5f9; font: 500 28px/1.1 'Cormorant Garamond', serif; font-variant-numeric: lining-nums; font-feature-settings: 'lnum' 1; }   /* after the font shorthand, which resets it */
.pp-dsub { margin: 0 0 14px; color: #aab4c3; font: 600 13px 'Manrope', sans-serif; }
.pp-dfacts { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.pp-dfacts div { padding: 10px 12px; border-radius: 8px; background: rgba(0,0,0,.2); }
.pp-dfacts small { display: block; color: #8f9aab; font: 700 10px 'Manrope', sans-serif; letter-spacing: .1em; text-transform: uppercase; }
.pp-dfacts b { display: block; margin-top: 3px; color: #f2f5f9; font: 800 14.5px 'Manrope', sans-serif; }
.pp-stack { display: grid; grid-template-columns: repeat(20, 1fr); gap: 3px; }
.pp-stack i { display: block; height: 0; padding-top: 100%; border-radius: 3px; background: rgba(255,255,255,.08); transition: background .5s ease; }
.pp-stack i.t { background: #c9d1dc; }
.pp-stack i.y { background: #d4a83c; box-shadow: 0 0 0 1px #ffd76a inset; }
.pp-skey { display: flex; gap: 16px; margin: 10px 0 18px; color: #8f9aab; font: 600 11.5px 'Manrope', sans-serif; }
.pp-skey span { display: inline-flex; align-items: center; gap: 6px; }
.pp-skey i { width: 11px; height: 11px; border-radius: 3px; background: rgba(255,255,255,.08); }
.pp-skey i.t { background: #c9d1dc; } .pp-skey i.y { background: #d4a83c; }
.pp-buy { display: grid; grid-template-columns: auto 1fr; gap: 12px 16px; align-items: center; }
.pp-qty { display: flex; align-items: center; border: 1px solid rgba(255,255,255,.2); border-radius: 6px; overflow: hidden; }
.pp-qty button { width: 40px; height: 42px; border: 0; background: rgba(255,255,255,.06); color: #f2f5f9; font: 600 20px 'Manrope', sans-serif; cursor: pointer; transition: background .4s ease; }
.pp-qty button:hover { background: rgba(255,255,255,.12); }
.pp-qty input { width: 84px; height: 42px; border: 0; background: none; color: #f2f5f9; text-align: center; font: 800 16px 'Manrope', sans-serif; -moz-appearance: textfield; outline: none; }
.pp-qty input::-webkit-outer-spin-button, .pp-qty input::-webkit-inner-spin-button { -webkit-appearance: none; margin: 0; }
.pp-quick { display: flex; gap: 6px; flex-wrap: wrap; }
.pp-quick button { height: 32px; padding: 0 12px; border-radius: 999px; border: 1px solid rgba(255,255,255,.18); background: none; color: #dfe5ee; font: 700 12.5px 'Manrope', sans-serif; cursor: pointer; transition: background .4s ease, border-color .4s ease; }
.pp-quick button:hover { border-color: #d4a83c; background: rgba(212,168,60,.1); }
.pp-sum { grid-column: 1 / -1; display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin: 0; }
.pp-sum div { padding: 10px 12px; border-radius: 8px; background: rgba(0,0,0,.2); }
.pp-sum dt { color: #8f9aab; font: 700 10px 'Manrope', sans-serif; letter-spacing: .1em; text-transform: uppercase; }
.pp-sum dd { margin: 3px 0 0; color: #f2f5f9; font: 800 15px 'Manrope', sans-serif; }
.pp-go { grid-column: 1 / -1; height: 48px; border: 0; border-radius: 6px; background: #d4a83c; color: #1a1206; font: 800 15px 'Manrope', sans-serif; cursor: pointer; transition: background .5s ease, color .5s ease; }
.pp-go:hover { background: #e0b64a; }
.pp-go:disabled { background: rgba(255,255,255,.1); color: #8f9aab; cursor: default; }
.pp-go.done { background: #2f7a55; color: #fff; }
.pp-buy .pg-note { grid-column: 1 / -1; margin: 0; }

/* more + rules */

.pg .pp-rules .pg-note { max-width: none; font-size: 13.8px; line-height: 1.7; }   /* slightly larger, 3 lines on desktop */
.pp-todo { margin: 8px 0 0; }
.pp-more { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 88px; }   /* double the space below the units panel (8 Dec) */
.pp-more > div { padding: 22px; }
.pp-tag { display: inline-block; padding: 4px 10px; border-radius: 999px; background: rgba(212,168,60,.16); color: #e8c46a; font: 800 10.5px 'Manrope', sans-serif; letter-spacing: .1em; text-transform: uppercase; }
.pp-link { display: inline-block; margin-top: 12px; color: #ffd76a; font: 700 13px 'Manrope', sans-serif; text-decoration: none; }
.pp-rules { margin-top: 28px; }
.pp-rules .pg-note { max-width: 860px; line-height: 1.7; }
.pp-rules b { color: #dfe5ee; }
.pp-toast { position: fixed; left: 50%; bottom: 28px; z-index: 9999; transform: translate(-50%, 20px); padding: 12px 18px; border-radius: 8px; background: #fff; color: #0f1724; font: 700 14px 'Manrope', sans-serif; box-shadow: 0 10px 30px rgba(0,0,0,.35); opacity: 0; pointer-events: none; transition: opacity .45s ease, transform .45s ease; }
.pp-toast.on { opacity: 1; transform: translate(-50%, 0); }

/* light */
html.light .pp h2, html.light .pp-four h3, html.light .pp-more h3, html.light .pp-stats b, html.light .pp-card, html.light .pp-row strong, html.light .pp-dleft h3, html.light .pp-dfacts b, html.light .pp-sum dd, html.light .pp-qty input, html.light .pp-qty button, html.light .pp-rules b { color: #15191f; }
html.light .pp-four p, html.light .pp-more p, html.light .pp-cb small, html.light .pp-row, html.light .pp-dsub { color: #4a515c; }
html.light .pp-h span, html.light .pp-stats small, html.light .pp-lab, html.light .pp-dfacts small, html.light .pp-sum dt, html.light .pp-skey, html.light .pp-legend { color: #5d6470; }
html.light .pp-sample, html.light .pp-link { color: #9a7220; }
html.light .pp-stats div, html.light .pp-dfacts div, html.light .pp-sum div { background: #f6f4ef; }
html.light .pp-pcs span { background: #f1efea; color: #2b3038; }
html.light .pp-card { background: #fff; border-color: #ece8df; }
html.light .pp-card:hover { border-color: rgba(176,130,30,.55); } html.light .pp-card.on { border-color: #b8862a; }
html.light .pp-bar { background: #ece8df; }
html.light .pp-stack i, html.light .pp-skey i { background: #ece8df; }
html.light .pp-stack i.t, html.light .pp-skey i.t { background: #9aa6b6; }
html.light .pp-stack i.y, html.light .pp-skey i.y { background: #d4a83c; }
html.light .pp-qty { border-color: #d4cfc4; } html.light .pp-qty button { background: #f6f4ef; } html.light .pp-qty button:hover { background: #ece8df; }
html.light .pp-quick button { border-color: #d4cfc4; color: #2b3038; }
html.light .pp-go:disabled { background: #efece6; color: #8a909a; }
html.light .pp-tag { color: #8a6414; }
html.light .pp-map .harbour { stroke: #8fb0d6; } html.light .pp-map .sea-t, html.light .pp-map .hb-t { fill: #4f6684; }
html.light .pz path { stroke: rgba(255,255,255,.35); }

html.light .pz:hover path { stroke: rgba(15,138,98,.8); } html.light .pz.on path { stroke: #b8862a; }

html.light .pp-toast { background: #15191f; color: #fff; }

/* phone */
@media (max-width: 760px) {
  .pp-four { grid-template-columns: 1fr 1fr; gap: 10px; }
  .pp-four > div { padding: 16px; }
  .pp-explore { grid-template-columns: 1fr; gap: 26px; }
  .pp-map { padding: 8px 6px 10px; }
  .pp-pcs { grid-template-columns: repeat(4, 1fr); }
  .pp-cards { grid-template-columns: 1fr; }
  .pp-dp { grid-template-columns: 1fr; padding: 16px; gap: 20px; }
  .pp-buy { grid-template-columns: 1fr; }
  .pp-sum { grid-template-columns: 1fr 1fr; }
  .pp-more { grid-template-columns: 1fr; }
}'''

# simple drawings per build type; {body} and {roof} change per build
GROUND = '<path d="M8 108h184" stroke="rgba(255,255,255,.25)" stroke-width="2"/>'
WIN = lambda x, y: f'<rect x="{x}" y="{y}" width="16" height="14" rx="2" fill="#ffe9a8" opacity=".9"/>'
ART = {
    'house': '<svg viewBox="0 0 200 110" aria-hidden="true">' + GROUND + '<path d="M30 58 L100 14 L170 58" fill="{roof}"/><rect x="40" y="56" width="120" height="52" fill="{body}"/>' + WIN(58, 70) + WIN(126, 70) + '<rect x="90" y="76" width="20" height="32" rx="2" fill="#3a2a1a"/><rect x="132" y="24" width="12" height="24" fill="{roof}"/></svg>',
    'duplex': '<svg viewBox="0 0 200 110" aria-hidden="true">' + GROUND + '<path d="M14 60 L60 22 L100 52 L140 22 L186 60" fill="{roof}"/><rect x="22" y="56" width="156" height="52" fill="{body}"/><path d="M100 56v52" stroke="{roof}" stroke-width="3"/>' + WIN(34, 70) + WIN(146, 70) + '<rect x="70" y="78" width="18" height="30" rx="2" fill="#3a2a1a"/><rect x="112" y="78" width="18" height="30" rx="2" fill="#3a2a1a"/></svg>',
    'town': '<svg viewBox="0 0 200 110" aria-hidden="true">' + GROUND + ''.join(f'<path d="M{x} 40 L{x + 25} 18 L{x + 50} 40" fill="{{roof}}"/><rect x="{x + 4}" y="38" width="42" height="70" fill="{{body}}"/>' + WIN(x + 17, 50) + WIN(x + 17, 72) for x in (25, 75, 125)) + '</svg>',
    'apt': '<svg viewBox="0 0 200 110" aria-hidden="true">' + GROUND + '<rect x="50" y="14" width="100" height="94" fill="{body}"/><rect x="46" y="10" width="108" height="8" fill="{roof}"/>' + ''.join(WIN(x, y) for x in (62, 92, 122) for y in (26, 48, 70)) + '<rect x="90" y="88" width="20" height="20" rx="2" fill="#3a2a1a"/></svg>',
    'land': '<svg viewBox="0 0 200 110" aria-hidden="true">' + GROUND + '<path d="M10 108 L60 70 L130 70 L190 108Z" fill="{roof}" opacity=".55"/><path d="M60 70 L50 108 M95 70 L95 108 M130 70 L140 108" stroke="{body}" stroke-width="2" stroke-dasharray="4 4"/><path d="M150 40 v30" stroke="{body}" stroke-width="3"/><path d="M150 40 l20 6 -20 6z" fill="#ffd76a"/></svg>',
}

JS = r'''
(function () {
  const $ = id => document.getElementById(id);
  const ZONES = __ZONES__, HOMES = __HOMES__, UNITS = 10000, ART = __ART__;
  const COLS = [['#e9dcc4', '#7a4a32'], ['#dfe7ef', '#3f5872'], ['#efe3d2', '#5a4632'], ['#e3ebe4', '#3c5a48'], ['#f0e6d8', '#6b3c2c'], ['#e6e3ef', '#4a4566']];
  const money = v => '$' + Math.round(v).toLocaleString('en-AU');
  const m$ = v => '$' + v.toFixed(1) + 'm';
  const isMember = () => { try { return !!window.DOSH_MEMBER || !!sessionStorage.getItem('dosh-member') || /[?&]member\b/.test(location.search); } catch (e) { return !!window.DOSH_MEMBER; } };
  let zone = 'DZ01', home = null, mine = {};
  try { mine = JSON.parse(sessionStorage.getItem('doshproperty-units') || '{}') || {}; } catch (e) {}
  const kind = h => ({ DH02: 'duplex', DH03: 'town', DH04: 'apt', DP11: 'apt', DH05: 'land', DP07: 'land' })[h.code.slice(0, 4)] || 'house';
  /* the same photos and pictures as the Services page (pr_propertyImageSvg is copied from services.html) */
  const CATS = ['DH01', 'DH02', 'DH03', 'DH04', 'DH05', 'DH06', 'DP07', 'DP08', 'DP09', 'DP10', 'DP11', 'DP12'];
  const art = h => pr_propertyImageSvg(CATS.indexOf(h.code.slice(0, 4)), parseInt(h.code.split('.')[1], 10) - 1).replace('<svg ', '<svg preserveAspectRatio="xMidYMid slice" ');
  const taken = h => Math.round(h.pct / 100 * UNITS);
  const unit = h => h.capital * 1e6 / UNITS;

  function showZone(code, scroll) { zone = code; const z = ZONES.find(x => x.code === code);
    document.querySelectorAll('.pz').forEach(g => g.classList.toggle('on', g.dataset.z === code));
    $('ppZT').textContent = z.name; $('ppZC').textContent = 'Dosh Zone ' + code;
    const hs = HOMES.filter(h => h.zone === code), avg = Math.round(hs.reduce((a, h) => a + h.pct, 0) / hs.length);
    const cap = hs.reduce((a, h) => a + h.capital, 0), tr = hs.reduce((a, h) => a + h.target, 0) / hs.length;
    $('ppStats').innerHTML = `<div><small>Builds in this zone</small><b>${hs.length}</b></div><div><small>Capital being raised</small><b>${m$(cap)}</b></div>
      <div><small>Average target return</small><b>${tr.toFixed(0)}%</b></div><div><small>Average funded</small><b>${avg}%</b></div>`;
    $('ppPcT').textContent = `The ${z.pcs.split(' ').length} postcodes`;
    $('ppPcs').innerHTML = z.pcs.split(' ').map((p, i) => `<span style="animation-delay:${i * 18}ms">${p}</span>`).join('');
    $('ppHT').textContent = `Builds in ${z.name}`;
    $('ppCards').innerHTML = hs.map((h, k) => { const full = h.pct >= 100;
      return `<div class="pp-card${home === h.code ? ' on' : ''}" data-h="${h.code}" role="button" tabindex="0" aria-label="${h.code} ${h.name}" style="animation-delay:${k * 60}ms">
        <span class="pp-art">${art(h, HOMES.indexOf(h))}<span class="pp-code">${h.code}</span>${full ? '<span class="pp-badge">Fully funded</span>' : ''}</span>
        <span class="pp-cb"><b>${h.name}</b><small>${h.type} · ${h.suburb} ${h.pc}</small><em>${h.dev}</em>
          <span class="pp-row"><span>Capital ${m$(h.capital)}</span><strong>${money(unit(h))} / unit</strong></span>
          <span class="pp-bar${full ? ' full' : ''}"><i style="width:${h.pct}%"></i></span>
          <span class="pp-row"><span>${h.pct}% funded</span><span>${full ? 'Building now' : h.days + ' days left'}</span></span>
          <span class="pp-ret"><span>Target ${h.target.toFixed(0)}% · ${h.months} months</span><span>$1,000 → ${money(h.example)}</span></span></span></div>`; }).join('');
    if (home && HOMES.find(x => x.code === home).zone !== code) { home = null; $('ppDetail').hidden = true; }
    if (scroll) $('ppHT').scrollIntoView({ behavior: 'smooth', block: 'start' }); }

  function showHome(code) { home = code; const h = HOMES.find(x => x.code === code), k = HOMES.indexOf(h), full = h.pct >= 100;
    document.querySelectorAll('.pp-card').forEach(c => c.classList.toggle('on', c.dataset.h === code));
    $('ppDArt').innerHTML = art(h, k); $('ppDName').textContent = `${h.code} · ${h.name}`;
    $('ppDSub').textContent = `${h.type} · ${h.suburb} ${h.pc} · ${h.dev}`;
    $('ppDFacts').innerHTML = `<div><small>Projected sales</small><b>${m$(h.sales)}</b></div><div><small>Costs</small><b>${m$(h.costs)}</b></div>
      <div><small>Projected profit</small><b>${m$(h.profit)}</b></div><div><small>Return on development</small><b>${h.rodev.toFixed(1)}%</b></div>
      <div><small>Capital from members</small><b>${m$(h.capital)}</b></div><div><small>Target return</small><b>${h.target.toFixed(0)}%</b></div>
      <div><small>Build time</small><b>${h.months} months</b></div><div><small>${full ? 'Status' : 'Closes in'}</small><b>${full ? 'Building' : h.days + ' days'}</b></div>`;
    $('ppBuy').hidden = full; $('ppDetail').hidden = false; stack(); sum();
    requestAnimationFrame(() => glide($('ppDetail'), 70)); }   /* stop lower: the build cards end just under the header, so the units panel has space above it */
  /* a slow, eased scroll (about 1.2 seconds) instead of the browser's quick one */
  function glide(el, up) { const nav = document.querySelector('.nav'), y0 = scrollY, y1 = Math.max(0, el.getBoundingClientRect().top + scrollY - (nav ? nav.offsetHeight : 0) - 16 - (up || 0)), d = y1 - y0, T = 1200, t0 = performance.now();
    const h = document.documentElement, sb = h.style.scrollBehavior; h.style.scrollBehavior = 'auto';
    const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
    (function step(now) { const t = Math.min(1, (now - t0) / T); scrollTo(0, y0 + d * ease(t)); if (t < 1) requestAnimationFrame(step); else h.style.scrollBehavior = sb; })(t0); }

  function q() { const h = HOMES.find(x => x.code === home); const left = UNITS - taken(h) - (mine[home] || 0); let v = Math.round(+$('ppQ').value || 0); v = Math.max(1, Math.min(v, Math.max(1, left))); return v; }
  function stack() { const h = HOMES.find(x => x.code === home), t = taken(h), y = mine[home] || 0;
    const cells = 200, per = UNITS / cells; let html = '';
    for (let i = 0; i < cells; i++) { const start = i * per; html += `<i class="${start < t ? 't' : start < t + y ? 'y' : ''}" title="Units ${(start + 1).toLocaleString()}–${(start + per).toLocaleString()}"></i>`; }
    $('ppStack').innerHTML = html;
    $('ppStackT').textContent = h.pct >= 100 ? 'All 10,000 units taken' : `Units 1–${(t + y).toLocaleString()} taken · next is #${(t + y + 1).toLocaleString()} · each square is 50 units`; }
  function sum() { const h = HOMES.find(x => x.code === home); if (!h || h.pct >= 100) return; const n = q(), t = taken(h) + (mine[home] || 0), cost = n * unit(h);
    $('ppQ').value = n;
    $('ppSum').innerHTML = `<div><dt>Your units</dt><dd>#${(t + 1).toLocaleString()}–#${(t + n).toLocaleString()}</dd></div><div><dt>Cost</dt><dd>${money(cost)}</dd></div>
      <div><dt>Your share</dt><dd>${(n / UNITS * 100).toFixed(2)}%</dd></div><div><dt>Projected payout*</dt><dd>${money(cost * h.example / 1000)}</dd></div>`;
    $('ppGo').textContent = `Reserve ${n.toLocaleString()} unit${n > 1 ? 's' : ''} · ${money(cost)}`; $('ppGo').classList.remove('done'); $('ppGo').disabled = false; }

  document.querySelectorAll('.pz').forEach(g => { g.addEventListener('click', () => showZone(g.dataset.z, false));
    g.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); showZone(g.dataset.z, false); } }); });
  $('ppCards').addEventListener('click', e => { const c = e.target.closest('[data-h]'); if (c) showHome(c.dataset.h); });
  $('ppCards').addEventListener('keydown', e => { const c = e.target.closest('[data-h]'); if (c && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); showHome(c.dataset.h); } });
  document.querySelectorAll('[data-q]').forEach(b => b.addEventListener('click', () => { $('ppQ').value = Math.max(1, q() + +b.dataset.q); sum(); }));
  document.querySelectorAll('[data-set]').forEach(b => b.addEventListener('click', () => { $('ppQ').value = b.dataset.set; sum(); }));
  $('ppQ').addEventListener('change', sum); $('ppQ').addEventListener('input', () => { if ($('ppQ').value) sum(); });
  $('ppGo').addEventListener('click', () => { const n = q();
    if (!isMember()) { toast('Members only: log in to reserve units.'); setTimeout(() => { location.href = 'dashboard-app.html'; }, 1500); return; }
    /* on to the checkout; after paying, the server holds the money in trust and gives the member their unit numbers */
    const h = HOMES.find(x => x.code === home);
    location.href = 'checkout.html?build=' + encodeURIComponent(h.code) + '&units=' + n + '&amount=' + Math.round(n * unit(h) * 100) / 100 + '&name=' + encodeURIComponent(h.name); });

  let tt; function toast(m) { let el = $('ppToast'); if (!el) { el = document.createElement('div'); el.id = 'ppToast'; el.className = 'pp-toast'; el.setAttribute('role', 'status'); document.body.appendChild(el); }
    el.textContent = m; el.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => el.classList.remove('on'), 2800); }
  showZone(zone, false);
  const want = new URLSearchParams(location.search).get('build');
  if (want) { const h = HOMES.find(x => x.code === want.toUpperCase());
    if (h) { showZone(h.zone, false); setTimeout(() => { showHome(h.code); const a = parseFloat(new URLSearchParams(location.search).get('amount'));
      if (a > 0) { $('ppQ').value = Math.max(1, Math.floor(a / unit(h))); sum(); } }, 400); }
    else toast(want.toUpperCase() + ' is planned for another city. Here are the Sydney builds.'); }
})();
'''

def build(dest=None):
    t = (SITE / 'doshcoin.html').read_text()
    t = re.sub(r'<title>.*?</title>', '<title>DoshProperty — Dosh Capital</title>', t, count=1)
    t = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="DoshProperty: own a piece of Sydney builds. Dosh Zones of 20 postcodes, each build split into 10,000 units.">', t, count=1)
    a, b = t.index('<main>'), t.index('</main>') + len('</main>')
    old = t[a:b]; k2 = old.index('<div id="signinOverlay"')
    t = t[:a] + main().replace('</main>', old[k2:-len('</main>')] + '</main>') + t[b:]
    zones = [{'code': c, 'name': n, 'pcs': p} for c, n, _, p, _ in ZONES]
    js = JS.replace('__ZONES__', json.dumps(zones)).replace('__HOMES__', json.dumps(PROJECTS)).replace('__ART__', json.dumps(ART))
    k = t.rindex('</body>')
    svc = (SITE / 'services.html').read_text()
    i = svc.index('const dustonHomzzPhotos = ['); j = svc.index('];', i) + 2
    g = re.search(r'const gradients\s*=\s*\[.*?\];', svc, re.S).group(0)
    f0 = svc.index('function pr_propertyImageSvg'); d = 0
    for n in range(svc.index('{', f0), len(svc)):
        d += {'{': 1, '}': -1}.get(svc[n], 0)
        if d == 0: break
    imgs = svc[i:j] + '\n' + g + '\n' + svc[f0:n + 1] + '\n'
    t = t[:k] + f'<style>{BASE_CSS}{CSS}</style>\n<script>{imgs}</script>\n<script>{js}</script>\n' + t[k:]
    out = pathlib.Path(dest) if dest else SITE / 'doshproperty.html'
    out.write_text(t); print('wrote', out, len(t))

build(sys.argv[1] if len(sys.argv) > 1 else None)
