"""Build site/contact.html from the doshcoin.html template (new header, side menu, sign-in pop-up and footer kept; <main> replaced).
29 Nov: black page, Cormorant Garamond heading like Privacy & Legal, everything on desktop the width of the footer (1240px).
?topic=complaint (DoshTube "Report this video") opens the form on "A complaint"."""
import pathlib, re, sys

SITE = pathlib.Path('/home/claude/dosh-capital/site')
OUT = SITE / 'contact.html'
HERE = pathlib.Path(__file__).parent
IC = open(HERE / 'icons.txt').read().split('\n@@\n')
TODO = lambda t: f'<span class="todo" title="To be confirmed before launch">{t}</span>'

MAIN = f'''<main class="ct">
  <section class="ct-head ct-w">
    <span class="ct-eyebrow">Contact</span>
    <h1>Talk to the Dosh team.</h1>
    <p class="ct-lead">Questions about pools, memberships or your account? Send us a message and we’ll get back to you.</p>
  </section>
  <section class="ct-grid ct-w">
    <div class="ct-panel">
      <form class="ct-form" id="cForm" novalidate>
        <div class="ct-two"><div class="ct-fld"><label for="cN">Name</label><input id="cN" required autocomplete="name"></div>
        <div class="ct-fld"><label for="cE">Email</label><input id="cE" type="email" required autocomplete="email"></div></div>
        <div class="ct-fld"><label for="cT">Topic</label><select id="cT"><option>General question</option><option>Pools &amp; investing</option><option>Memberships &amp; billing</option><option>My account</option><option>Referrals</option><option>A complaint</option></select></div>
        <div class="ct-fld"><label for="cM">Message</label><textarea id="cM" required></textarea></div>
        <button class="ct-send" type="submit" id="cGo" disabled>Send message</button>
      </form>
      <div class="ct-done"><b>Thanks — message received.</b><p>We’ll reply to your email within {TODO('reply time, e.g. 1 business day')}.</p></div>
    </div>
    <div class="ct-info">
      <div class="ct-panel ct-line"><span class="ct-tile">{IC[0]}</span><div><b>Office</b><span>107 Badajoz Road, North Ryde,<br>NSW - 2113, Australia.</span></div></div>
      <div class="ct-panel ct-line"><span class="ct-tile">{IC[1]}</span><div><b>Phone</b><span>{TODO('Correct phone number')}</span></div></div>
      <div class="ct-panel ct-line"><span class="ct-tile">{IC[2]}</span><div><b>Email</b><span>{TODO('Support email address')}</span></div></div>
      <div class="ct-panel ct-line"><span class="ct-tile">{IC[3]}</span><div><b>Members</b><span class="ct-one">Log in to your <a href="dashboard-app.html">dashboard</a> for account help.</span></div></div>
    </div>
  </section>
</main>'''

CSS = r'''
/* ── Contact page ── */
.ct { padding: 70px 0 90px; }
.ct-w { width: min(992px, 100% - 48px); margin: 0 auto; }   /* form and content 80% of the footer width (1240px) */
@media (min-width: 761px) { .nav .wrap.navgrid { width: min(1240px, 100% - 48px) !important; } }   /* desktop: header the same width as the footer */
.ct-eyebrow { display: inline-flex; align-items: center; gap: 8px; color: #8ec5ff; font: 700 11.5px 'Manrope', sans-serif; letter-spacing: .2em; text-transform: uppercase; }
.ct-eyebrow::before { content: ''; width: 6px; height: 6px; border-radius: 50%; background: currentColor; }
.ct h1 { margin: 14px 0 12px; font: 500 clamp(36px, 4.2vw, 56px)/1.08 'Cormorant Garamond', 'Times New Roman', serif; letter-spacing: 0; color: #f2f5f9; }
.ct-lead { max-width: 680px; margin: 0; color: #aab4c3; font: 400 17px/1.75 'Manrope', sans-serif; }
.ct-grid { display: grid; grid-template-columns: 1.3fr 1fr; gap: 18px; align-items: stretch; margin-top: 44px; }   /* form and the 4 cards end at the same height */
.ct-panel { border-radius: 10px; background: linear-gradient(180deg, rgba(62,76,96,.45) 0%, rgba(86,104,128,.38) 100%); border: 1px solid rgba(255,255,255,.14); box-shadow: inset 0 1px 0 rgba(255,255,255,.08); }   /* the earlier slate-blue panels */
.ct-grid > .ct-panel { padding: 26px; }
@media (min-width: 761px) { .ct-grid > .ct-panel { display: flex; flex-direction: column; } .ct-form { flex: 1; display: flex; flex-direction: column; } .ct-form .ct-fld:last-of-type { flex: 1; } .ct-form .ct-fld:last-of-type textarea { flex: 1; min-height: 130px; } }   /* the message box grows so Send sits on the bottom line */
.ct-two { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.ct-fld { display: flex; flex-direction: column; gap: 8px; margin-bottom: 16px; }
.ct-fld label { color: #8f9aab; font: 700 11px 'Manrope', sans-serif; letter-spacing: .14em; text-transform: uppercase; }
.ct-fld input, .ct-fld select, .ct-fld textarea { width: 100%; box-sizing: border-box; height: 46px; padding: 0 14px; border-radius: 6px; border: 1px solid rgba(255,255,255,.14); background-color: rgba(0,0,0,.18); color: #f2f5f9; font: 600 15px 'Manrope', sans-serif; outline: none; transition: border-color .4s ease; }
.ct-fld textarea { height: 130px; padding: 12px 14px; resize: vertical; line-height: 1.5; }
.ct-fld input:focus, .ct-fld select:focus, .ct-fld textarea:focus { border-color: #8ec5ff; box-shadow: 0 0 0 3px rgba(142,197,255,.18); }
.ct-send { width: 100%; height: 46px; border: 0; border-radius: 6px; background: #fff; color: #0f1724; font: 700 15px 'Manrope', sans-serif; cursor: pointer; transition: opacity .4s ease, background .4s ease; }
.ct-send:disabled { opacity: .45; cursor: default; }
.ct-done { display: none; }
.ct-form.sent { display: none; } .ct-form.sent + .ct-done { display: block; }
.ct-done b { display: block; color: #f2f5f9; font: 700 18px 'Manrope', sans-serif; margin-bottom: 6px; }
.ct-done p { margin: 0; color: #aab4c3; font: 400 15px/1.6 'Manrope', sans-serif; }
.ct-info { display: grid; grid-template-rows: repeat(4, 1fr); gap: 14px; }
.ct-one { white-space: nowrap; }
.ct-line { display: flex; align-items: center; gap: 16px; padding: 22px 24px; }
.ct-tile { flex: none; display: grid; place-items: center; width: 40px; height: 40px; border-radius: 6px; background: #1c2839; color: #f2f5f9; }
.ct-tile svg { width: 20px; height: 20px; }
.ct-tile svg, .ct-tile svg * { stroke: currentColor; }
.ct-fld select { -webkit-appearance: none; appearance: none; padding-right: 40px; background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%23aab4c3' stroke-width='2.4' stroke-linecap='round'%3E%3Cpath d='M6 9l6 6 6-6'/%3E%3C/svg%3E"); background-repeat: no-repeat; background-position: right 16px center; }
.ct-line b { display: block; color: #f2f5f9; font: 700 15px 'Manrope', sans-serif; }
.ct-line span:not(.ct-tile):not(.todo) { color: #aab4c3; font: 400 14px/1.6 'Manrope', sans-serif; }
.ct-line a { color: inherit; text-decoration: underline; }
html.light .ct h1, html.light .ct-line b, html.light .ct-done b { color: #15191f; }
html.light .ct-eyebrow { color: #2f7a55; }
html.light .ct-lead, html.light .ct-line span:not(.ct-tile):not(.todo), html.light .ct-done p { color: #4a515c; }
html.light .ct-panel { background: #fff; border-color: #ece8df; box-shadow: 0 1px 2px rgba(0,0,0,.03); }
html.light .ct-fld label { color: #5d6470; }
html.light .ct-fld input, html.light .ct-fld select, html.light .ct-fld textarea { background-color: #fff; border-color: #ddd8ce; color: #15191f; }
html.light .ct-fld input:focus, html.light .ct-fld select:focus, html.light .ct-fld textarea:focus { border-color: #2a9d8f; box-shadow: 0 0 0 3px rgba(42,157,143,.15); }
html.light .ct-send { background: #15191f; color: #fff; }
html.light .ct-tile { background: #eceef2; color: #15191f; }
@media (max-width: 760px) {
  .ct { padding: 40px 0 60px; }
  .ct-grid { grid-template-columns: 1fr; margin-top: 30px; }
  .ct-info { grid-template-rows: none; }
  .ct-one { white-space: normal; }
  .ct-two { grid-template-columns: 1fr; gap: 0; }
  .ct-grid > .ct-panel { padding: 20px; }
}

/* dark mode: the home page hero navy and soft blue glow on the contact form (6 Dec) */
.ct-panel { background: radial-gradient(60% 80% at 80% 10%, rgba(110,160,220,.14), transparent 70%), #0f1724; border-color: rgba(255,255,255,.12); }
html.light .ct-panel { background: #fff; }
'''

JS = r'''
(function () { const $ = id => document.getElementById(id), f = $('cForm'), go = $('cGo');
  if (/[?&]topic=complaint\b/.test(location.search)) { const o = [...$('cT').options].find(o => /complaint/i.test(o.text)); if (o) o.selected = true; }
  const ok = () => $('cN').value.trim() && /^\S+@\S+\.\S+$/.test($('cE').value) && $('cM').value.trim();
  f.addEventListener('input', () => go.disabled = !ok());
  /* front end only — the developer connects this to email / CRM */
  f.addEventListener('submit', e => { e.preventDefault(); if (ok()) f.classList.add('sent'); });
})();
'''

def build(dest):
    t = (SITE / 'doshcoin.html').read_text()
    t = re.sub(r'<title>.*?</title>', '<title>Contact — Dosh Capital</title>', t, count=1)
    t = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="Talk to the Dosh team: questions about pools, memberships, your account, or a complaint.">', t, count=1)
    a, b = t.index('<main>'), t.index('</main>') + len('</main>')
    old = t[a:b]; k2 = old.index('<div id="signinOverlay"')
    main = MAIN.replace('</main>', old[k2:-len('</main>')] + '</main>')   # keep the template's sign-in pop-up
    t = t[:a] + main + t[b:]
    k = t.rindex('</body>')
    t = t[:k] + f'<style>{CSS}</style>\n<script>{JS}</script>\n' + t[k:]
    pathlib.Path(dest).write_text(t)
    print('wrote', dest, len(t))

build(sys.argv[1] if len(sys.argv) > 1 else OUT)
