#!/usr/bin/env python3
"""Render the .canvas of an image-creator HTML to PNG (2x).

  render.py <in.html> <out.png> [--color #RRGGBB] [--transparent] [--dark]

  --color        use this theme color instead of --main in theme.css (the HTML is not changed)
  --transparent  transparent background instead of white
  --dark         dark mode (same as <div class="canvas dark">)

unDraw illustrations (<img src="*.svg">) are recolored to the theme color at render time:
their accent color (#6c63ff, or #3b5af4) is replaced with --main, and the pink
sub color (#ff6584) with a light shade of --main.

After rendering, it prints warnings:
  - text smaller than 14px
  - elements sticking out of the canvas
  - a large empty area around the figure
  - SVG fill / stroke written as a fixed (non-gray) color code (it would not follow the theme color)
  - text overlapping other text
  - connecting lines (.wire) whose element is not found
  - icons / images that failed to load (e.g. a wrong Lucide icon name)
"""
import base64
import os
import pathlib
import re
import sys
import urllib.parse

from playwright.sync_api import sync_playwright

ACCENTS = re.compile(r"#6c63ff|#3b5af4", re.IGNORECASE)   # unDraw の主色 → テーマカラー
SECOND = re.compile(r"#ff6584", re.IGNORECASE)            # unDraw の差し色（ピンク）→ テーマカラーの淡色（--tint-5 相当）


def tint(color, ratio=0.5):
    h = color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    rgb = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(c * ratio + 255 * (1 - ratio)):02x}" for c in rgb)
MIN_TEXT = 14       # 最小の文字サイズ（px）
MAX_EMPTY = 0.18    # 図のまわりに残してよい空きの割合（キャンバスの幅・高さに対して）

CHECK_JS = """
([MIN_TEXT, MAX_EMPTY]) => {
  const out = [];
  const cv = document.querySelector('.canvas');
  const c = cv.getBoundingClientRect();
  // 1) 文字の大きさ
  const walker = document.createTreeWalker(cv, NodeFilter.SHOW_TEXT);
  const small = new Set();
  while (walker.nextNode()) {
    const t = walker.currentNode; const s = t.textContent.trim(); if (!s) continue;
    const el = t.parentElement;
    let fs = parseFloat(getComputedStyle(el).fontSize);
    // SVG の文字は、viewBox の縮尺をかけた実際の大きさで測る
    const svg = el.closest('svg');
    if (svg && svg.viewBox.baseVal && svg.viewBox.baseVal.width) {
      const r = svg.getBoundingClientRect();
      fs *= Math.min(r.width / svg.viewBox.baseVal.width, r.height / svg.viewBox.baseVal.height);
    }
    if (el.closest('.num') && s.length <= 3) continue;
    if (fs < MIN_TEXT - 0.01) small.add(`${Math.round(fs)}px「${s.slice(0, 12)}」`);
  }
  if (small.size) out.push(`文字が小さい（${MIN_TEXT}px 未満）：${[...small].slice(0, 5).join(' / ')}`);
  // 2) はみ出しと、図のまわりの空き
  let l = Infinity, t = Infinity, r = -Infinity, b = -Infinity;
  cv.querySelectorAll('*').forEach(el => {
    if (el.closest('defs, marker')) return;
    const q = el.getBoundingClientRect(); if (!q.width || !q.height) return;
    if (el.tagName.toLowerCase() === 'svg' && el.parentElement === cv) return;  // SVG の枠ではなく中身で測る
    l = Math.min(l, q.left); t = Math.min(t, q.top); r = Math.max(r, q.right); b = Math.max(b, q.bottom);
    if (q.left < c.left - 1 || q.top < c.top - 1 || q.right > c.right + 1 || q.bottom > c.bottom + 1)
      out.push(`はみ出し：<${el.tagName.toLowerCase()}>「${(el.textContent || '').trim().slice(0, 12)}」`);
  });
  if (r > l) {
    const ex = ((l - c.left) + (c.right - r)) / c.width, ey = ((t - c.top) + (c.bottom - b)) / c.height;
    if (ex > MAX_EMPTY * 2 || ey > MAX_EMPTY * 2)
      out.push(`図のまわりの空きが大きい（左右 ${Math.round(ex * 100)}%・上下 ${Math.round(ey * 100)}%）→ 図を大きくするか、キャンバスを内容に合う比率にする`);
  } else out.push('キャンバスが空');
  // 3) 色を直接書いた SVG（テーマカラーを変えても色が変わらない）
  const fixed = new Set();
  cv.querySelectorAll('svg *').forEach(el => {
    for (const a of ['fill', 'stroke']) {
      const v = (el.getAttribute(a) || '').trim();
      if (!/^(#|rgb|hsl)/i.test(v)) continue;
      // 白・黒・グレー（無彩色）はテーマカラーに関係ないので許す
      const probe = document.createElement('i'); probe.style.color = v; document.body.appendChild(probe);
      const [r, g, b] = getComputedStyle(probe).color.match(/\\d+/g).map(Number); probe.remove();
      if (Math.max(r, g, b) - Math.min(r, g, b) > 8) fixed.add(`${a}="${v}"`);
    }
  });
  if (fixed.size) out.push(`色を直接書いている：${[...fixed].slice(0, 5).join(' ')} → style="fill:var(--main)" のように変数で書く`);
  // 4) 文字どうしの重なり
  const boxes = [];
  const w2 = document.createTreeWalker(cv, NodeFilter.SHOW_TEXT);
  while (w2.nextNode()) {
    const n = w2.currentNode; if (!n.textContent.trim()) continue;
    const rg = document.createRange(); rg.selectNodeContents(n);
    for (const q of rg.getClientRects()) if (q.width > 2 && q.height > 2) boxes.push([q, n.textContent.trim().slice(0, 10), n.parentElement]);
  }
  const hits = new Set();
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const [a, ta, ea] = boxes[i], [b, tb, eb] = boxes[j];
    if (ea === eb) continue;
    const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left), oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
    if (ox > 3 && oy > 3) hits.add(`「${ta}」と「${tb}」`);
  }
  if (hits.size) out.push(`文字が重なっている：${[...hits].slice(0, 4).join(' / ')}`);
  // 5) 線（.wire）の相手が見つからない
  cv.querySelectorAll('.wire').forEach(w => {
    for (const k of ['from', 'to']) if (!cv.querySelector('#' + w.dataset[k])) out.push(`線の${k === 'from' ? '始点' : '終点'}が見つからない：#${w.dataset[k]}`);
  });
  return [...new Set(out)].slice(0, 15);
}
"""

args = sys.argv[1:]
color = args[args.index("--color") + 1] if "--color" in args else None
transparent = "--transparent" in args
dark = "--dark" in args
pos = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] != "--color")]
if len(pos) != 2:
    sys.exit(__doc__)
src, out = pathlib.Path(pos[0]).resolve(), pos[1]

with sync_playwright() as p:
    exe = os.environ.get("CHROMIUM_PATH")  # Playwright のブラウザが別の場所にある環境向け
    browser = p.chromium.launch(**({"executable_path": exe} if exe else {}))
    page = browser.new_page(viewport={"width": 2000, "height": 2000}, device_scale_factor=2)
    failed = []  # 読み込めなかったアイコン・画像（名前の間違いなど）
    page.on("response", lambda r: r.status >= 400 and failed.append(f"{r.status} {r.url}"))
    page.on("requestfailed", lambda r: failed.append(f"failed {r.url}"))
    page.goto(src.as_uri(), wait_until="networkidle")
    if color:
        page.add_style_tag(content=f":root {{ --main: {color} !important; }}")
    if transparent:
        page.add_style_tag(content=".canvas { background: transparent !important; }")
    if dark:
        page.evaluate("document.querySelectorAll('.canvas').forEach(c => c.classList.add('dark'))")
    main = page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--main').trim()")
    # イラストをテーマカラーに合わせる
    for url in page.evaluate("[...document.querySelectorAll('.canvas img')].map(i => i.src)"):
        if not (url.startswith("file:") and url.lower().endswith(".svg")):
            continue
        svg = pathlib.Path(urllib.parse.unquote(urllib.parse.urlparse(url).path)).read_text(encoding="utf-8")
        svg = SECOND.sub(tint(main), ACCENTS.sub(main, svg))
        data = "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()
        page.evaluate("([u, d]) => document.querySelectorAll('.canvas img').forEach(i => { if (i.src === u) i.src = d; })", [url, data])
    page.evaluate("Promise.all([...document.images].map(i => i.decode().catch(() => {})))")
    page.evaluate("document.fonts.ready.then(() => window.drawWires && drawWires())")  # 線は配置が決まってから描き直す
    page.locator(".canvas").first.screenshot(path=out, omit_background=transparent)
    warnings = page.evaluate(CHECK_JS, [MIN_TEXT, MAX_EMPTY])
    browser.close()
print(out, f"(theme color {main})")
for w in warnings:
    print("WARN:", w)
for f in sorted(set(failed)):
    print("WARN: 読み込めない（アイコン名の間違いなど。https://lucide.dev/icons で確かめる）：", f)
