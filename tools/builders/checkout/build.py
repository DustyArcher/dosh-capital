"""Build site/checkout.html from the doshcoin.html template (header, side menu, sign-in pop-up and footer kept; <main> replaced).
29 Nov: Amazon / AliExpress style checkout, simpler and cleaner. Same look as the contact page.
Reads ?plan=basic|bronze|silver|gold, ?product=Name&amount=899, ?action=invest&amount=…&pool=…
Card details are NEVER collected here: the developer mounts Stripe's Payment Element in #coStripe (or swaps Pay for a Stripe Payment Link)."""
import pathlib, re, sys

SITE = pathlib.Path('/home/claude/dosh-capital/site')
OUT = SITE / 'checkout.html'
TODO = lambda t: f'<span class="todo" title="To be confirmed before launch">{t}</span>'

def ic(p, s=18, w=1.7):
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
I = {
  'lock': '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
  'card': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 10h18M7 15h3"/>',
  'wallet': '<path d="M4 7h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2z"/><path d="M4 7l11-3v3M16 13.5h.01"/>',
  'phone': '<rect x="7" y="3" width="10" height="18" rx="2"/><path d="M11 18h2"/>',
  'shield': '<path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z"/><path d="M9 12l2 2 4-4"/>',
  'robot': '<rect x="5" y="8" width="14" height="11" rx="2"/><path d="M12 4v4M9 13h.01M15 13h.01M9.5 16h5M3 12v3M21 12v3"/>',
  'crown': '<path d="M4 18h16M5 16l-1-9 5 4 3-6 3 6 5-4-1 9z"/>',
  'chart': '<path d="M4 19h16M7 15l4-4 3 3 5-6"/>',
  'cart': '<circle cx="9" cy="20" r="1.4"/><circle cx="18" cy="20" r="1.4"/><path d="M3 4h2l2.4 11.2a1 1 0 0 0 1 .8h9.4a1 1 0 0 0 1-.8L21 8H6.2"/>',
  'tag': '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.3"/>',
  'user': '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
  'pin': '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
  'back': '<path d="M15 6l-6 6 6 6"/>',
}

PM = open(pathlib.Path(__file__).parent / 'pm-icons.txt').read().split('\n@@\n')   # the Services page portfolio-card icons: bots, D1, D0, markets, property
STATES = ''.join(f'<option>{s}</option>' for s in ['NSW', 'VIC', 'QLD', 'WA', 'SA', 'TAS', 'ACT', 'NT'])

MAIN = f'''<main class="co">
  <section class="co-w co-head">
    <a class="co-back" href="index.html">{ic(I['back'], 16, 2)}Keep browsing</a>
    <h1>Checkout</h1>
    <p class="co-secure">{ic(I['lock'], 15, 2)}Secure checkout · payments by Stripe</p>
  </section>

  <section class="co-w co-empty" id="coEmpty" hidden>
    <div class="co-panel co-emptybox">{ic(I['cart'], 34, 1.5)}<h2>Your cart is empty</h2><p>Choose a membership or a trading robot to get started.</p>
      <div class="co-emptyacts"><a class="co-btn2" href="index.html#plans">See memberships</a><a class="co-btn2" href="product.html">See trading robots</a></div></div>
  </section>

  <section class="co-w co-empty" id="coGate" hidden>
    <div class="co-panel co-emptybox">{ic(I['shield'], 34, 1.5)}<h2 id="coGateT">This is for members</h2><p id="coGateP">Memberships, portfolios, combos and property are for verified members. Joining takes a few minutes, with a quick ID check.</p>
      <div class="co-emptyacts"><a class="co-btn2 co-gold" id="coGateJoin" href="signup.html">Become a member</a><button type="button" class="co-btn2" data-login>Log in</button></div></div>
  </section>

  <!-- MEMBER CHECKOUT: filled by JS from MEMBER and CART (the developer loads both from the server for the logged-in member) -->
  <section class="co-w co-grid co-mgrid" id="coMember" hidden>
    <div class="co-steps">
      <div class="co-panel co-step co-mrow">
        <div class="co-sh"><h2>Member</h2><span class="co-ver">{ic(I['shield'], 14, 2)}Identity verified</span><a class="co-link" href="dashboard-app.html">Change</a></div>
        <div class="co-who" id="coWho"></div>
      </div>
      <div class="co-panel co-step co-mrow">
        <div class="co-sh"><h2>Payment method</h2><a class="co-link" href="dashboard-app.html">Change</a></div>
        <div class="co-pm" id="coPm"></div>
      </div>
      <div class="co-panel co-step co-mrow">
        <div class="co-sh"><h2 id="coOrdT">Your order</h2><a class="co-link" href="services.html">Add more</a></div>
        <div class="co-list" id="coList"></div>
      </div>
    </div>
    <aside class="co-side">
      <div class="co-panel co-sum">
        <h2>Summary</h2>
        <div class="co-lines" id="coMLines"></div>
        <div class="co-total"><span>Total</span><b id="coMTotal"></b></div>
        <label class="co-ok"><input type="checkbox" id="coAgree"><span>I have read the <a href="privacy-legal.html">Product Disclosure Statement</a> and <a href="privacy-legal.html">Investor Disclaimer</a>.</span></label>
        <button type="button" class="co-pay-btn" id="coMPay">{ic(I['lock'], 17, 2.1)}<span id="coMPayTxt">Confirm</span></button>
        <p class="co-agree">By confirming you agree to our <a href="privacy-legal.html">Terms &amp; conditions</a>.</p>
        <div class="co-done" id="coMDone" hidden><b>Ready to checkout</b><p>Everything is ready. Payments go live as soon as Stripe is connected.</p></div>
      </div>
      <div class="co-panel co-safe">
        <div class="co-safeh">{ic(I['shield'], 20, 1.8)}<b>Dosh keeps your details and payment safe</b></div>
        <p>Payments by Stripe. Your card details never touch our site, and every investment shows in your dashboard straight away.</p>
      </div>
    </aside>
  </section>

  <section class="co-w co-grid" id="coGrid">
    <form class="co-steps" id="coForm" novalidate>
      <div class="co-panel co-step">
        <div class="co-sh"><span class="co-n">1</span><h2>Your details</h2><button type="button" class="co-link" data-login>Already a member? Log in</button></div>
        <div class="co-two"><div class="co-fld"><label for="coName">Full name</label><input id="coName" autocomplete="name" required></div>
        <div class="co-fld"><label for="coEmail">Email</label><input id="coEmail" type="email" autocomplete="email" required></div></div>
        <p class="co-hint">We’ll send your receipt and account details to this email.</p>
      </div>

      <div class="co-panel co-step">
        <div class="co-sh"><span class="co-n">2</span><h2>Billing address</h2></div>
        <div class="co-fld"><label for="coAddr">Street address</label><input id="coAddr" autocomplete="address-line1" required></div>
        <div class="co-three"><div class="co-fld"><label for="coCity">Suburb</label><input id="coCity" autocomplete="address-level2" required></div>
        <div class="co-fld"><label for="coState">State</label><select id="coState" autocomplete="address-level1">{STATES}</select></div>
        <div class="co-fld"><label for="coPost">Postcode</label><input id="coPost" inputmode="numeric" maxlength="4" autocomplete="postal-code" required></div></div>
        <div class="co-fld"><label for="coCountry">Country</label><select id="coCountry" autocomplete="country-name"><option>Australia</option></select></div>
      </div>

      <div class="co-panel co-step">
        <div class="co-sh"><span class="co-n">3</span><h2>Payment</h2></div>
        <div class="co-pays" role="radiogroup" aria-label="Payment method">
          <label class="co-pay"><input type="radio" name="coPay" value="card" checked><span>{ic(I['card'], 20)}Card</span></label>
          <label class="co-pay"><input type="radio" name="coPay" value="apple"><span>{ic(I['phone'], 20)}Apple Pay</span></label>
          <label class="co-pay"><input type="radio" name="coPay" value="google"><span>{ic(I['wallet'], 20)}Google Pay</span></label>
        </div>
        <!-- DEVELOPER: mount Stripe's Payment Element here (stripe.elements().create('payment').mount('#coStripe')).
             Card numbers must only ever be typed into Stripe's box, never into our own inputs. -->
        <div class="co-stripe" id="coStripe">{ic(I['lock'], 18, 2)}<div><b>Card details are entered in Stripe’s secure box</b><span>It appears here once payments are connected. Dosh never sees or stores your card number.</span></div></div>
      </div>
    </form>

    <aside class="co-panel co-sum" aria-label="Order summary">
      <h2>Order summary</h2>
      <div class="co-item" id="coItem"></div>
      <div class="co-promo"><input id="coCode" placeholder="Promo code" aria-label="Promo code"><button type="button" id="coApply">Apply</button></div>
      <div class="co-lines">
        <div><span>Subtotal</span><b id="coSub"></b></div>
        <div><span>Includes GST (10%)</span><b id="coGst"></b></div>
      </div>
      <div class="co-total"><span>Total</span><b id="coTotal"></b></div>
      <p class="co-bill" id="coBill"></p>
      <button type="button" class="co-pay-btn" id="coPayBtn">{ic(I['lock'], 17, 2.1)}<span id="coPayTxt">Pay</span></button>
      <p class="co-agree">By paying you agree to our <a href="privacy-legal.html">Terms &amp; conditions</a> and <a href="privacy-legal.html">Refund policy</a>.</p>
      <div class="co-trust">{ic(I['shield'], 16, 1.8)}<span>Secure payment by Stripe. Your card details never touch our site.</span></div>
      <div class="co-done" id="coDone" hidden><b>Ready to checkout</b><p>Your details look good. Payments go live as soon as Stripe is connected, then this button takes your payment.</p></div>
    </aside>
  </section>
</main>'''

CSS = r'''
/* ── Checkout page (same look as Contact) ── */
.co { padding: 54px 0 90px; }
.co-w { width: min(1040px, 100% - 48px); margin: 0 auto; }
@media (min-width: 761px) { .nav .wrap.navgrid { width: min(1240px, 100% - 48px) !important; } }   /* desktop: header the same width as the footer */
.co-back { display: inline-flex; align-items: center; gap: 6px; color: #aab4c3; font: 600 13px 'Manrope', sans-serif; text-decoration: none; transition: color .4s ease; }
.co-back:hover { color: #f2f5f9; }
.co h1 { margin: 12px 0 6px; font: 500 clamp(34px, 4vw, 50px)/1.08 'Cormorant Garamond', 'Times New Roman', serif; color: #f2f5f9; }
.co-secure { display: flex; align-items: center; gap: 7px; margin: 0; color: #8fd3a8; font: 600 13px 'Manrope', sans-serif; }
.co-grid { display: grid; grid-template-columns: minmax(0, 1.55fr) minmax(300px, 1fr); gap: 18px; align-items: start; margin-top: 32px; }
.co-steps { display: grid; gap: 14px; }
.co-panel { border-radius: 10px; background: linear-gradient(180deg, rgba(62,76,96,.45) 0%, rgba(86,104,128,.38) 100%); border: 1px solid rgba(255,255,255,.14); box-shadow: inset 0 1px 0 rgba(255,255,255,.08); }
.co-step { padding: 22px 24px 8px; }
.co-sh { display: flex; align-items: center; gap: 12px; margin-bottom: 18px; }
.co-sh h2, .co-sum h2 { margin: 0; color: #f2f5f9; font: 700 17px 'Manrope', sans-serif; letter-spacing: -.01em; }
.co-n { display: grid; place-items: center; width: 26px; height: 26px; border-radius: 50%; background: #1c2839; color: #f2f5f9; font: 700 13px 'Manrope', sans-serif; }
.co-link { margin-left: auto; border: 0; background: none; padding: 0; color: #8ec5ff; font: 600 13px 'Manrope', sans-serif; cursor: pointer; }
.co-two { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.co-three { display: grid; grid-template-columns: 1.4fr 1fr 1fr; gap: 14px; }
.co-fld { display: flex; flex-direction: column; gap: 7px; margin-bottom: 16px; }
.co-fld label { color: #8f9aab; font: 700 11px 'Manrope', sans-serif; letter-spacing: .14em; text-transform: uppercase; }
.co-fld input, .co-fld select, .co-promo input { width: 100%; box-sizing: border-box; height: 44px; padding: 0 13px; border-radius: 6px; border: 1px solid rgba(255,255,255,.14); background-color: rgba(0,0,0,.18); color: #f2f5f9; font: 600 15px 'Manrope', sans-serif; outline: none; transition: border-color .4s ease, box-shadow .4s ease; }
.co-fld select { -webkit-appearance: none; appearance: none; padding-right: 38px; background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%23aab4c3' stroke-width='2.4' stroke-linecap='round'%3E%3Cpath d='M6 9l6 6 6-6'/%3E%3C/svg%3E"); background-repeat: no-repeat; background-position: right 14px center; }
.co-fld select option { color: #111; }
.co-fld input:focus, .co-fld select:focus, .co-promo input:focus { border-color: #8ec5ff; box-shadow: 0 0 0 3px rgba(142,197,255,.18); }
.co-fld.bad input { border-color: rgba(230,90,90,.8); }
.co-hint { margin: -6px 0 16px; color: #8f9aab; font: 400 13px/1.5 'Manrope', sans-serif; }
.co-pays { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 14px; }
.co-pay { cursor: pointer; }
.co-pay input { position: absolute; opacity: 0; pointer-events: none; }
.co-pay span { display: flex; align-items: center; justify-content: center; gap: 8px; height: 48px; border-radius: 6px; border: 1px solid rgba(255,255,255,.14); background: rgba(0,0,0,.18); color: #d6dce5; font: 700 14px 'Manrope', sans-serif; transition: border-color .4s ease, background .4s ease, color .4s ease; }
.co-pay input:checked + span { border-color: #d4a83c; background: rgba(212,168,60,.1); color: #f2f5f9; box-shadow: inset 0 0 0 1px #d4a83c; }
.co-stripe { display: flex; gap: 12px; align-items: flex-start; padding: 16px; margin-bottom: 16px; border-radius: 6px; border: 1px dashed rgba(255,255,255,.22); color: #aab4c3; }
.co-stripe svg { flex: none; margin-top: 2px; color: #8fd3a8; }
.co-stripe b { display: block; color: #f2f5f9; font: 700 14px 'Manrope', sans-serif; margin-bottom: 3px; }
.co-stripe span { font: 400 13px/1.5 'Manrope', sans-serif; }
.co-sum { position: sticky; top: 100px; padding: 22px 22px 20px; }
.co-sum h2 { margin-bottom: 16px; }
.co-item { display: grid; grid-template-columns: 54px 1fr auto; gap: 14px; align-items: center; padding-bottom: 16px; border-bottom: 1px solid rgba(255,255,255,.1); }
.co-thumb { display: grid; place-items: center; width: 54px; height: 54px; box-sizing: border-box; border-radius: 8px; background: #000; border: 1.5px solid #8ec5ff; color: #8ec5ff; }
.co-item b { display: block; color: #f2f5f9; font: 700 15px 'Manrope', sans-serif; }
.co-item small { display: block; margin-top: 3px; color: #8f9aab; font: 500 12.5px 'Manrope', sans-serif; }
.co-item .co-price { color: #f2f5f9; font: 700 15px 'Manrope', sans-serif; white-space: nowrap; }
.co-qty { display: inline-flex; align-items: center; margin-top: 8px; border: 1px solid rgba(255,255,255,.14); border-radius: 6px; overflow: hidden; }
.co-qty button { width: 28px; height: 26px; border: 0; background: rgba(0,0,0,.18); color: #f2f5f9; font: 700 15px 'Manrope', sans-serif; cursor: pointer; }
.co-qty span { min-width: 30px; text-align: center; color: #f2f5f9; font: 700 13px 'Manrope', sans-serif; }
.co-promo { display: flex; gap: 8px; margin: 16px 0; }
.co-promo input { height: 40px; font-size: 14px; }
.co-promo button, .co-btn2 { flex: none; height: 40px; padding: 0 16px; border-radius: 6px; border: 1px solid rgba(255,255,255,.2); background: none; color: #f2f5f9; font: 700 13.5px 'Manrope', sans-serif; cursor: pointer; text-decoration: none; display: inline-flex; align-items: center; transition: background .4s ease; }
.co-promo button:hover, .co-btn2:hover { background: rgba(255,255,255,.08); }
.co-pmsg { margin: -8px 0 12px; color: #aab4c3; font: 500 12.5px 'Manrope', sans-serif; }
.co-lines div, .co-total { display: flex; justify-content: space-between; align-items: baseline; }
.co-lines div { margin-bottom: 8px; color: #aab4c3; font: 500 14px 'Manrope', sans-serif; }
.co-lines b { color: #d6dce5; font-weight: 600; }
.co-total { margin-top: 12px; padding-top: 14px; border-top: 1px solid rgba(255,255,255,.1); color: #f2f5f9; font: 700 16px 'Manrope', sans-serif; }
.co-total b { font-size: 24px; letter-spacing: -.02em; }
.co-bill { min-height: 0; margin: 6px 0 0; color: #8f9aab; font: 500 12.5px/1.5 'Manrope', sans-serif; text-align: right; }
.co-bill:empty { display: none; }
.co-pay-btn { display: flex; align-items: center; justify-content: center; gap: 9px; width: 100%; height: 50px; margin-top: 18px; border: 0; border-radius: 6px; background: linear-gradient(135deg, #ffd76a 0%, #f5c542 35%, #d4a83c 70%, #b8862a 100%); color: #1a1206; font: 800 16px 'Manrope', sans-serif; cursor: pointer; transition: filter .4s ease, transform .4s ease; }
.co-pay-btn:hover { filter: brightness(1.06); }
.co-agree { margin: 12px 0 0; color: #8f9aab; font: 400 12px/1.5 'Manrope', sans-serif; text-align: center; }
.co-agree a { color: #c9d1dc; text-decoration: underline; }
.co-trust { display: flex; gap: 9px; align-items: flex-start; margin-top: 16px; padding-top: 14px; border-top: 1px solid rgba(255,255,255,.1); color: #aab4c3; font: 500 12.5px/1.5 'Manrope', sans-serif; }
.co-trust svg { flex: none; color: #8fd3a8; margin-top: 1px; }
.co-done { margin-top: 14px; padding: 14px; border-radius: 6px; background: rgba(143,211,168,.1); border: 1px solid rgba(143,211,168,.35); }
.co-done b { display: block; color: #f2f5f9; font: 700 14px 'Manrope', sans-serif; margin-bottom: 3px; }
.co-done p { margin: 0; color: #c9d1dc; font: 400 13px/1.5 'Manrope', sans-serif; }
.co-backask { display: inline-block; margin-top: 10px; color: #f2f5f9; font: 700 13px 'Manrope', sans-serif; text-decoration: underline; text-underline-offset: 3px; }
html.light .co-backask { color: #15191f; }
.co-emptybox { padding: 46px 24px; text-align: center; color: #aab4c3; }
.co-emptybox svg { display: block; margin: 0 auto; color: #d4a83c; }
.co-empty { margin-top: 32px; }
.co-emptybox h2 { margin: 12px 0 6px; color: #f2f5f9; font: 500 30px 'Cormorant Garamond', serif; }
.co-emptybox p { margin: 0 0 20px; font: 400 15px 'Manrope', sans-serif; }
.co-emptyacts { display: flex; gap: 10px; justify-content: center; flex-wrap: wrap; }
.co-empty[hidden], .co-grid[hidden], .co-ok[hidden] { display: none; }
.co-gold { border: 0 !important; background: linear-gradient(135deg, #ffd76a 0%, #f5c542 35%, #d4a83c 70%, #b8862a 100%) !important; color: #1a1206 !important; }
/* member checkout */
.co-mgrid .co-step { padding: 20px 24px; }
.co-mgrid .co-sh { margin-bottom: 14px; }
.co-mgrid .co-link { color: #8ec5ff; font-size: 14px; text-decoration: none; }
.co-ver { display: inline-flex; align-items: center; gap: 5px; padding: 3px 9px; border-radius: 999px; background: rgba(143,211,168,.12); color: #8fd3a8; font: 700 11.5px 'Manrope', sans-serif; }
.co-who { display: grid; grid-template-columns: 46px 1fr; gap: 14px; align-items: start; }
.co-av { display: grid; place-items: center; width: 46px; height: 46px; border-radius: 50%; background: #1c2839; color: #d4a83c; font: 800 15px 'Manrope', sans-serif; }
.co-who b { color: #f2f5f9; font: 700 15px 'Manrope', sans-serif; }
.co-tier { display: inline-block; margin-left: 8px; padding: 2px 8px; border-radius: 4px; background: linear-gradient(135deg, #ffd76a, #b8862a); color: #1a1206; font: 800 10.5px 'Manrope', sans-serif; letter-spacing: .06em; text-transform: uppercase; vertical-align: 2px; }
.co-who p { margin: 4px 0 0; color: #aab4c3; font: 400 14px/1.55 'Manrope', sans-serif; }
.co-pm { display: flex; align-items: center; gap: 12px; color: #f2f5f9; font: 600 15px 'Manrope', sans-serif; }
.co-pm i { display: grid; place-items: center; width: 44px; height: 30px; border-radius: 5px; background: #1c2839; color: #f2f5f9; font: 800 italic 12px 'Manrope', sans-serif; font-style: italic; }
.co-pm small { display: block; color: #8f9aab; font: 500 12.5px 'Manrope', sans-serif; }
.co-list { display: grid; }
.co-li { display: grid; grid-template-columns: 58px 1fr auto; gap: 14px; align-items: center; padding: 14px 0; border-top: 1px solid rgba(255,255,255,.08); }
.co-li:first-child { border-top: 0; padding-top: 2px; }
.co-code { display: grid; place-items: center; width: 58px; height: 58px; box-sizing: border-box; border-radius: 8px; background: #000; border: 1.5px solid; }
.co-code svg { width: 32px; height: 32px; stroke-width: 1.15; }
.co-li b { display: block; color: #f2f5f9; font: 700 15px 'Manrope', sans-serif; }
.co-li small { display: block; margin-top: 3px; color: #8f9aab; font: 500 12.5px/1.45 'Manrope', sans-serif; }
.co-kind { display: inline-block; margin-bottom: 4px; color: #8f9aab; font: 700 10.5px 'Manrope', sans-serif; letter-spacing: .12em; text-transform: uppercase; }
.co-amt { text-align: right; }
.co-amt b { font-size: 16px; }
.co-amt button { margin-top: 6px; border: 0; background: none; padding: 0; color: #8f9aab; font: 600 12px 'Manrope', sans-serif; text-decoration: underline; cursor: pointer; }
.co-side { display: grid; gap: 14px; position: sticky; top: 100px; }
.co-side .co-sum { position: static; }
.co-ok { display: flex; gap: 10px; align-items: flex-start; margin-top: 16px; color: #aab4c3; font: 500 12.5px/1.5 'Manrope', sans-serif; cursor: pointer; }
.co-ok input { flex: none; width: 16px; height: 16px; margin: 1px 0 0; accent-color: #d4a83c; }
.co-ok a { color: #c9d1dc; text-decoration: underline; }
.co-ok.bad span { color: #f08c8c; }
.co-safe { padding: 18px 20px; }
.co-safeh { display: flex; align-items: center; gap: 10px; color: #f2f5f9; font: 700 14.5px 'Manrope', sans-serif; }
.co-safeh svg { color: #8fd3a8; flex: none; }
.co-safe p { margin: 8px 0 0; color: #aab4c3; font: 400 13px/1.55 'Manrope', sans-serif; }
/* light mode */
html.light .co h1, html.light .co-sh h2, html.light .co-sum h2, html.light .co-item b, html.light .co-item .co-price, html.light .co-total, html.light .co-stripe b, html.light .co-done b, html.light .co-emptybox h2 { color: #15191f; }
html.light .co-back, html.light .co-hint, html.light .co-lines div, html.light .co-bill, html.light .co-agree, html.light .co-trust, html.light .co-stripe, html.light .co-item small, html.light .co-pmsg, html.light .co-emptybox { color: #5d6470; }
html.light .co-back:hover { color: #15191f; }
html.light .co-lines b { color: #2b313c; }
html.light .co-agree a { color: #2b313c; }
html.light .co-secure, html.light .co-stripe svg, html.light .co-trust svg { color: #2f7a55; }
html.light .co-panel { background: #fff; border-color: #ece8df; box-shadow: 0 1px 2px rgba(0,0,0,.03); }
html.light .co-fld label { color: #5d6470; }
html.light .co-fld input, html.light .co-fld select, html.light .co-promo input { background-color: #fff; border-color: #ddd8ce; color: #15191f; }
html.light .co-fld input:focus, html.light .co-fld select:focus, html.light .co-promo input:focus { border-color: #2a9d8f; box-shadow: 0 0 0 3px rgba(42,157,143,.15); }
html.light .co-n { background: #eceef2; color: #15191f; }
html.light .co-link { color: #2a6fb0; }
html.light .co-pay span { background: #fff; border-color: #ddd8ce; color: #2b313c; }
html.light .co-pay input:checked + span { background: #fff8e6; color: #15191f; }
html.light .co-stripe { border-color: #cfcabf; }
html.light .co-item, html.light .co-total, html.light .co-trust { border-color: #ece8df; }
html.light .co-qty { border-color: #ddd8ce; } html.light .co-qty button { background: #f4f2ed; color: #15191f; } html.light .co-qty span { color: #15191f; }
html.light .co-promo button, html.light .co-btn2 { border-color: #cfcabf; color: #15191f; }
html.light .co-promo button:hover, html.light .co-btn2:hover { background: #f4f2ed; }
html.light .co-done { background: #effaf3; border-color: #bfe3cc; } html.light .co-done p { color: #3b4250; }
html.light .co-who b, html.light .co-pm, html.light .co-li b, html.light .co-safeh { color: #15191f; }
html.light .co-who p, html.light .co-safe p, html.light .co-ok { color: #4a515c; }
html.light .co-li small, html.light .co-kind, html.light .co-pm small, html.light .co-amt button { color: #6b7280; }
html.light .co-li { border-color: #ece8df; }
html.light .co-av, html.light .co-pm i { background: #eceef2; color: #15191f; }
html.light .co-av { color: #b8862a; }
html.light .co-ver { background: #effaf3; color: #2f7a55; }
html.light .co-mgrid .co-link { color: #2a6fb0; }
html.light .co-ok a { color: #2b313c; }
html.light .co-safeh svg { color: #2f7a55; }
@media (max-width: 760px) {
  .co-side { position: static; }
  .co-li { grid-template-columns: 48px 1fr; }
  .co-code { width: 48px; height: 48px; } .co-code svg { width: 26px; height: 26px; }
  .co-amt { grid-column: 2; text-align: left; display: flex; align-items: baseline; gap: 14px; }
  .co-amt br { display: none; }
  .co-amt button { margin-top: 0; }
  .co-mgrid .co-sh { flex-wrap: nowrap; }
  .co-mgrid .co-link { margin-left: auto; }
}
@media (max-width: 760px) {
  .co { padding: 30px 0 60px; }
  .co-grid { grid-template-columns: 1fr; margin-top: 22px; }
  .co-sum { position: static; }
  .co-two, .co-three { grid-template-columns: 1fr; gap: 0; }
  .co-step { padding: 18px 18px 4px; }
  .co-pays { grid-template-columns: 1fr; }
  .co-sh { flex-wrap: wrap; }
  .co-link { margin-left: 38px; }
}

/* dark mode: the home page hero navy and soft blue glow on the checkout panels (6 Dec) */
.co-panel { background: radial-gradient(60% 80% at 80% 10%, rgba(110,160,220,.14), transparent 70%), #0f1724; border-color: rgba(255,255,255,.12); }
html.light .co-panel { background: #fff; }
'''

JS = r'''
(function () {
  const $ = id => document.getElementById(id); if (!$('coGrid')) return;
  let q; try { q = new URLSearchParams(location.search); } catch (e) { q = new URLSearchParams(''); }
  const clean = v => String(v || '').replace(/[<>&"]/g, '');
  const money = n => '$' + n.toLocaleString('en-AU', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const ICON = __ICONS__;
  let member = false; try { member = !!sessionStorage.getItem('dosh-member'); } catch (e) {}
  if (q.has('member')) member = true;
  const lotQ = new URLSearchParams(location.search).get('lot') === 'homes' || new URLSearchParams(location.search).has('build') || new URLSearchParams(location.search).get('addon') === 'askdusti'; if (lotQ) member = true;   /* tickets and property units: the member is already logged in */

  /* prices in AUD; memberships and robots include GST, investments carry no GST (to confirm with the accountant) */
  const PLANS = { basic: ['Basic', 0, 'Free for the first month'], bronze: ['Bronze', 9.95, 'Billed monthly'], silver: ['Silver', 14.95, 'Billed monthly'], gold: ['Gold', 19.95, 'Billed monthly'] };
  const COL = { DB: '#4070f4', D1: '#22d3ee', D0: '#9b6cf5', DM: '#e0a83a', DH: '#0fbf84', DP: '#2f7fc4', R: '#8ec5ff', M: '#d4a83c' };
  const plan = (q.get('plan') || '').toLowerCase(), prod = q.get('product'), act = q.get('action'), amt = parseFloat(q.get('amount'));
  /* DoshPot tickets (concept): ?lot=homes&games=N, the numbers are kept by the DoshPot page */
  const lot = q.get('lot') === 'homes', games = Math.min(10, Math.max(1, parseInt(q.get('games'), 10) || 1));
  /* Ask Dusti add-on (concept, 17 Dec): ?addon=askdusti&tier=starter|trader|pro&back=ask-dusti.html?resume=1… */
  const ASK = { starter: ['Starter', 9.95, '20 asks a month'], trader: ['Trader', 24.95, '100 asks a month'], pro: ['Pro', 49.95, 'Up to 20 asks a day'] };
  const askTier = q.get('addon') === 'askdusti' ? (ASK[q.get('tier')] ? q.get('tier') : 'trader') : null;
  const back = (q.get('back') || '').match(/^[a-z0-9-]+\.html(\?[^#<>"']*)?$/i) ? q.get('back') : 'ask-dusti.html';   /* our own pages only */

  /* ── one order list for every purchase: { kind, code, name, sub, amount, gst, qty } ── */
  function fromUrl() {
    /* DoshProperty units: ?build=DH04.01&units=N&amount=X&name=… from the DoshProperty page */
    if (q.get('build')) { const n = Math.max(1, parseInt(q.get('units'), 10) || 1), a = isFinite(amt) ? amt : 0;
      return [{ kind: 'Property', ic: 'prop', code: clean(q.get('build')).slice(0, 8), col: COL.DH, name: clean(q.get('name') || 'Property build') + ' ' + clean(q.get('build')), sub: n.toLocaleString('en-AU') + ' unit' + (n > 1 ? 's' : '') + ' · ' + money(a / n) + ' a unit · held in trust until the build is fully funded', amount: a }]; }
    if (askTier) { const t = ASK[askTier]; return [{ kind: 'Add-on', ic: 'chart', code: 'ASK', col: COL.M, name: 'Ask Dusti · ' + t[0], sub: t[2] + ' · billed monthly · cancel any time', amount: t[1], gst: true }]; }
    if (lot) return [{ kind: 'DoshPot', ic: 'prop', code: 'DPOT', col: COL.DH, name: 'DoshPot · ' + games + (games > 1 ? ' games' : ' game'), sub: '7 forex homes + 1 jackpot home per game · $1.00 a game', amount: games, gst: true }];
    if (PLANS[plan]) { const p = PLANS[plan]; return [{ kind: 'Membership', ic: 'crown', code: p[0].slice(0, 2).toUpperCase(), col: COL.M, name: p[0] + ' membership', sub: p[2], amount: p[1], gst: true }]; }
    if (prod) return [{ kind: 'Trading robot', ic: 'robot', code: 'BOT', col: COL.R, name: clean(prod) + ' trading robot', sub: 'Licence for one MT4 account', amount: isFinite(amt) ? amt : 0, gst: true, qty: 1 }];
    if (act) return [{ kind: 'Investment', ic: 'bots', code: clean(q.get('pool') || 'POOL').slice(0, 7), col: COL.DB, name: clean(q.get('pool') || 'Dosh pool'), sub: 'Invest', amount: isFinite(amt) ? amt : 0 }];
    return [];
  }
  /* EXAMPLE: a Gold member who logged back in and bought a Markets portfolio, a D0 Combo and $1,000 in a property build */
  const EXAMPLE = [
    { kind: 'Pre-made portfolio', ic: 'mkt', code: 'DM-2000', col: COL.DM, name: 'Markets portfolio DM-2000', sub: 'Markets 40% · DoshBots 20% · D1 Combo 20% · D0 Combo 20%', amount: 2000 },
    { kind: 'D0 Combo', ic: 'd0', code: 'D0-1000', col: COL.D0, name: 'D0 Combo D0-1000', sub: 'Four assets chosen for you as a ready-made combination', amount: 1000 },
    { kind: 'Property', ic: 'prop', code: 'DH01.03', col: COL.DH, name: 'Riverside Grove DH01.03', sub: 'Duston Homzz · Self-standing homes · target 46% over 24 months', amount: 1000 }
  ];
  const MEMBER = window.DOSH_MEMBER || { name: 'Duston Archer', id: 'D000', tier: 'Gold', phone: '+61 4•• ••• 107',
    addr: ['U2-107 Badajoz Road', 'North Ryde, New South Wales, Australia, 2113'], pay: { brand: 'VISA', label: 'Visa ending 4242', note: 'Expires 08/29' } };

  if (member) {
    let cart = window.DOSH_CART || (q.has('example') ? EXAMPLE : null);
    if (askTier) { cart = fromUrl();   /* the add-on is bought on its own, so we can take the member straight back */
      const kb = document.querySelector('a.co-back'); if (kb) { kb.href = back; kb.lastChild.textContent = 'Back to Ask Dusti'; } }
    if (!cart) try { cart = JSON.parse(localStorage.getItem('dosh-cart') || 'null'); } catch (e) {}
    if (!cart || !cart.length) cart = fromUrl();
    if (!cart.length) { $('coGrid').hidden = true; $('coEmpty').hidden = false; return; }
    $('coGrid').hidden = true; $('coMember').hidden = false;
    const ini = MEMBER.name.split(' ').map(w => w[0]).join('').slice(0, 2);
    $('coWho').innerHTML = `<span class="co-av">${ini}</span><div><b>${clean(MEMBER.name)}</b><span class="co-tier">${clean(MEMBER.tier)}</span><span class="co-tier" style="background:#1c2839;color:#f2f5f9">${clean(MEMBER.id)}</span>
      <p>${clean(MEMBER.phone)}<br>${MEMBER.addr.map(clean).join('<br>')}</p></div>`;
    $('coPm').innerHTML = `<i>${clean(MEMBER.pay.brand)}</i><div>${clean(MEMBER.pay.label)}<small>${clean(MEMBER.pay.note)}</small></div>`;
    function drawM() {
      $('coOrdT').textContent = `Your order (${cart.length})`;
      $('coList').innerHTML = cart.map((it, i) => `<div class="co-li"><span class="co-code" style="border-color:${it.col};color:${it.col}">${ICON[it.ic] || ICON.chart}</span>
        <div><span class="co-kind">${clean(it.kind)}</span><b>${clean(it.name)}</b><small>${clean(it.sub)}</small></div>
        <div class="co-amt"><b>${money(it.amount * (it.qty || 1))}</b><br><button type="button" data-rm="${i}">Remove</button></div></div>`).join('');
      const inv = cart.filter(x => !x.gst).reduce((a, x) => a + x.amount, 0), buy = cart.filter(x => x.gst).reduce((a, x) => a + x.amount * (x.qty || 1), 0), tot = inv + buy;
      let L = '';
      if (inv) L += `<div><span>Investments</span><b>${money(inv)}</b></div>`;
      if (buy) L += `<div><span>Purchases</span><b>${money(buy)}</b></div><div><span>Includes GST (10%)</span><b>${money(buy / 11)}</b></div>`;
      if (inv) L += `<div><span>GST on investments</span><b>None</b></div>`;
      L += `<div><span>Fees</span><b><span class="todo" title="To be confirmed before launch">to confirm</span></b></div>`;
      $('coMLines').innerHTML = L; $('coMTotal').textContent = money(tot) + ' AUD';
      $('coMPayTxt').textContent = inv ? 'Confirm and invest ' + money(tot) : 'Pay ' + money(tot);
      $('coAgree').closest('.co-ok').hidden = !inv;
      if (!cart.length) { $('coMember').hidden = true; $('coEmpty').hidden = false; }
    }
    $('coList').addEventListener('click', e => { const b = e.target.closest('[data-rm]'); if (!b) return; cart.splice(+b.dataset.rm, 1); drawM(); });
    $('coMPay').addEventListener('click', () => { const ok = $('coAgree').closest('.co-ok'); if (!ok.hidden && !$('coAgree').checked) { ok.classList.add('bad'); return; } ok.classList.remove('bad');
      if (q.get('build')) $('coMDone').querySelector('p').textContent = 'Once payments are live, your money is held in trust and a confirmation email with your unit numbers is sent straight away. If the build isn’t fully funded by its deadline, you’re refunded.';
      if (cart.some(x => x.kind === 'DoshPot')) $('coMDone').querySelector('p').textContent = 'Once payments are live, a confirmation email with your tickets is sent straight after you pay. Saturday’s results show on the DoshPot page.';
      if (askTier) {   /* concept: remember the add-on for this visit, then go straight back to Ask Dusti, which runs the waiting request */
        try { sessionStorage.setItem('dosh-askdusti', askTier); } catch (e) {}
        $('coMDone').innerHTML = '<b>You’re in. Ask Dusti ' + ASK[askTier][0] + ' is on.</b><p>Taking you back to Ask Dusti to run your request…</p><a class="co-backask" href="' + back + '">Back to Ask Dusti now</a>';
        $('coMDone').hidden = false; setTimeout(() => { location.href = back; }, 2600); return;
      }
      $('coMDone').hidden = false; });
    $('coAgree').addEventListener('change', () => $('coAgree').closest('.co-ok').classList.remove('bad'));
    drawM(); return;
  }

  /* ── guests: trading robots only; everything else needs a member account ── */
  if (act) {
    $('coGrid').hidden = true; $('coGate').hidden = false;
    if (PLANS[plan]) { $('coGateT').textContent = 'Become a ' + PLANS[plan][0] + ' member'; $('coGateJoin').href = 'signup.html?plan=' + plan; $('coGateJoin').textContent = 'Start your ' + PLANS[plan][0] + ' membership'; }
    return;
  }
  if (!prod && !PLANS[plan]) { $('coGrid').hidden = true; $('coEmpty').hidden = false; return; }
  const mem = PLANS[plan], item = mem ? { name: mem[0] + ' membership', sub: mem[2], price: mem[1] }
    : { name: clean(prod) + ' trading robot', sub: 'Licence for one MT4 account', price: isFinite(amt) ? amt : 0 };
  let n = 1;
  function draw() {
    const total = item.price * n, gst = total / 11;
    $('coItem').innerHTML = `<span class="co-thumb">${mem ? ICON.crown : ICON.robot}</span><div><b>${item.name}</b><small>${item.sub}</small>${mem ? '' : `<span class="co-qty"><button type="button" data-q="-1" aria-label="Fewer">−</button><span>${n}</span><button type="button" data-q="1" aria-label="More">+</button></span>`}</div><span class="co-price">${money(total)}</span>`;
    $('coSub').textContent = money(total); $('coGst').textContent = money(gst); $('coTotal').textContent = money(total) + ' AUD';
    $('coBill').textContent = mem ? (mem[1] ? 'Billed monthly · cancel any time' : 'Free for the first month') : 'One-off payment';
    $('coPayTxt').textContent = mem && !mem[1] ? 'Start my free month' : 'Pay ' + money(total);
  }
  $('coItem').addEventListener('click', e => { const b = e.target.closest('[data-q]'); if (!b) return; n = Math.min(5, Math.max(1, n + +b.dataset.q)); draw(); });
  draw();
  $('coApply').addEventListener('click', () => { let m = document.querySelector('.co-pmsg'); if (!m) { m = document.createElement('p'); m.className = 'co-pmsg'; $('coApply').parentNode.after(m); }
    m.textContent = $('coCode').value.trim() ? 'Promo codes are checked when you pay.' : 'Type a promo code first.'; });
  /* front end only: the developer connects Pay to Stripe (Payment Element or a Payment Link) */
  $('coPayBtn').addEventListener('click', () => {
    let ok = true;
    ['coName', 'coEmail', 'coAddr', 'coCity', 'coPost'].forEach(id => { const el = $(id), good = id === 'coEmail' ? /^\S+@\S+\.\S+$/.test(el.value) : id === 'coPost' ? /^\d{4}$/.test(el.value) : !!el.value.trim();
      el.parentNode.classList.toggle('bad', !good); if (!good) ok = false; });
    if (!ok) { const b = document.querySelector('.co-fld.bad input'); b && b.focus(); return; }
    $('coDone').hidden = false;
  });
  $('coForm').addEventListener('input', e => { const f = e.target.closest('.co-fld'); if (f) f.classList.remove('bad'); });
})();
'''

def build(dest):
    import json
    t = (SITE / 'doshcoin.html').read_text()
    t = re.sub(r'<title>.*?</title>', '<title>Checkout — Dosh Capital</title>', t, count=1)
    t = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="Secure checkout for Dosh Capital memberships and trading robots.">', t, count=1)
    a, b = t.index('<main>'), t.index('</main>') + len('</main>')
    old = t[a:b]; k2 = old.index('<div id="signinOverlay"')
    t = t[:a] + MAIN.replace('</main>', old[k2:-len('</main>')] + '</main>') + t[b:]
    js = JS.replace('__ICONS__', json.dumps({**{k: ic(I[k], 24, 1.6) for k in ('crown', 'robot', 'chart')}, **dict(zip(('bots', 'd1', 'd0', 'mkt', 'prop'), PM))}))
    k = t.rindex('</body>')
    t = t[:k] + f'<style>{CSS}</style>\n<script>{js}</script>\n' + t[k:]
    pathlib.Path(dest).write_text(t)
    print('wrote', dest, len(t))

build(sys.argv[1] if len(sys.argv) > 1 else OUT)
