#!/usr/bin/env python3
"""
build_gallery.py — render a self-contained review gallery from a manifest.

Consumes:
  --manifest  manifest.json   (from gen_poses.py; may be edited by hand)
  --imgdir    DIR             folder of "<id>_<name>.jpg" web images
  --findings  findings.json   OPTIONAL: {"summary":[{sev,title,body,refs}...],
                                          "tags":{"<id>":"crit|warn|good"}}
  --out       gallery.html
  --title     "..."           optional; defaults to "<asset> — 3D Asset Review"
  --date      "27 Jul 2026"   optional; defaults to today

Each image is embedded as a base64 data URI, so the page is fully offline /
shareable. Sections come from the manifest (order preserved); severity chips and
the findings summary come from findings.json (omit it for a neutral gallery).
"""
import argparse, base64, datetime, html, json, os, sys

SEV_LABEL = {"crit": "Critical", "warn": "Needs work", "good": "Looks good"}

CSS = """
:root{
  --bg:#141010;--surface:#1E1817;--surface-2:#26201E;--ink:#EFE7DD;--ink-soft:#B3A79B;
  --line:#342B28;--accent:#C6303F;--accent-soft:#E0596A;--crit:#E24A56;--warn:#D69A3A;--good:#63B18C;
  --shadow:0 1px 2px rgba(0,0,0,.4),0 8px 24px rgba(0,0,0,.35);
  --serif:Georgia,'Iowan Old Style','Times New Roman',serif;
  --sans:system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;
  --mono:ui-monospace,'SF Mono',Menlo,Consolas,monospace;--maxw:1180px;}
@media (prefers-color-scheme:light){:root{
  --bg:#F5F2EC;--surface:#FFFFFF;--surface-2:#EFEAE1;--ink:#1C1614;--ink-soft:#6A5F55;
  --line:#E2DACC;--accent:#8E1A2B;--accent-soft:#B23A48;--crit:#A01B2D;--warn:#9B6A16;--good:#3E7A5E;
  --shadow:0 1px 2px rgba(60,40,30,.08),0 10px 28px rgba(60,40,30,.10);}}
:root[data-theme="dark"]{
  --bg:#141010;--surface:#1E1817;--surface-2:#26201E;--ink:#EFE7DD;--ink-soft:#B3A79B;
  --line:#342B28;--accent:#C6303F;--accent-soft:#E0596A;--crit:#E24A56;--warn:#D69A3A;--good:#63B18C;
  --shadow:0 1px 2px rgba(0,0,0,.4),0 8px 24px rgba(0,0,0,.35);}
:root[data-theme="light"]{
  --bg:#F5F2EC;--surface:#FFFFFF;--surface-2:#EFEAE1;--ink:#1C1614;--ink-soft:#6A5F55;
  --line:#E2DACC;--accent:#8E1A2B;--accent-soft:#B23A48;--crit:#A01B2D;--warn:#9B6A16;--good:#3E7A5E;
  --shadow:0 1px 2px rgba(60,40,30,.08),0 10px 28px rgba(60,40,30,.10);}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--sans);line-height:1.55;-webkit-font-smoothing:antialiased}
.wrap{max-width:var(--maxw);margin:0 auto;padding:0 24px}
a{color:var(--accent);text-underline-offset:2px}
header.top{border-bottom:1px solid var(--line);background:linear-gradient(180deg,var(--surface-2),transparent)}
.eyebrow{font-family:var(--mono);font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-soft);display:flex;flex-wrap:wrap;gap:6px 14px;margin:0 0 14px}
h1{font-family:var(--serif);font-weight:600;font-size:clamp(30px,5vw,52px);line-height:1.05;margin:0;letter-spacing:-.01em;text-wrap:balance}
h1 .accent{color:var(--accent)}
.lede{max-width:64ch;color:var(--ink-soft);font-size:17px;margin:16px 0 0}
.top-inner{padding:46px 0 40px}
.findings{padding:38px 0 8px}
.sec-label{font-family:var(--mono);font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--ink-soft);margin:0 0 18px;display:flex;align-items:center;gap:12px}
.sec-label::after{content:"";height:1px;background:var(--line);flex:1}
.find-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px}
.find{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:18px 18px 16px;box-shadow:var(--shadow);position:relative;overflow:hidden}
.find::before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:var(--sev)}
.find[data-sev="crit"]{--sev:var(--crit)}.find[data-sev="warn"]{--sev:var(--warn)}.find[data-sev="good"]{--sev:var(--good)}
.find h3{font-family:var(--serif);font-weight:600;font-size:19px;margin:2px 0 8px;padding-left:8px}
.find p{margin:0 0 12px;font-size:14.5px;color:var(--ink-soft);padding-left:8px}
.find .refs{font-family:var(--mono);font-size:12px;color:var(--ink-soft);padding-left:8px}
.chip{display:inline-flex;align-items:center;gap:7px;font-family:var(--mono);font-size:11px;letter-spacing:.06em;text-transform:uppercase;padding:4px 9px;border-radius:100px;border:1px solid var(--sev);color:var(--sev);background:color-mix(in srgb,var(--sev) 12%,transparent)}
.chip .dot{width:7px;height:7px;border-radius:50%;background:var(--sev)}
.find .chip{margin-left:8px}
.legend{display:flex;flex-wrap:wrap;gap:10px 18px;margin:22px 0 4px;padding-left:2px}
.legend span{display:inline-flex;align-items:center;gap:8px;font-size:13px;color:var(--ink-soft)}
.legend i{width:10px;height:10px;border-radius:50%;display:inline-block}
main{padding:14px 0 40px}
section.gal{padding:34px 0 6px}
.gal-head{margin:0 0 20px}
.gal-head h2{font-family:var(--serif);font-weight:600;font-size:clamp(22px,3vw,30px);margin:0;display:flex;align-items:baseline;gap:14px;text-wrap:balance}
.gal-head .num{font-family:var(--mono);font-size:14px;color:var(--accent);font-weight:400}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px}
figure.shot{margin:0;background:var(--surface);border:1px solid var(--line);border-radius:12px;overflow:hidden;box-shadow:var(--shadow);cursor:zoom-in;transition:transform .18s ease,border-color .18s ease}
figure.shot:hover{transform:translateY(-3px);border-color:var(--accent-soft)}
figure.shot:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
figure.shot .imgwrap{position:relative;background:#0b0b0d;aspect-ratio:2008/1171;overflow:hidden}
figure.shot img{width:100%;height:100%;object-fit:cover;display:block}
figcaption{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:11px 13px 12px;font-size:13.5px;color:var(--ink)}
figcaption .cap{display:flex;align-items:center;gap:9px;min-width:0}
figcaption .idx{font-family:var(--mono);font-size:11px;color:var(--ink-soft);flex:none}
figcaption .txt{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.tag{flex:none;font-family:var(--mono);font-size:10px;letter-spacing:.05em;text-transform:uppercase;padding:3px 7px;border-radius:100px;color:var(--sev);border:1px solid var(--sev);background:color-mix(in srgb,var(--sev) 12%,transparent)}
figure.shot[data-sev="crit"]{--sev:var(--crit)}figure.shot[data-sev="warn"]{--sev:var(--warn)}figure.shot[data-sev="good"]{--sev:var(--good)}
footer{border-top:1px solid var(--line);padding:28px 0 46px;color:var(--ink-soft);font-size:13px}
footer .mono{font-family:var(--mono);font-size:12px}
.lb{position:fixed;inset:0;background:rgba(8,6,6,.92);display:none;z-index:50;flex-direction:column;align-items:center;justify-content:center;padding:24px}
.lb.open{display:flex}
.lb img{max-width:96vw;max-height:82vh;border-radius:8px;box-shadow:0 20px 60px rgba(0,0,0,.6)}
.lb .lbcap{color:#EFE7DD;font-size:14px;margin-top:14px;font-family:var(--mono);text-align:center}
.lb button{position:absolute;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.18);color:#fff;width:46px;height:46px;border-radius:50%;font-size:20px;cursor:pointer;display:flex;align-items:center;justify-content:center;transition:background .15s}
.lb button:hover{background:rgba(255,255,255,.18)}
.lb .close{top:20px;right:20px}.lb .prev{left:20px;top:50%;transform:translateY(-50%)}.lb .next{right:20px;top:50%;transform:translateY(-50%)}
.lb button:focus-visible{outline:2px solid var(--accent-soft);outline-offset:2px}
@media (max-width:560px){.lb .prev{left:10px}.lb .next{right:10px}}
@media (prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
"""


def esc(s):
    return html.escape(str(s), quote=True)


def datauri(path):
    with open(path, "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode("ascii")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--imgdir", required=True)
    ap.add_argument("--findings", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default=None)
    ap.add_argument("--date", default=None)
    a = ap.parse_args()

    man = json.load(open(a.manifest, encoding="utf-8"))
    asset = man.get("asset", {})
    findings = json.load(open(a.findings, encoding="utf-8")) if a.findings else {}
    tags = findings.get("tags", {})
    summary = findings.get("summary", [])
    date = a.date or datetime.date.today().strftime("%d %b %Y")
    title = a.title or f"{asset.get('name','Asset')} — 3D Asset Review"

    # group shots by section (manifest order)
    order = man.get("sections") or []
    for s in man["shots"]:
        if s["section"] not in order:
            order.append(s["section"])
    by_sec = {sec: [] for sec in order}
    for s in man["shots"]:
        by_sec[s["section"]].append(s)

    lb_caps, sections_html, missing = [], [], []
    sec_num = 0
    for sec in order:
        shots = by_sec.get(sec, [])
        if not shots:
            continue
        sec_num += 1
        cards = []
        for s in shots:
            base = f"{s['id']}_{s['name']}"
            img_path = os.path.join(a.imgdir, base + ".jpg")
            if not os.path.exists(img_path):
                missing.append(base)
                continue
            src = datauri(img_path)
            sev = tags.get(s["id"]) or s.get("sev")
            sev_attr = f' data-sev="{sev}"' if sev else ""
            tag_html = f'<span class="tag">{esc(SEV_LABEL[sev])}</span>' if sev else ""
            capfull = f"{s['id']} · {sec} — {s['label']}"
            i = len(lb_caps); lb_caps.append(capfull)
            cards.append(
                f'<figure class="shot"{sev_attr} tabindex="0" role="button" '
                f'aria-label="{esc(capfull)}" data-i="{i}">'
                f'<div class="imgwrap"><img loading="lazy" src="{src}" alt="{esc(capfull)}"></div>'
                f'<figcaption><span class="cap"><span class="idx">{esc(s["id"])}</span>'
                f'<span class="txt">{esc(s["label"])}</span></span>{tag_html}</figcaption></figure>'
            )
        if not cards:
            continue
        sections_html.append(
            f'<section class="gal"><div class="wrap"><div class="gal-head">'
            f'<h2><span class="num">{sec_num:02d}</span>{esc(sec)}</h2></div>'
            f'<div class="grid">{"".join(cards)}</div></div></section>'
        )

    if missing:
        print("WARN missing images: " + ", ".join(missing), file=sys.stderr)

    if summary:
        cards = "".join(
            f'<div class="find" data-sev="{esc(f["sev"])}"><h3>{esc(f["title"])}'
            f'<span class="chip"><span class="dot"></span>{esc(SEV_LABEL[f["sev"]])}</span></h3>'
            f'<p>{esc(f["body"])}</p><div class="refs">{esc(f.get("refs",""))}</div></div>'
            for f in summary)
        legend = (
            '<div class="legend">'
            '<span><i style="background:var(--crit)"></i>Critical — fix before sign-off</span>'
            '<span><i style="background:var(--warn)"></i>Needs work</span>'
            '<span><i style="background:var(--good)"></i>Looks good</span></div>')
        findings_block = (
            f'<div class="wrap"><section class="findings">'
            f'<p class="sec-label">Summary of findings</p>'
            f'<div class="find-grid">{cards}</div>{legend}</section></div>')
    else:
        findings_block = (
            '<div class="wrap"><section class="findings">'
            '<p class="sec-label">Summary of findings</p>'
            '<div class="find"><p>No findings recorded yet — review the frames below and add them to '
            '<span class="mono">findings.json</span>, then rebuild.</p></div></section></div>')

    n = len(lb_caps)
    eyebrow = " ".join(
        f"<span>{esc(v)}</span>" for v in [
            asset.get("engine", ""), (f"Level · {asset['level']}" if asset.get("level") else ""),
            (f"Actor · “{asset['name']}”" if asset.get("name") else ""),
            asset.get("mesh", ""), date] if v)
    lede = (f"{n} studio captures of <b>{esc(asset.get('name','the asset'))}</b> — a full orbit plus close-ups of "
            "every component — for judging the modelling and texture work. Lighting was held constant and editor "
            "overlays removed. Click any frame to enlarge; use the arrow keys to step through.")

    HEAD = (f"<title>{esc(title)}</title>"
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<style>{CSS}</style>")

    BODY = f"""
<header class="top"><div class="wrap top-inner">
  <p class="eyebrow">{eyebrow}</p>
  <h1>{esc(asset.get('name','Asset'))} &mdash; <span class="accent">3D Asset Review</span></h1>
  <p class="lede">{lede}</p>
</div></header>
{findings_block}
<main>{''.join(sections_html)}</main>
<footer><div class="wrap"><p>Generated by the <span class="mono">asset-review</span> pipeline from
  in-editor MCP viewport captures. Full-resolution PNGs live alongside this page.</p></div></footer>
<div class="lb" id="lb" aria-hidden="true" role="dialog" aria-modal="true" aria-label="Image viewer">
  <button class="close" id="lbClose" aria-label="Close">&times;</button>
  <button class="prev" id="lbPrev" aria-label="Previous">&#8249;</button>
  <button class="next" id="lbNext" aria-label="Next">&#8250;</button>
  <img id="lbImg" alt=""><div class="lbcap" id="lbCap"></div>
</div>
<script>
(function(){{
  var caps={json.dumps(lb_caps)};
  var figs=Array.prototype.slice.call(document.querySelectorAll('figure.shot img'));
  var lb=document.getElementById('lb'),img=document.getElementById('lbImg'),
      cap=document.getElementById('lbCap'),cur=0,lastFocus=null;
  function show(i){{cur=(i+caps.length)%caps.length;img.src=figs[cur].src;img.alt=caps[cur];cap.textContent=caps[cur];}}
  function open(i){{lastFocus=document.activeElement;show(i);lb.classList.add('open');lb.setAttribute('aria-hidden','false');document.getElementById('lbClose').focus();}}
  function close(){{lb.classList.remove('open');lb.setAttribute('aria-hidden','true');img.src='';if(lastFocus)lastFocus.focus();}}
  document.querySelectorAll('figure.shot').forEach(function(f){{
    var i=+f.getAttribute('data-i');
    f.addEventListener('click',function(){{open(i);}});
    f.addEventListener('keydown',function(e){{if(e.key==='Enter'||e.key===' '){{e.preventDefault();open(i);}}}});
  }});
  document.getElementById('lbClose').addEventListener('click',close);
  document.getElementById('lbPrev').addEventListener('click',function(){{show(cur-1);}});
  document.getElementById('lbNext').addEventListener('click',function(){{show(cur+1);}});
  lb.addEventListener('click',function(e){{if(e.target===lb)close();}});
  document.addEventListener('keydown',function(e){{if(!lb.classList.contains('open'))return;
    if(e.key==='Escape')close();else if(e.key==='ArrowRight')show(cur+1);else if(e.key==='ArrowLeft')show(cur-1);}});
}})();
</script>"""

    with open(a.out, "w", encoding="utf-8") as f:
        f.write(HEAD + BODY)
    print(f"wrote {a.out}: {n} images, {sec_num} sections, {os.path.getsize(a.out)} bytes"
          + (f", {len(missing)} MISSING" if missing else ""), file=sys.stderr)


if __name__ == "__main__":
    main()
