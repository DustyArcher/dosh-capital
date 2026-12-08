"""Build faq.html, referrals.html and signup.html in the Contact page format (29 Nov):
doshcoin.html template (new header, side menu, sign-in pop-up, footer), black page, Cormorant Garamond heading,
Manrope text, slate panels, content 992px wide on desktop (80% of the footer width), small corner radius.
Wording copied from the old pages unchanged.   Usage: python3 build.py [faq|referrals|signup ...]"""
import pathlib, re, sys

SITE = pathlib.Path('/home/claude/dosh-capital/site')
HERE = pathlib.Path(__file__).parent
TODO = lambda t: f'<span class="todo" title="To be confirmed before launch">{t}</span>'
RSV = open(HERE / 'ref-svgs.txt').read().split('\n@@\n')
TICK = '<svg viewBox="0 0 12 12" width="12" height="12"><path d="M2.5 6.3l2.3 2.3 4.7-5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CHEV = '<svg class="pg-chev" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 9l6 6 6-6"/></svg>'

def head(eyebrow, h1, lead):
    return f'''<section class="pg-head pg-w">
    <span class="pg-eyebrow">{eyebrow}</span>
    <h1>{h1}</h1>
    <p class="pg-lead">{lead}</p>
  </section>'''

# ───────────────────────── FAQ ─────────────────────────
FAQ = [
 ('start', 'Getting started', [
  ('What is Dosh Capital?', 'Dosh Capital lets members invest together in pools run by automated trading bots, and build their own portfolio of ETF combos, market ETFs and property — all followed from one member dashboard.'),
  ('How much do I need to start?', 'Membership starts free. Pools start from $250, with amounts of $500, $1,000, $2,000 and $5,000 also available.'),
  ('How do I open an account?', 'Choose a membership, then create your account with your name, email and a password. We’ll then ask you to verify your identity before you can fund your account.'),
  ('Can I use Dosh on my phone?', 'Yes. The member dashboard works on phones, tablets and computers, in light or dark mode.')]),
 ('invest', 'Pools &amp; investing', [
  ('What is a Dosh Pool?', 'A pool is a group of members investing together, run by automated trading bots. Each pool has a code, such as D000 or D100. You can join an open pool or, on Silver and Gold, create your own.'),
  ('What are D0 and D1 Combos?', 'Combos are Growth Packs of four assets each. D1 Combos are actively traded; D0 Combos are a pre-made combination chosen for you.'),
  ('What is Dosh Change?', 'Dosh Change rounds up everyday spending and sets the spare change aside. When it reaches $10, it is invested into your portfolio automatically. You can switch it on or off at any time.'),
  ('How do I withdraw money?', f'From the Wallet page in your dashboard, choose the account to withdraw from and the amount. Money goes to your Dosh Wallet or your linked card. Processing times: {TODO("to confirm")}'),
  ('Are returns guaranteed?', 'No. All investing involves risk, and you could get back less than you put in. Past performance is not a reliable indicator of future performance.')]),
 ('plans', 'Memberships &amp; billing', [
  ('Which plan should I pick?', 'Basic is free and lets you join a pool. Bronze adds networking and DoshCoin. Silver lets you create your own pool and add the D0 and D1 Combos. Gold includes everything, including Markets and Property. <a href="memberships.html">Compare plans</a>.'),
  ('Can I change or cancel my plan?', 'Yes — there is no lock-in. You can upgrade, downgrade or cancel from your dashboard.'),
  ('What happens after my free month?', TODO('Confirm whether Basic moves to Bronze ($9.95/month) after one month, and how members are told before they are charged'))]),
 ('refer', 'Referrals', [
  ('How do referrals work?', 'Share your link. Friends who join get their first month free, and you earn 5% of their membership subscription. <a href="referrals.html">See the calculator</a>.'),
  ('Where do I see my rewards?', 'In the Referrals section of your dashboard: signups, successful referrals, credits earned and total rewards.')]),
 ('safety', 'Safety &amp; regulation', [
  ('Is Dosh Capital licensed?', TODO('AFSL number, or Authorised Representative number and licensee — supplied by compliance adviser')),
  ('How is my identity and data protected?', f'ID is collected only to verify who you are, as required for financial services, and is stored securely. See our <a href="privacy-legal.html#legal-privacy-policy">privacy policy</a>. {TODO("Storage and verification provider details")}'),
  ('How do I make a complaint?', 'Contact us first and we’ll try to resolve it. If you’re not satisfied, see <a href="privacy-legal.html#legal-contracts-requests">our complaints process</a>.')]),
]
def faq_main():
    nav = ''.join(f'<a href="#{k}">{t}</a>' for k, t, _ in FAQ)
    groups = ''.join(f'''<div class="pg-faqg" id="{k}"><h2>{t}</h2><div class="pg-panel pg-qs">{"".join(f'<details class="pg-q"><summary>{q}{CHEV}</summary><div class="pg-a"><p>{a}</p></div></details>' for q, a in qa)}</div></div>''' for k, t, qa in FAQ)
    return f'''<main class="pg">
  {head('FAQ', 'Questions, answered.', 'Can’t find what you need? <a href="contact.html">Get in touch</a> and we’ll help.')}
  <section class="pg-w pg-faq"><nav class="pg-faqnav" aria-label="FAQ topics">{nav}</nav><div>{groups}</div></section>
</main>'''
FAQ_CSS = r'''
.pg-faq { display: grid; grid-template-columns: 200px minmax(0, 1fr); gap: 28px; align-items: start; margin-top: 40px; }
.pg-faqnav { position: sticky; top: 100px; display: grid; gap: 2px; }
.pg-faqnav a { padding: 9px 12px; border-radius: 6px; color: #aab4c3; font: 600 14px 'Manrope', sans-serif; text-decoration: none; transition: background .4s ease, color .4s ease; }
.pg-faqnav a:hover, .pg-faqnav a.on { background: rgba(255,255,255,.07); color: #f2f5f9; }
.pg-faqg { scroll-margin-top: 100px; margin-bottom: 30px; }
.pg-faqg h2 { margin: 0 0 12px; color: #f2f5f9; font: 700 17px 'Manrope', sans-serif; letter-spacing: -.01em; }
.pg-qs { padding: 4px 22px; }
.pg-q { border-top: 1px solid rgba(255,255,255,.09); }
.pg-q:first-child { border-top: 0; }
.pg-q summary { list-style: none; display: flex; align-items: center; justify-content: space-between; gap: 14px; padding: 16px 0; color: #f2f5f9; font: 600 15px 'Manrope', sans-serif; cursor: pointer; }
.pg-q summary::-webkit-details-marker { display: none; }
.pg-chev { flex: none; color: #8f9aab; transition: transform .5s ease; }
.pg-q[open] .pg-chev { transform: rotate(180deg); }
.pg-a p { margin: 0 0 16px; max-width: 640px; color: #aab4c3; font: 400 14.5px/1.7 'Manrope', sans-serif; }
html.light .pg-faqnav a { color: #5d6470; }
html.light .pg-faqnav a:hover, html.light .pg-faqnav a.on { background: rgba(21,25,31,.06); color: #15191f; }
html.light .pg-faqg h2, html.light .pg-q summary { color: #15191f; }
html.light .pg-q { border-color: #ece8df; }
html.light .pg-a p { color: #4a515c; }
@media (max-width: 760px) {
  .pg-faq { grid-template-columns: 1fr; gap: 18px; margin-top: 26px; }
  .pg-faqnav { position: static; display: flex; gap: 6px; overflow-x: auto; scrollbar-width: none; margin: 0 -24px; padding: 0 24px; }
  .pg-faqnav::-webkit-scrollbar { display: none; }
  .pg-faqnav a { flex: none; border: 1px solid rgba(255,255,255,.14); border-radius: 999px; padding: 7px 14px; font-size: 13px; }
  html.light .pg-faqnav a { border-color: #ddd8ce; }
  .pg-qs { padding: 2px 18px; }
}'''
FAQ_JS = r'''
(function () { const links = [...document.querySelectorAll('.pg-faqnav a')], groups = links.map(a => document.querySelector(a.getAttribute('href')));
  const on = () => { let k = 0; groups.forEach((g, i) => { if (g && g.getBoundingClientRect().top < 160) k = i; }); links.forEach((a, i) => a.classList.toggle('on', i === k)); };
  addEventListener('scroll', on, { passive: true }); on();
  links.forEach((a, i) => a.addEventListener('click', e => { e.preventDefault(); const g = groups[i]; if (g) scrollTo({ top: g.getBoundingClientRect().top + scrollY - 96, behavior: 'smooth' }); }));
})();'''

# ───────────────────────── Referrals ─────────────────────────
def ref_main():
    steps = [(RSV[1], '1. Share your link', 'Copy your personal link from the dashboard, or send an invite straight to a friend’s email.'),
             (RSV[2], '2. They join free', 'Your friend gets their first month free when they sign up through your link.'),
             (RSV[3], '3. You earn 5%', 'Once they’re a paying member, you earn 5% of their subscription. Track signups and rewards in your dashboard.')]
    st = ''.join(f'<div class="pg-panel pg-step"><span class="pg-tile">{svg.replace(chr(34)+"#fff"+chr(34), chr(34)+"currentColor"+chr(34))}</span><h3>{h}</h3><p>{p}</p></div>' for svg, h, p in steps)
    return f'''<main class="pg">
  {head('Referrals', 'Bring friends. Earn together.', 'Share your link. Your friends get their first month free, and you earn 5% of their membership subscription.')}
  <section class="pg-w pg-ctas"><a class="pg-btn" href="signup.html">{RSV[0].replace('width="8" height="8"', 'width="10" height="10"')}Get my referral link</a><a class="pg-btn pg-ghost" href="dashboard-app.html">I’m already a member</a></section>
  <section class="pg-w pg-steps">{st}</section>
  <section class="pg-w pg-sect">
    <span class="pg-eyebrow">Calculator</span><h2 class="pg-h2">See what your referrals could earn</h2>
    <div class="pg-panel pg-calc">
      <div>
        <div class="pg-fld"><label for="rN">Friends who join</label><div class="pg-val" id="rNv">10</div><input class="pg-range" id="rN" type="range" min="1" max="100" value="10"></div>
        <div class="pg-fld"><label for="rP">Their membership</label><select id="rP"><option value="9.95">Bronze — $9.95/month</option><option value="14.95">Silver — $14.95/month</option><option value="19.95" selected>Gold — $19.95/month</option></select></div>
      </div>
      <div class="pg-out"><span>You could earn</span><b id="rOut"></b><p id="rYr"></p></div>
    </div>
    <p class="pg-note">Example only, based on 5% of each friend’s monthly membership fee after their free month. Commission rules: {TODO('confirm full terms with compliance adviser')}</p>
  </section>
  <section class="pg-w pg-panel pg-strip"><div><h3>Start sharing today.</h3><p>Open a free account and your referral link is ready straight away.</p></div><a class="pg-btn" href="signup.html">Open an account</a></section>
</main>'''
REF_CSS = r'''
.pg-ctas { display: flex; gap: 12px; flex-wrap: wrap; margin-top: 26px; }
.pg-steps { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 40px; }
.pg-step { padding: 22px; }
.pg-step h3 { margin: 16px 0 6px; color: #f2f5f9; font: 700 16px 'Manrope', sans-serif; }
.pg-step p { margin: 0; color: #aab4c3; font: 400 14px/1.65 'Manrope', sans-serif; }
.pg-sect { margin-top: 56px; }
.pg-h2 { margin: 10px 0 18px; color: #f2f5f9; font: 500 clamp(28px, 3vw, 38px)/1.1 'Cormorant Garamond', 'Times New Roman', serif; }
.pg-calc { display: grid; grid-template-columns: 1.2fr 1fr; gap: 26px; padding: 26px; align-items: center; }
.pg-val { color: #f2f5f9; font: 700 26px 'Manrope', sans-serif; letter-spacing: -.02em; }
.pg-range { width: 100%; accent-color: #d4a83c; }
.pg-out { padding: 22px; border-radius: 8px; background: rgba(0,0,0,.22); border: 1px solid rgba(255,255,255,.1); }
.pg-out span { color: #8f9aab; font: 700 11px 'Manrope', sans-serif; letter-spacing: .14em; text-transform: uppercase; }
.pg-out b { display: block; margin: 8px 0 6px; color: #f2f5f9; font: 700 38px 'Manrope', sans-serif; letter-spacing: -.03em; }
.pg-out b .c { font-size: .55em; opacity: .7; }
.pg-out b small { font: 700 14px 'Manrope', sans-serif; margin-left: 6px; color: #aab4c3; }
.pg-out p { margin: 0; color: #aab4c3; font: 400 14px 'Manrope', sans-serif; }
.pg-strip { display: flex; align-items: center; justify-content: space-between; gap: 20px; margin-top: 56px; padding: 34px 38px; border-radius: 10px !important; border: 0 !important; box-shadow: inset 0 1px 0 rgba(255,255,255,.35) !important;
  background: linear-gradient(98deg, #8cb5e6 0%, #7ea6d5 30%, #6c8fb9 58%, #5a7698 82%, #4f6684 100%) !important; }   /* same strip as the home page */
html.light .pg-strip { background: linear-gradient(98deg, #d9e8f8 0%, #c4d9f1 40%, #aec8e8 100%) !important; }
.pg-strip .pg-btn { height: 46px; padding: 0 22px; border-radius: 6px; background: #fff; color: #0f1b2a; box-shadow: 0 8px 24px rgba(12,22,34,.25); }
html.light .pg-strip .pg-btn { background: #15191f; color: #fff; }
.pg-strip h3 { margin: 0; color: #0c1622 !important; font: 500 clamp(30px, 3vw, 42px)/1.1 'Cormorant Garamond', 'Times New Roman', serif; }
.pg-strip p { margin: 6px 0 0; color: rgba(12,22,34,.7) !important; font: 600 16px 'Manrope', sans-serif; }
html.light .pg-step h3, html.light .pg-h2, html.light .pg-val, html.light .pg-out b, html.light .pg-strip h3 { color: #15191f; }
html.light .pg-step p, html.light .pg-out p, html.light .pg-strip p, html.light .pg-out b small { color: #4a515c; }
html.light .pg-out { background: #f7f5f0; border-color: #ece8df; }
html.light .pg-out span { color: #5d6470; }
@media (max-width: 760px) {
  .pg-steps, .pg-calc { grid-template-columns: 1fr; }
  .pg-steps { margin-top: 28px; } .pg-sect, .pg-strip { margin-top: 40px; }
  .pg-strip { flex-direction: column; align-items: flex-start; }
}'''
REF_JS = r'''
(function () { const $ = id => document.getElementById(id);
  const fmt = n => { const [a, b] = n.toFixed(2).split('.'); return '$' + a.replace(/\B(?=(\d{3})+(?!\d))/g, ',') + `<span class="c">.${b}</span>`; };
  function rCalc() { const n = +$('rN').value, p = +$('rP').value, m = n * p * 0.05;
    $('rNv').textContent = n; $('rOut').innerHTML = fmt(m) + '<small>/month</small>';
    $('rYr').textContent = 'About $' + (m * 12).toFixed(2) + ' a year from ' + n + ' friend' + (n > 1 ? 's' : '') + '.'; }
  $('rN').addEventListener('input', rCalc); $('rP').addEventListener('change', rCalc); rCalc();
})();'''

# ───────────────────────── Sign up (Open an account) ─────────────────────────
def su_main():
    ticks = ''.join(f'<li><span class="pg-tick">{TICK}</span><span>{t}</span></li>' for t in ['Confirm your email', 'Verify your identity — driver’s licence or passport', 'Fund your account and join your first pool', 'Watch it all in your member dashboard'])
    return f'''<main class="pg">
  {head('Open an account', 'Join Dosh Capital.', 'Create your account in a few minutes. Your first month is free.')}
  <section class="pg-w pg-grid">
    <div class="pg-panel pg-pad">
      <form class="pg-form" id="sForm" novalidate>
        <div class="pg-fld"><label for="sPlan">Membership</label><select id="sPlan"><option value="basic">Basic — Free</option><option value="bronze">Bronze — $9.95/month</option><option value="silver">Silver — $14.95/month</option><option value="gold">Gold — $19.95/month</option></select></div>
        <div class="pg-two"><div class="pg-fld"><label for="sF">First name</label><input id="sF" required autocomplete="given-name"></div>
        <div class="pg-fld"><label for="sL">Last name</label><input id="sL" required autocomplete="family-name"></div></div>
        <div class="pg-two"><div class="pg-fld"><label for="sE">Email</label><input id="sE" type="email" required autocomplete="email"></div>
        <div class="pg-fld"><label for="sM">Mobile</label><input id="sM" type="tel" required autocomplete="tel" placeholder="04xx xxx xxx"></div></div>
        <div class="pg-two"><div class="pg-fld"><label for="sD">Date of birth</label><input id="sD" type="date" required autocomplete="bday"><small>You must be 18 or over.</small></div>
        <div class="pg-fld"><label for="sP">Password</label><input id="sP" type="password" required autocomplete="new-password" minlength="8"><small>At least 8 characters.</small></div></div>
        <label class="pg-chk"><input type="checkbox" id="sC1"><span>I have read and accept the <a href="privacy-legal.html#legal-terms-conditions">Terms &amp; conditions</a> and <a href="privacy-legal.html#legal-privacy-policy">Privacy policy</a>.</span></label>
        <label class="pg-chk"><input type="checkbox" id="sC2"><span>I understand that investing involves risk, including the loss of money I invest.</span></label>
        <!-- DEVELOPER: replace this placeholder with the real Google reCAPTCHA (or Cloudflare Turnstile) widget, and check its token on the server before creating the account -->
        <div class="pg-captcha" role="img" aria-label="CAPTCHA placeholder"><span class="box"></span><span class="txt">I’m not a robot</span><span class="mark"><svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#4a90e2" stroke-width="2" stroke-linecap="round"><path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v5h-5"/></svg>reCAPTCHA</span></div>
        <span class="pg-capnote todo" title="Developer: replace this box with the real Google reCAPTCHA widget and check its token on the server before creating the account">Developer: add Google reCAPTCHA here</span>
        <button class="pg-send" type="submit" id="sGo" disabled>Create my account</button>
        <p class="pg-note pg-center">Already a member? <a href="dashboard-app.html">Log in</a></p>
      </form>
      <div class="pg-done"><b>Application received.</b><p>Check your email to confirm your address. Next, we’ll ask you to verify your identity with a driver’s licence or passport before you fund your account. {TODO('Confirm next steps and timing')}</p></div>
    </div>
    <div class="pg-panel pg-pad pg-next">
      <h3>What happens next</h3>
      <ul class="pg-ticks">{ticks}</ul>
      <p class="pg-note">Your details are used to open your account and verify your identity, as required for financial services. See our <a href="privacy-legal.html#legal-privacy-policy">privacy policy</a>.</p>
    </div>
  </section>
</main>'''
SU_CSS = r'''
.pg-grid { display: grid; grid-template-columns: 1.3fr 1fr; gap: 18px; align-items: stretch; margin-top: 40px; }
.pg-pad { padding: 26px; }
.pg-fld small { color: #8f9aab; font: 500 12px 'Manrope', sans-serif; }
.pg-chk { display: flex; gap: 10px; align-items: flex-start; margin: 4px 0 12px; color: #aab4c3; font: 500 13.5px/1.55 'Manrope', sans-serif; cursor: pointer; }
.pg-chk input { flex: none; width: 16px; height: 16px; margin: 2px 0 0; accent-color: #d4a83c; }
.pg-send { width: 100%; height: 46px; margin-top: 8px; border: 0; border-radius: 6px; background: #fff; color: #0f1724; font: 700 15px 'Manrope', sans-serif; cursor: pointer; transition: opacity .4s ease; }
.pg-send:disabled { opacity: .45; cursor: default; }
.pg-captcha { display: flex; align-items: center; gap: 14px; width: 304px; max-width: 100%; height: 74px; box-sizing: border-box; padding: 0 12px 0 14px; margin-top: 8px; border: 1px solid #d3d3d3; border-radius: 4px; background: #f9f9f9; box-shadow: 0 1px 3px rgba(0,0,0,.08); color: #222; font: 500 14px 'Manrope', sans-serif; }
.pg-captcha .box { flex: none; width: 24px; height: 24px; border: 2px solid #c1c1c1; border-radius: 2px; background: #fff; }
.pg-captcha .txt { flex: 1; }
.pg-captcha .mark { text-align: center; font-size: 9px; color: #555; line-height: 1.25; }
.pg-captcha .mark svg { display: block; margin: 0 auto 3px; }
.pg-capnote { display: inline-block; margin: 8px 0 6px; }
.pg-center { text-align: center; margin: 14px 0 0 !important; }
.pg-done { display: none; } .pg-form.sent { display: none; } .pg-form.sent + .pg-done { display: block; }
.pg-done b { display: block; color: #f2f5f9; font: 700 18px 'Manrope', sans-serif; margin-bottom: 6px; }
.pg-done p { margin: 0; color: #aab4c3; font: 400 15px/1.6 'Manrope', sans-serif; }
.pg-next h3 { margin: 0 0 16px; color: #f2f5f9; font: 700 17px 'Manrope', sans-serif; }
.pg-ticks { list-style: none; margin: 0 0 20px; padding: 0; display: grid; gap: 14px; }
.pg-ticks li { display: flex; gap: 12px; align-items: flex-start; color: #d6dce5; font: 500 14.5px/1.5 'Manrope', sans-serif; }
.pg-tick { flex: none; display: grid; place-items: center; width: 22px; height: 22px; border-radius: 50%; background: rgba(143,211,168,.14); color: #8fd3a8; }
html.light .pg-done b, html.light .pg-next h3 { color: #15191f; }
html.light .pg-chk, html.light .pg-done p { color: #4a515c; } html.light .pg-ticks li { color: #2b313c; }
html.light .pg-tick { background: #effaf3; color: #2f7a55; }
html.light .pg-send { background: #15191f; color: #fff; }
@media (max-width: 760px) { .pg-grid { grid-template-columns: 1fr; margin-top: 26px; } .pg-pad { padding: 20px; } }'''
SU_JS = r'''
(function () { const $ = id => document.getElementById(id), f = $('sForm'), go = $('sGo');
  let pl = null; try { pl = new URLSearchParams(location.search).get('plan'); } catch (e) {}
  if (pl && [...$('sPlan').options].some(o => o.value === pl)) $('sPlan').value = pl;
  const adult = v => { if (!v) return false; const d = new Date(v), t = new Date(); t.setFullYear(t.getFullYear() - 18); return d <= t; };
  const ok = () => $('sF').value.trim() && $('sL').value.trim() && /^\S+@\S+\.\S+$/.test($('sE').value) && $('sM').value.replace(/\D/g, '').length >= 8
    && adult($('sD').value) && $('sP').value.length >= 8 && $('sC1').checked && $('sC2').checked;
  f.addEventListener('input', () => go.disabled = !ok()); f.addEventListener('change', () => go.disabled = !ok());
  /* front end only: the developer connects this to account creation and ID verification */
  f.addEventListener('submit', e => { e.preventDefault(); if (ok()) { f.classList.add('sent'); scrollTo({ top: 0, behavior: 'smooth' }); } });
})();'''

# ───────────────────────── shared look (same as Contact) ─────────────────────────
BASE_CSS = r'''
.pg { padding: 70px 0 90px; }
.pg-w { width: min(992px, 100% - 48px); margin-left: auto; margin-right: auto; box-sizing: border-box; }
@media (min-width: 761px) { .nav .wrap.navgrid { width: min(1240px, 100% - 48px) !important; } }
.pg-eyebrow { display: inline-flex; align-items: center; gap: 8px; color: #8ec5ff; font: 700 11.5px 'Manrope', sans-serif; letter-spacing: .2em; text-transform: uppercase; }
.pg-eyebrow::before { content: ''; width: 6px; height: 6px; border-radius: 50%; background: currentColor; }
.pg h1 { margin: 14px 0 12px; font: 500 clamp(36px, 4.2vw, 56px)/1.08 'Cormorant Garamond', 'Times New Roman', serif; letter-spacing: 0; color: #f2f5f9; }
.pg-lead { max-width: 680px; margin: 0; color: #aab4c3; font: 400 17px/1.75 'Manrope', sans-serif; }
.pg-panel { border-radius: 10px; background: linear-gradient(180deg, rgba(62,76,96,.45) 0%, rgba(86,104,128,.38) 100%); border: 1px solid rgba(255,255,255,.14); box-shadow: inset 0 1px 0 rgba(255,255,255,.08); }
.pg-tile { display: grid; place-items: center; width: 40px; height: 40px; border-radius: 6px; background: #1c2839; color: #f2f5f9; }
.pg-tile svg { width: 20px; height: 20px; }
.pg-two { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.pg-fld { display: flex; flex-direction: column; gap: 8px; margin-bottom: 16px; }
.pg-fld label { color: #8f9aab; font: 700 11px 'Manrope', sans-serif; letter-spacing: .14em; text-transform: uppercase; }
.pg-fld input:not([type=range]), .pg-fld select { width: 100%; box-sizing: border-box; height: 46px; padding: 0 14px; border-radius: 6px; border: 1px solid rgba(255,255,255,.14); background-color: rgba(0,0,0,.18); color: #f2f5f9; font: 600 15px 'Manrope', sans-serif; outline: none; transition: border-color .4s ease, box-shadow .4s ease; color-scheme: dark; }
.pg-fld select { -webkit-appearance: none; appearance: none; padding-right: 40px; background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%23aab4c3' stroke-width='2.4' stroke-linecap='round'%3E%3Cpath d='M6 9l6 6 6-6'/%3E%3C/svg%3E"); background-repeat: no-repeat; background-position: right 16px center; }
.pg-fld select option { color: #111; }
.pg-fld input:focus, .pg-fld select:focus { border-color: #8ec5ff; box-shadow: 0 0 0 3px rgba(142,197,255,.18); }
.pg-btn { display: inline-flex; align-items: center; gap: 9px; height: 44px; padding: 0 20px; border-radius: 6px; background: #fff; color: #0f1724; font: 700 14.5px 'Manrope', sans-serif; text-decoration: none; white-space: nowrap; transition: background .4s ease, opacity .4s ease; }
.pg-btn:hover { opacity: .9; }
.pg-ghost { background: none; color: #f2f5f9; border: 1px solid rgba(255,255,255,.25); }
.pg-ghost:hover { background: rgba(255,255,255,.07); opacity: 1; }
.pg-chk a, .pg-note a, .pg-lead a, .pg-a a { color: inherit; text-decoration: underline; text-underline-offset: 3px; }
.pg-note { margin: 14px 0 0; color: #8f9aab; font: 400 13px/1.6 'Manrope', sans-serif; }
html.light .pg h1 { color: #15191f; }
html.light .pg-eyebrow { color: #2f7a55; }
html.light .pg-lead { color: #4a515c; }
html.light .pg-note, html.light .pg-fld small { color: #5d6470; }
html.light .pg-panel { background: #fff; border-color: #ece8df; box-shadow: 0 1px 2px rgba(0,0,0,.03); }
html.light .pg-tile { background: #eceef2; color: #15191f; }
html.light .pg-fld label { color: #5d6470; }
html.light .pg-fld input:not([type=range]), html.light .pg-fld select { background-color: #fff; border-color: #ddd8ce; color: #15191f; color-scheme: light; }
html.light .pg-fld input:focus, html.light .pg-fld select:focus { border-color: #2a9d8f; box-shadow: 0 0 0 3px rgba(42,157,143,.15); }
html.light .pg-btn { background: #15191f; color: #fff; }
html.light .pg-ghost { background: none; color: #15191f; border-color: #cfcabf; }
html.light .pg-ghost:hover { background: #f4f2ed; }
@media (max-width: 760px) { .pg { padding: 40px 0 60px; } .pg-two { grid-template-columns: 1fr; gap: 0; } }
'''

PAGES = {
  'faq': ('FAQ — Dosh Capital', 'Answers to common questions about Dosh Capital pools, memberships, referrals and safety.', faq_main, FAQ_CSS, FAQ_JS),
  'referrals': ('Referrals — Dosh Capital', 'Bring friends to Dosh Capital: they get their first month free and you earn 5% of their membership.', ref_main, REF_CSS, REF_JS),
  'signup': ('Open an account — Dosh Capital', 'Open a Dosh Capital account in a few minutes. Your first month is free.', su_main, SU_CSS, SU_JS),
}

def build(name, dest=None):
    title, desc, main_fn, css, js = PAGES[name]
    t = (SITE / 'doshcoin.html').read_text()
    t = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', t, count=1)
    t = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', t, count=1)
    a, b = t.index('<main>'), t.index('</main>') + len('</main>')
    old = t[a:b]; k2 = old.index('<div id="signinOverlay"')
    t = t[:a] + main_fn().replace('</main>', old[k2:-len('</main>')] + '</main>') + t[b:]
    k = t.rindex('</body>')
    t = t[:k] + f'<style>{BASE_CSS}{css}</style>\n<script>{js}</script>\n' + t[k:]
    out = pathlib.Path(dest) if dest else SITE / f'{name}.html'
    out.write_text(t); print('wrote', out, len(t))

for n in (sys.argv[1:] or PAGES): build(n)
