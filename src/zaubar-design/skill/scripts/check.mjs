// node check.mjs <url or file.html> [folder for pictures]   Opens the page in its own headless Chrome at three widths, light and dark, and lists what can be measured.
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

// runs in the page
const probe = (want) => {
  const found = [], add = (kind, what) => found.push(`${kind}: ${what}`), say = (e) => (e.getAttribute('aria-label') || e.textContent || e.id || e.tagName).trim().replace(/\s+/g, ' ').slice(0, 40)
  const pen = document.createElement('canvas').getContext('2d', { willReadFrequently: true })
  const rgba = (c) => { pen.clearRect(0, 0, 1, 1); pen.fillStyle = c; pen.fillRect(0, 0, 1, 1); const d = pen.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255] }
  const lum = (c) => { const v = c.slice(0, 3).map((x) => { x /= 255; return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4 }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2] }
  const over = (a, b) => [0, 1, 2].map((i) => a[i] * a[3] + b[i] * (1 - a[3])).concat(1)
  const ground = (e) => { const list = []; for (let p = e; p; p = p.parentElement) { const s = getComputedStyle(p); if (s.backgroundImage !== 'none') return null; const c = rgba(s.backgroundColor); if (c[3]) list.push(c); if (c[3] === 1) break } return list.reverse().reduce((b, c) => over(c, b), [255, 255, 255, 1]) }
  const filled = []
  for (const e of document.querySelectorAll('body *')) {
    if (!e.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue
    const r = e.getBoundingClientRect(), s = getComputedStyle(e); if (r.width < 2 || r.height < 2 || r.right <= 0 || r.bottom + scrollY <= 0) continue
    if ([...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()) && !e.closest('script,style')) {
      const px = parseFloat(s.fontSize), g = ground(e)
      if (px < 13) add('text under 13 px', `${px} "${say(e)}"`)
      if (g) { const a = lum(over(rgba(e.closest('svg') ? s.fill : s.color), g)), b = lum(g), k = (Math.max(a, b) + .05) / (Math.min(a, b) + .05); if (k < (px >= 24 || (px >= 18.66 && s.fontWeight >= 700) ? 3 : 4.5) && !e.closest('[disabled],[aria-disabled=true]')) add('contrast', `${k.toFixed(2)} "${say(e)}"`) }
      if (/hidden|clip/.test(s.overflowX) && e.scrollWidth > e.clientWidth + 1) add('cut', `"${say(e)}"`)
      if (/[–—]/.test([...e.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join(''))) add('dash', `"${say(e)}"`)
    }
    if (e.matches('a[href],button,select,input:not([type=hidden]),summary,textarea,[role=button],[tabindex="0"]')) {
      const box = (e.matches('input') && e.closest('label') || e).getBoundingClientRect(), inline = e.matches('a') && s.display === 'inline' && e.closest('p,li,td')
      if (box.height < 43.5 && !inline) add('target under 44', `${Math.round(box.width)}x${Math.round(box.height)} "${say(e)}"`)
      if (!(e.getAttribute('aria-label') || e.getAttribute('aria-labelledby') || e.title || e.textContent.trim() || e.labels?.length || e.querySelector('img[alt]:not([alt=""])'))) add('no name', e.outerHTML.slice(0, 70))
      const c = rgba(s.backgroundColor); if (c[3] > .9 && Math.max(...c.slice(0, 3)) - Math.min(...c.slice(0, 3)) > 60) filled.push(say(e))
    }
    if (/gradient/.test(s.backgroundImage)) add('gradient', e.className || e.tagName)
    if (s.boxShadow !== 'none' && s.position !== 'fixed' && !e.closest('dialog,[role=dialog]')) add('shadow', e.className || e.tagName)
  }
  if (filled.length > 1) add('more than one filled button', filled.join(' | '))
  if (!document.getAnimations) add('not checked', 'loops'); else for (const a of document.getAnimations()) if (a.effect?.getComputedTiming().iterations === Infinity) add('loop', a.animationName || a.effect.target?.className || 'animation')
  if (document.documentElement.scrollWidth > want + 1) add('scrolls sideways', `${document.documentElement.scrollWidth} in ${want}`)
  if (!document.querySelector('meta[name=viewport]')) add('no viewport', 'a phone shows the page 980 px wide and shrinks it; add <meta name="viewport" content="width=device-width, initial-scale=1">')
  const h1 = document.querySelectorAll('h1').length; if (h1 !== 1) add('h1', String(h1)); if (!document.documentElement.lang) add('no lang', 'html')
  if (/undefined|NaN|\[object/.test(document.body.innerText)) add('broken text', document.body.innerText.match(/.{0,20}(undefined|NaN|\[object).{0,10}/)[0])
  const g = ground(document.body) ?? []
  return { found: [...new Set(found)], ground: g.slice(0, 3).map(Math.round).join() }
}

const home = mkdtempSync(join(tmpdir(), 'zaubar-check-')); mkdirSync(out, { recursive: true })
const run = spawn(chrome, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${home}`, '--no-first-run', '--hide-scrollbars', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] })
let code = 0
try {
  const at = await new Promise((yes, no) => { let t = ''; run.stderr.on('data', (d) => { t += d; const m = t.match(/ws:\/\/[^/]+/); if (m) yes(m[0].replace('ws', 'http')) }); setTimeout(() => no(new Error('Chrome did not start')), 20000).unref() })
  const views = [1440, 1024, 390].flatMap((w) => ['light', 'dark'].map((d) => [w, w === 390 ? 844 : w === 1024 ? 768 : 900, d]))
  const one = async ([w, h, d]) => {
    const page = await (await fetch(`${at}/json/new?about:blank`, { method: 'PUT' })).json(), ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise((r) => { ws.onopen = r })
    let n = 0; const wait = {}, errors = []
    ws.onmessage = (m) => { const x = JSON.parse(m.data); if (x.id) wait[x.id](x.result); else if (x.method === 'Runtime.exceptionThrown') errors.push(`script error: ${(x.params.exceptionDetails.exception?.description ?? x.params.exceptionDetails.text).slice(0, 160)}`) }
    const send = (method, params = {}) => new Promise((r) => { wait[++n] = r; ws.send(JSON.stringify({ id: n, method, params })) }), js = async (e) => { const r = await send('Runtime.evaluate', { expression: e, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description); return r.result.value }
    await send('Runtime.enable'); await send('Page.enable'); await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: w < 800 }); await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: d }] })
    await send('Page.navigate', { url }); for (let i = 0; i < 60 && await js('document.readyState') !== 'complete'; i++) await sleep(250); await sleep(2500)
    const r = await js(`(${probe})(${w})`), shot = async (name) => writeFileSync(join(out, name), Buffer.from((await send('Page.captureScreenshot', { format: 'png' })).data, 'base64'))
    await shot(`${w}-${d}.png`)
    // the real Tab key: a ring set by script says nothing about what a person sees
    if (w === 1440) for (let i = 0, seen = new Set(); i < 40; i++) {
      for (const type of ['keyDown', 'keyUp']) await send('Input.dispatchKeyEvent', { type, key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 }); await sleep(60)
      const f = await js(`(()=>{const e=document.activeElement;if(!e||e===document.body)return null;const s=getComputedStyle(e),b=e.getBoundingClientRect();return [(e.getAttribute('aria-label')||e.textContent||e.id||e.tagName).trim().replace(/\\s+/g,' ').slice(0,40),(s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>=2)||s.boxShadow!=='none',b.width>1&&b.height>1,s.outlineStyle==='auto']})()`)
      if (!f || seen.has(f[0])) break; seen.add(f[0]); if (f[3]) r.found.push(`focus: only the browser's own thin ring: "${f[0]}"`); else if (!f[1]) r.found.push(`focus not seen: "${f[0]}"`); else if (!f[2]) r.found.push(`focus on something invisible: "${f[0]}"`)
    }
    ws.close(); return { view: `${w} ${d}`, ...r, found: r.found.concat(errors) }
  }
  const all = await Promise.all(views.map(one)), where = new Map()
  for (const v of all) for (const f of v.found) where.set(f, [...(where.get(f) ?? []), v.view])
  if (all[0].ground === all[1].ground) where.set('dark: the ground stays the same when the system is dark', ['1440'])
  for (const [f, v] of [...where].sort((a, b) => a[0].localeCompare(b[0]))) console.log(`${f}   [${v.length === all.length ? 'everywhere' : v.join(', ')}]`)
  console.log(`\n${where.size} to look at. Pictures: ${resolve(out)}. Only the first state of the page and what is visible in it; focus at 1440 only. Not measured: truth of the words, missing things, contrast on pictures and gradients.`)
  code = where.size ? 1 : 0
} catch (e) { console.log(`check failed: ${e.message}`); code = 2 } finally { run.kill(); await sleep(500); rmSync(home, { recursive: true, force: true, maxRetries: 5 }) }
process.exit(code)
