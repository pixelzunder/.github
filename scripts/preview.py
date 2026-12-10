#!/usr/bin/env python3
"""Write preview/index.html: the four README variants side by side as GitHub would show them,
with a light/dark switch and a motion switch. Run scripts/build.py first.

Usage: python3 -I scripts/preview.py
"""
import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402

OUT = build.PREVIEW / "index.html"


def img(name, alt, width=None, href=None):
    style = f' style="width:{width}"' if width else ""
    tag = f'<img data-n="{name}" alt="{html.escape(alt)}"{style}>'
    return f'<a href="{href}" target="_blank" rel="noopener">{tag}</a>' if href else tag


def readme_html():
    hero = f"<p>{img(build.HERO, build.HERO_ALT)}</p>"
    tiles = "".join(img(p["slug"], f'{p["noun"]} {p["verb"]}', "32%") for p in build.PRINCIPLES)
    cards = ["".join(img(r["slug"], r["title"], "49%", r["href"]) for r in build.REFERENCES[i:i + 2]) for i in (0, 2)]
    return f"""
{hero}
<h3>Schön, dass du hier bist.</h3>
<p>Wir sind Pixelzunder aus OWL und dem Osnabrücker Land. Wir bauen Software und KI für den Mittelstand, von der ersten Idee bis zum laufenden Betrieb. Du hast einen festen Ansprechpartner pro Vorhaben. Auf Wunsch betreiben wir dein System auch und übernehmen die Verantwortung dafür. Verarbeitet wird in der EU.</p>
<p class="row">{tiles}</p>
<h3>Woran wir gerade bauen</h3>
<p class="row">{cards[0]}</p>
<p class="row">{cards[1]}</p>
<p>Unsere Repositories sind privat, weil sie unseren Kunden gehören. Hier zeigen wir, was öffentlich sein darf.</p>
<p>{img("contact", "Lass uns reden", href="https://pixelzunder.de")}</p>
<p><sub>Pixelzunder GmbH · Schloß Holte-Stukenbrock · gegründet von <a href="https://github.com/carhensi">Carsten Hensiek</a> und <a href="https://github.com/renphi">Philipp Renerig</a> · <a href="https://www.linkedin.com/company/pixelzunder/">LinkedIn</a> · <a href="https://pixelzunder.de">pixelzunder.de</a></sub></p>
"""


def page():
    panels = (f'<div class="gh"><div class="gh-head"><span class="gh-ava"></span><div><strong>pixelzunder</strong>'
              f'<span>Software und KI für den Mittelstand · OWL &amp; Osnabrücker Land</span></div></div>'
              f'<div class="readme"><div class="readme-label">pixelzunder/.github/profile/README.md</div>'
              f'<div class="md">{readme_html()}</div></div></div>')
    return f"""<title>Pixelzunder GitHub-Profil</title>
<meta name="claude:viewport-fit-sides" content="cover">
<style>
/* Layout: a toolbar, then the README inside a GitHub-like org page; the frame follows the chosen theme. */
:root {{
  --bg:#f6f1ea; --fg:#2a2a2a; --muted:#6e6862; --line:#e4d9cb; --red:#e6312f; --ink:#2a2a2a;
  --gh-bg:#ffffff; --gh-fg:#1f2328; --gh-muted:#59636e; --gh-line:#d1d9e0; --gh-link:#0969da;
  --sans:Inter,'Inter Variable',-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;
}}
:root[data-frame="dark"] {{ --gh-bg:#0d1117; --gh-fg:#f0f6fc; --gh-muted:#9198a1; --gh-line:#30363d; --gh-link:#4493f8; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#101010; --fg:#f5f5f5; --muted:#a3a3a3; --line:#2c2c2c; --ink:#f5f5f5; color-scheme:dark }} }}
:root[data-theme="dark"] {{ --bg:#101010; --fg:#f5f5f5; --muted:#a3a3a3; --line:#2c2c2c; --ink:#f5f5f5; color-scheme:dark }}
body {{ background:var(--bg); color:var(--fg); font-family:var(--sans); }}
.wrap {{ max-width:1010px; margin:0 auto; padding-block:28px 64px;
  padding-left:max(16px, env(safe-area-inset-left, 0px)); padding-right:max(16px, env(safe-area-inset-right, 0px)); }}
header.top {{ display:flex; flex-wrap:wrap; gap:16px 24px; align-items:end; justify-content:space-between; margin-bottom:20px }}
h1 {{ font-size:26px; letter-spacing:-.02em; margin:0; font-weight:800; text-wrap:balance }}
h1 i {{ font-style:normal; color:var(--red) }}
.sub {{ color:var(--muted); margin:6px 0 0; max-width:60ch; line-height:1.5 }}
.switches {{ display:flex; gap:8px; flex-wrap:wrap }}
.seg {{ display:inline-flex; border:1px solid var(--line); border-radius:999px; padding:3px; gap:2px }}
.seg button {{ font:inherit; font-size:13px; border:0; background:none; color:var(--muted); padding:6px 12px; border-radius:999px; cursor:pointer }}
.seg button[aria-pressed="true"] {{ background:var(--ink); color:var(--bg) }}
  border:1px solid var(--line); background:none; color:var(--fg); padding:8px 14px; border-radius:10px }}
button:focus-visible {{ outline:2px solid var(--red); outline-offset:2px }}
.gh {{ background:var(--gh-bg); color:var(--gh-fg); border:1px solid var(--line); border-radius:14px; overflow:hidden }}
.gh-head {{ display:flex; gap:14px; align-items:center; padding:18px 22px; border-bottom:1px solid var(--gh-line) }}
.gh-head div {{ display:flex; flex-direction:column; gap:2px; min-width:0 }}
.gh-head span {{ color:var(--gh-muted); font-size:13px }}
.gh-ava {{ width:44px; height:44px; flex:none; border-radius:10px; border:1px solid var(--gh-line);
  background:var(--gh-bg) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='235 90 144 144'%3E%3Cpath fill='%23e6312f' d='M280.3 180.9h44.4v46.6h-44.4zm29-43.4h30.9v32.4h-30.9zM274 125.6h22.8v23.9H274zm36.5-29.1h17.6V115h-17.6z'/%3E%3C/svg%3E") center/26px no-repeat }}
.readme {{ margin:20px; border:1px solid var(--gh-line); border-radius:8px }}
.readme-label {{ font:12px ui-monospace,SFMono-Regular,Menlo,monospace; color:var(--gh-muted); padding:10px 16px; border-bottom:1px solid var(--gh-line) }}
.md {{ padding:8px 24px 20px; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif; font-size:15px; line-height:1.5 }}
.md h3 {{ font-size:1.25em; margin:24px 0 12px }}
.md p {{ margin:0 0 16px; min-width:0 }}
.md a {{ color:var(--gh-link) }}
.md img {{ max-width:100%; vertical-align:top }}
.md .row {{ display:flex; gap:2%; flex-wrap:wrap }}
.md code {{ font-size:85% }}
@media (max-width:560px) {{ .readme {{ margin:10px }} .md {{ padding:4px 12px 14px }} }}
</style>
<div class="wrap">
  <header class="top">
    <div>
      <h1>GitHub-Profil für pixelzunder<i>.</i></h1>
      <p class="sub">So sieht das Org-README auf github.com/pixelzunder aus, in hell und dunkel.</p>
    </div>
    <div class="switches">
      <div class="seg" role="group" aria-label="GitHub-Theme">
        <button type="button" id="th-light" data-frame="light">Hell</button>
        <button type="button" id="th-dark" data-frame="dark">Dunkel</button>
      </div>
      <div class="seg" role="group" aria-label="Animation">
        <button type="button" id="mo-on" data-motion="on">Animiert</button>
        <button type="button" id="mo-off" data-motion="off">Statisch</button>
      </div>
    </div>
  </header>
  {panels}
</div>
<script>
(function () {{
  var state = {{ frame: matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light', motion: 'on' }};
  try {{ var s = JSON.parse(localStorage.getItem('pxz-gh-preview-2') || '{{}}'); Object.assign(state, s); }} catch (e) {{}}
  function render() {{
    document.documentElement.setAttribute('data-frame', state.frame);
    var dir = state.motion === 'on' ? 'assets' : 'static';
    document.querySelectorAll('img[data-n]').forEach(function (im) {{
      var src = dir + '/' + im.dataset.n + '-' + state.frame + '.svg';
      if (im.getAttribute('src') !== src) im.setAttribute('src', src);
    }});
    document.querySelectorAll('[data-frame]').forEach(function (b) {{ if (b.tagName === 'BUTTON') b.setAttribute('aria-pressed', b.dataset.frame === state.frame); }});
    document.querySelectorAll('[data-motion]').forEach(function (b) {{ b.setAttribute('aria-pressed', b.dataset.motion === state.motion); }});
    try {{ localStorage.setItem('pxz-gh-preview-2', JSON.stringify(state)); }} catch (e) {{}}
  }}
  document.addEventListener('click', function (e) {{
    var b = e.target.closest('button'); if (!b) return;
    if (b.dataset.frame) state.frame = b.dataset.frame;
    if (b.dataset.motion) state.motion = b.dataset.motion;
    render();
  }});
  render();
}})();
</script>
"""


if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(page())
    print(OUT)
