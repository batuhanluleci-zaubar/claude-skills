// node check.mjs <url or file.html> [folder for pictures]   Opens the page in its own headless Chrome at four widths, light and dark, and answers
// the part of the gate (references/gate.md) that a machine can decide. Ends with 0: no NO, 1: at least one, 2: could not look.
import { spawn } from 'node:child_process'
import { existsSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'
const [target, out = 'check-pictures'] = process.argv.slice(2)
if (!target) { console.log('usage: node check.mjs <url or file.html> [folder]'); process.exit(2) }
const url = /^https?:/.test(target) ? target : pathToFileURL(resolve(target)).href
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const chromes = [process.env.CHROME, '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', 'C:/Program Files/Google/Chrome/Application/chrome.exe', '/usr/bin/google-chrome', '/usr/bin/chromium']
const chrome = chromes.find((c) => c && existsSync(c)); if (!chrome) { console.log('no Chrome found; set CHROME'); process.exit(2) }

// our colours (references/tokens.md); a page may leave them out, not add to them
const ours = 'ffffff f2f4f8 dfe4ec 141d2b 586476 2459d6 1d7a4d 8a5200 b3261e 1b1b1c 0b1018 151c28 273142 eef2f8 9aa7ba 8fb0ff 6fd3a0 f0b863 ff968b 38383a f1f1f2 b3b3b8'.split(' ')

// runs in the page
const probe = (want, ours) => {
  const found = [], notes = [], add = (kind, what) => found.push(`${kind}: ${what}`), note = (n, what) => notes.push(`${n}|${what}`), say = (e) => (e.getAttribute('aria-label') || e.textContent || e.id || e.tagName).trim().replace(/\s+/g, ' ').slice(0, 40)
  const pen = document.createElement('canvas').getContext('2d', { willReadFrequently: true })
  const rgba = (c) => { pen.clearRect(0, 0, 1, 1); pen.fillStyle = c; pen.fillRect(0, 0, 1, 1); const d = pen.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255] }
  const lum = (c) => { const v = c.slice(0, 3).map((x) => { x /= 255; return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4 }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2] }
  const over = (a, b) => [0, 1, 2].map((i) => a[i] * a[3] + b[i] * (1 - a[3])).concat(1)
  const ground = (e) => { const list = []; for (let p = e; p; p = p.parentElement) { const s = getComputedStyle(p); if (s.backgroundImage !== 'none') return null; const c = rgba(s.backgroundColor); if (c[3]) list.push(c); if (c[3] === 1) break } return list.reverse().reduce((b, c) => over(c, b), [255, 255, 255, 1]) }
  // what the eye gets: each parent lays its ground, and one that is half transparent fades its whole inside, words too
  const seen = (e) => {
    let chain = []; for (let p = e; p; p = p.parentElement) chain.unshift(getComputedStyle(p))
    // a picture or gradient below: its colour is not known, but a full ground above it covers it
    const under = chain.findLastIndex((s) => s.backgroundImage !== 'none'), base = ground(document.body) ?? [255, 255, 255, 1]
    if (under >= 0) { chain = chain.slice(under + 1); if (!chain.some((s) => rgba(s.backgroundColor)[3] === 1)) return null }
    const mix = (a, b, o) => [0, 1, 2].map((i) => a[i] * o + b[i] * (1 - o)).concat(1)
    const go = (i, base) => { const s = chain[i], g = over(rgba(s.backgroundColor), base), [t, u] = i === chain.length - 1 ? [over(rgba(s.color), g), g] : go(i + 1, g), o = +s.opacity; return [mix(t, base, o), mix(u, base, o)] }
    return go(0, base)
  }
  let drawn = 0, onPicture = 0
  const filled = [], hex = (c) => c.slice(0, 3).map((v) => v.toString(16).padStart(2, '0')).join(''), buttons = []
  const near = (c) => ours.some((o) => [0, 2, 4].every((i) => Math.abs(parseInt(o.slice(i, i + 2), 16) - c[i / 2]) < 3))
  const colour = (c, what, e) => { const v = rgba(c); if (v[3] === 1 && !near(v)) add('colour not ours', `#${hex(v)} (${what}) "${say(e)}"`) }
  // a sign can be small and its place for the finger large, by a ::before or ::after around it
  const reach = (e, h) => Math.max(h, ...['::before', '::after'].map((p) => { const s = getComputedStyle(e, p); return s.content !== 'none' && s.position === 'absolute' ? parseFloat(s.height) || 0 : 0 }))
  for (const e of document.querySelectorAll('body *')) {
    if (!e.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue
    const r = e.getBoundingClientRect(), s = getComputedStyle(e); if (r.width < 2 || r.height < 2 || r.right <= 0 || r.bottom + scrollY <= 0) continue
    if ([...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()) && !e.closest('script,style')) {
      const px = parseFloat(s.fontSize)
      colour(e.closest('svg') ? s.fill : s.color, 'text', e); if (px < 31.5 && ![13, 14, 16, 20, 28].some((v) => Math.abs(v - px) < .6)) add('size not ours', `${+px.toFixed(1)} "${say(e)}"`)
      const own = [...e.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join(' '), odd = own.match(/\b(json|api|sha\d*|rig|rigged|groom|gnm|retarget\w*|topology|vertex|vertices|polygons?|pipeline|mesh|shader|null|localhost|stage \d+|step \d+ ?\/ ?\d+|exit code|error \d+|0x[0-9a-f]+|http \d+)\b|\b[\w-]+\.(py|json|fbx|glb|obj|log|blend|uasset|mjs|js)\b|(^|\s)~?\/\w+\/\w+/i)
      if (odd) add('engineering word', `"${odd[0].trim()}" in "${say(e)}"`)
      if (px < 13) add('text under 13 px', `${px} "${say(e)}"`)
      if (e.closest('svg')) drawn++ // lies on a drawn shape, whose colour a parent does not know
      else if (!e.closest('[disabled],[aria-disabled=true]')) { const both = seen(e); if (!both) onPicture++; else { const [a, b] = both.map(lum), k = (Math.max(a, b) + .05) / (Math.min(a, b) + .05); if (k < (px >= 24 || (px >= 18.66 && s.fontWeight >= 700) ? 3 : 4.5)) add('contrast', `${k.toFixed(1)} "${say(e)}"`) } }
      if (/hidden|clip/.test(s.overflowX) && e.scrollWidth > e.clientWidth + 1) add('cut', `"${say(e)}"`)
      if (/[–—]/.test([...e.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join(''))) add('dash', `"${say(e)}"`)
    }
    if (e.matches('a[href],button,select,input:not([type=hidden]),summary,textarea,[role=button],[tabindex="0"]')) {
      const box = (e.matches('input') && e.closest('label') || e).getBoundingClientRect(), inline = e.matches('a') && s.display === 'inline' && e.closest('p,li,td')
      if (reach(e, box.height) < 43.5 && !inline) add('target under 44', `"${Math.round(box.width)}x${Math.round(box.height)} ${say(e)}"`)
      if (!(e.getAttribute('aria-label') || e.getAttribute('aria-labelledby') || e.title || e.textContent.trim() || e.labels?.length || e.querySelector('img[alt]:not([alt=""])'))) add('no name', `"${e.outerHTML.slice(0, 60).replace(/"/g, '')}"`)
      const c = rgba(s.backgroundColor); if (c[3] > .9 && Math.max(...c.slice(0, 3)) - Math.min(...c.slice(0, 3)) > 60 && e.matches('a,button,[role=button]') && box.width >= 60 && box.height >= 30 && e.textContent.trim() && !e.closest('[role=img],svg')) { filled.push(say(e)); buttons.push(e) }
    }
    colour(s.backgroundColor, 'ground', e); if (parseFloat(s.borderTopWidth) && s.borderTopStyle !== 'none') colour(s.borderTopColor, 'line', e)
    const round = parseFloat(s.borderTopLeftRadius); if (round && !/%/.test(s.borderTopLeftRadius) && ![2, 8, 12, 28].includes(round) && round < Math.min(r.width, r.height) / 2) add('corner not ours', `${round} "${say(e)}"`)
    if (e.tagName === 'IMG' && !(e.complete && e.naturalWidth)) add('picture not loaded', (decodeURI(e.currentSrc || e.src).split('/').slice(-2).join('/') || say(e)).slice(-70))
    if (/gradient/.test(s.backgroundImage)) add('gradient', e.className || e.tagName)
    // a hard ring or a line is drawn with box-shadow too; only a soft one is a shadow
    if (s.boxShadow !== 'none' && s.boxShadow.split(/,(?![^(]*\))/).some((x) => parseFloat(x.replace(/rgba?\([^)]*\)|#\w+|color\([^)]*\)/g, '').trim().split(/\s+/)[2]) > 0) && s.position !== 'fixed' && !e.closest('dialog,[role=dialog]')) add('shadow', e.className || e.tagName)
  }
  // "a view" is what stands on the screen at once: two filled buttons a screen apart do not fight
  const tops = buttons.map((e) => e.getBoundingClientRect().top), pair = tops.flatMap((a, i) => tops.map((b, k) => [i, k, Math.abs(a - b)])).find(([i, k, d]) => i < k && d < innerHeight * .8)
  if (pair) add('more than one filled button', `"${filled[pair[0]]}" and "${filled[pair[1]]}"`)
  for (const v of document.querySelectorAll('video')) if (!v.paused) note(7, `a film plays by itself${v.loop ? ', again and again' : ''}: only our own result may, with a pause button`)
  for (const e of document.querySelectorAll('body *')) if (/auto|scroll/.test(getComputedStyle(e).overflowX) && e.scrollWidth > e.clientWidth + 8 && e.clientWidth > 40 && e.checkVisibility()) note(8, `${e.scrollWidth - e.clientWidth} px of a ${e.tagName.toLowerCase()} are only seen by pushing it sideways: "${say(e)}"`)
  if (onPicture) note(6, `words on a picture or gradient, not measured: ${onPicture}`)
  if (drawn) note(6, `words inside drawings, not measured: ${drawn}`)
  const screens = document.scrollingElement.scrollHeight / innerHeight; if (screens > 6) note(11, `${Math.round(screens)} screens long: does the answer stand in the first?`)
  if (want < 500 && buttons.length) { const bar = [...document.querySelectorAll('body *')].filter((e) => getComputedStyle(e).position === 'fixed').map((e) => e.getBoundingClientRect()).filter((b) => b.width > want * .9 && b.height < 200 && b.bottom > innerHeight - 2 && b.top > innerHeight / 2), end = Math.min(innerHeight, ...bar.map((b) => b.top)), b = buttons[0].getBoundingClientRect(); if (b.bottom > end + 1) add('main deed below the first screen', `"${say(buttons[0])}" ends at ${Math.round(b.bottom)}, the screen at ${Math.round(end)}`) }
  if (!document.getAnimations) add('not checked', 'loops'); else for (const a of document.getAnimations()) if (a.effect?.getComputedTiming().iterations === Infinity) add('loop', a.animationName || a.effect.target?.className || 'animation')
  if (document.documentElement.scrollWidth > want + 1) add('scrolls sideways', `${document.documentElement.scrollWidth} in ${want}`)
  if (!document.querySelector('meta[name=viewport]')) add('no viewport', 'a phone shows the page 980 px wide and shrinks it; add <meta name="viewport" content="width=device-width, initial-scale=1">')
  const h1 = document.querySelectorAll('h1').length; if (h1 !== 1) add('h1', String(h1)); if (!document.documentElement.lang) add('no lang', 'html')
  if (/undefined|NaN|\[object/.test(document.body.innerText)) add('broken text', document.body.innerText.match(/.{0,20}(undefined|NaN|\[object).{0,10}/)[0])
  const g = ground(document.body) ?? []; if (g.length && !near(g.map(Math.round))) add('colour not ours', `#${hex(g.map(Math.round))} (the page itself)`)
  return { found: [...new Set(found)], notes: [...new Set(notes)], ground: g.slice(0, 3).map(Math.round).join() }
}

const home = mkdtempSync(join(tmpdir(), 'zaubar-check-')); mkdirSync(out, { recursive: true })
const run = spawn(chrome, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${home}`, '--no-first-run', '--hide-scrollbars', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] })
let code = 0
try {
  const at = await new Promise((yes, no) => { let t = ''; run.stderr.on('data', (d) => { t += d; const m = t.match(/ws:\/\/[^/]+/); if (m) yes(m[0].replace('ws', 'http')) }); setTimeout(() => no(new Error('Chrome did not start')), 20000).unref() })
  const views = [1440, 1024, 768, 390].flatMap((w) => ['light', 'dark'].map((d) => [w, { 1440: 900, 1024: 768, 768: 1024, 390: 844 }[w], d]))
  // each view in a window of its own: a tab behind another one does not draw its pictures
  const boss = new WebSocket((await (await fetch(`${at}/json/version`)).json()).webSocketDebuggerUrl); await new Promise((r) => { boss.onopen = r }); let asked = 0
  const fresh = () => new Promise((yes) => { const id = ++asked, got = (m) => { const x = JSON.parse(m.data); if (x.id === id) { boss.removeEventListener('message', got); yes(x.result.targetId) } }; boss.addEventListener('message', got); boss.send(JSON.stringify({ id, method: 'Target.createTarget', params: { url: 'about:blank', newWindow: true } })) })
  const one = async ([w, h, d]) => {
    const id = await fresh(), ws = new WebSocket(`${at.replace('http', 'ws')}/devtools/page/${id}`); await new Promise((r) => { ws.onopen = r })
    let n = 0; const wait = {}, errors = []
    ws.onmessage = (m) => { const x = JSON.parse(m.data); if (x.id) wait[x.id](x.result); else if (x.method === 'Runtime.exceptionThrown') errors.push(`script error: ${(x.params.exceptionDetails.exception?.description ?? x.params.exceptionDetails.text).slice(0, 160)}`) }
    const send = (method, params = {}) => new Promise((r) => { wait[++n] = r; ws.send(JSON.stringify({ id: n, method, params })) }), js = async (e) => { const r = await send('Runtime.evaluate', { expression: e, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description); return r.result.value }
    await send('Runtime.enable'); await send('Page.enable'); await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: w < 800 }); await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: d }] })
    await send('Page.navigate', { url }); for (let i = 0; i < 60 && await js('document.readyState') !== 'complete'; i++) await sleep(250)
    // a page that loads by itself and one that leads elsewhere take their time: go on when address, words and pictures have stood still for three seconds, 20 at most
    for (let i = 0, still = 0, last = ''; i < 80 && still < 12; i++) { const s = await js("location.href + ' ' + (document.body?.innerText.length ?? 0) + ' ' + [...document.images].filter((x) => !x.complete).length").catch(() => ''); still = s === last && !/ 0 \d+$/.test(s) ? still + 1 : 0; last = s; await sleep(250) }
    // pictures further down come only when somebody scrolls there: fetch and draw them all first
    await js("Promise.race([Promise.all([...document.images].map((x) => { x.loading = 'eager'; x.decoding = 'sync'; return x.decode().catch(() => 0) })), new Promise((r) => setTimeout(r, 15000))]).then(() => 1)")
    const r = await js(`(${probe})(${w}, ${JSON.stringify(ours)})`), shot = async (name) => writeFileSync(join(out, name), Buffer.from((await send('Page.captureScreenshot', { format: 'png' })).data, 'base64'))
    if (await js('document.visibilityState') !== 'visible') r.notes.push('10|this window counted as hidden: a picture may be missing in the file and not on the page')
    await shot(`${w}-${d}.png`)
    const long = await js('document.scrollingElement.scrollHeight'); if (d === 'light' && long > h * 1.2 && (w === 1440 || w === 390)) { const big = await send('Page.captureScreenshot', { format: 'jpeg', quality: 70, captureBeyondViewport: true, clip: { x: 0, y: 0, width: w, height: Math.min(long, 14000), scale: 1 } }); if (big?.data) writeFileSync(join(out, `${w}-whole.jpg`), Buffer.from(big.data, 'base64')) }
    const now = await js('location.href'), bare = (u) => { const x = new URL(u); return x.origin + x.pathname.replace(/\/$/, '') }
    if (bare(now) !== bare(url)) r.found.push(`another page: asked for ${bare(url)}, landed on ${bare(now)}`)
    if (w === 1440 && d === 'light') { await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: d }, { name: 'prefers-reduced-motion', value: 'reduce' }] }); await sleep(400); const n = await js("document.getAnimations?.().filter((a) => a.playState === 'running' && a.effect?.getComputedTiming().iterations === Infinity).length ?? 0"); if (n) r.found.push(`moves with reduced motion: ${n}`); if (await js("[...document.querySelectorAll('video')].some((v) => !v.paused)")) r.notes.push('7|the film was still playing after reduced motion was switched on: open the page with it on') }
    // the real Tab key: a ring set by script says nothing about what a person sees
    if (w === 1440) for (let i = 0; i <= 40; i++) {
      if (i === 40) { if (d === 'light') r.notes.push('5|the Tab key went 40 stops and there are more'); break }
      for (const type of ['keyDown', 'keyUp']) await send('Input.dispatchKeyEvent', { type, key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 }); await sleep(60)
      const f = await js(`(()=>{const e=document.activeElement;if(!e||e===document.body)return null;const s=getComputedStyle(e),b=e.getBoundingClientRect();if((window.__met??=new Set()).has(e))return null;window.__met.add(e);return [(e.getAttribute('aria-label')||e.textContent||e.id||e.tagName).trim().replace(/\\s+/g,' ').slice(0,40),(s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>=2)||s.boxShadow!=='none',b.width>1&&b.height>1,s.outlineStyle==='auto']})()`)
      if (!f) { if (d === 'light') r.notes.push(`5|the Tab key went ${i} stops, then round`); break }
      if (f[3]) r.found.push(`focus: only the browser's own thin ring: "${f[0]}"`); else if (!f[1]) r.found.push(`focus not seen: "${f[0]}"`); else if (!f[2]) r.found.push(`focus on something invisible: "${f[0]}"`)
    }
    const end = await js('location.href'); if (end !== now && bare(end) !== bare(url)) r.found.push(`another page: asked for ${bare(url)}, landed on ${bare(end)}`)
    ws.close(); return { view: `${w} ${d}`, ...r, found: r.found.concat(errors) }
  }
  const all = await Promise.all(views.map(one)), where = new Map()
  for (const v of all) for (const f of v.found) where.set(f, [...(where.get(f) ?? []), v.view])
  if (all[0].ground === all[1].ground) where.set('dark: the ground stays the same when the system is dark', ['1440'])
  // the twelve questions: which findings answer them, and what stays for the eye
  const gate = [
    ['One hero, one deed', ['more than one filled button', 'main deed below the first screen'], 'the hero; the text covered'],
    ['Colours, sizes, corners, words are ours', ['colour not ours', 'size not ours', 'corner not ours', 'gradient', 'shadow', 'dash'], 'words from the word file, times'],
    ['Built with the skill, reviewed by another', null, 'who, when'],
    ['Empty, loading, error, stopped', null, 'this was one state only: open each'],
    ['Keyboard, focus, names', ['focus', 'focus not seen', 'focus on something invisible', 'no name', 'h1', 'no lang'], 'the main task without the mouse'],
    ['Contrast, light and dark', ['contrast', 'dark'], 'signs, text on pictures, colour alone'],
    ['Nothing moves by itself', ['loop', 'moves with reduced motion', 'not checked'], 'what a canvas draws'],
    ['390, 768, 1024, 1440; targets 44', ['cut', 'scrolls sideways', 'target under 44', 'no viewport'], 'what lies under a fixed bar'],
    ['Plain words, 13 px and more', ['engineering word', 'text under 13 px', 'broken text', 'script error'], 'every word, read as a stranger'],
    ['Pictures are real results', ['picture not loaded'], 'real? like the photo? its fault beside it?'],
    ['As calm as our calmest page', null, 'side by side'],
    ['Two fresh readers', null, 'their words'],
  ]
  const kind = (f) => f.slice(0, f.indexOf(':')), known = new Set(gate.flatMap((g) => g[1] ?? [])), lost = [...where.keys()].filter((f) => !known.has(kind(f)))
  const hints = new Map(); for (const v of all) for (const t of v.notes) hints.set(t, [...(hints.get(t) ?? []), v.view])
  const views_ = (v) => `[${v.length >= all.length ? 'everywhere' : v.join(', ')}]`, line = (f) => console.log(`      ${f}   ${views_(where.get(f))}`)
  // the same fault on forty words is one fault: value, how often, three examples; every single one is in findings.txt
  const groups = (list) => {
    const kinds = new Map(); for (const f of list) { const k = kind(f), head = f.split('"')[0].trim(), g = kinds.get(k) ?? kinds.set(k, new Map()).get(k); g.set(head, [...(g.get(head) ?? []), f]) }
    for (const [k, g] of kinds) {
      const rows = [...g].sort((a, b) => b[1].length - a[1].length)
      for (const [head, fs] of rows.slice(0, 4)) { const v = [...new Set(fs.flatMap((f) => where.get(f)))], ex = fs.map((f) => f.slice(head.length).trim()).filter(Boolean); console.log(`      ${head} ${ex.slice(0, 3).join(', ')}${fs.length > 3 ? ` and ${fs.length - 3} more` : ''}   ${views_(v)}`) }
      if (rows.length > 4) console.log(`      ${k}: ${rows.length - 4} more values, see findings.txt`)
    }
  }
  gate.forEach(([name, kinds, eye], i) => {
    const mine = [...where.keys()].filter((f) => kinds?.includes(kind(f))).sort()
    console.log(`${String(i + 1).padStart(2)} ${mine.length ? 'NO  ' : kinds ? 'ok  ' : 'look'} ${name}.  By eye: ${eye}`); groups(mine)
    for (const [t, v] of hints) if (t.startsWith(`${i + 1}|`)) console.log(`      look: ${t.slice(t.indexOf('|') + 1)}   ${views_(v)}`)
  })
  if (lost.length) { console.log('\nNOT THIS PAGE'); lost.forEach(line) }
  writeFileSync(join(out, 'findings.txt'), [...where].map(([f, v]) => `${f}   ${views_(v)}`).sort().join('\n') + '\n')
  console.log(`\n${where.size} findings, all in findings.txt beside the pictures: ${resolve(out)}. One state of the page, what is visible in it; focus at 1440 only.`)
  code = lost.length ? 2 : where.size ? 1 : 0
} catch (e) { console.log(`check failed: ${e.message}`); code = 2 } finally { await new Promise((r) => { run.on('exit', r); run.kill(); setTimeout(r, 5000) }); await sleep(300); try { rmSync(home, { recursive: true, force: true, maxRetries: 10, retryDelay: 300 }) } catch { console.log(`left behind: ${home}`) } }
process.exit(code)
